# Edición Libertadores — análisis y terreno preparado

**Fecha:** 2026-11-28  
**Fuente:** `Edicion Libertadores/Libertadores.md`  
**Estado:** **256/256 completas · 0 parciales · 0 pendientes** (541 cláusulas, 869 pruebas `test_cNNNN_*`, 0 textos divergentes, 123/123 suites en `--perfil libertadores`).

## 1. Qué contiene la transcripción

El fichero tiene 3.107 líneas y 163.371 bytes. Transcribe **256 cartas** a
partir de 257 imágenes PNG (`otros/Libertadores/Imagenes/`). El `.md` declara
256 cartas + 1 portada (`186_libertdores.png`, no transcrita), pero la lista
oficial de la edición tiene una carta **LTD 186 «Libertadores»** (Oro
Promocional); la discrepancia queda documentada en §6.

No es una sola expansión: reúne la edición Libertadores y varias tandas.

| Prefijo | Fichas | Observación |
|---|---:|---|
| `LTD` | 207 | 157 base + 9 HA + 22 promos + 9 legendarias + 5 secretas + 5 SP |
| `MRN` | 14 | Tanda Rapa Nui (`MRN 00`–`13`) |
| `MTF` | 12 | Tanda Tierra del Fuego (`MTF 00`–`13`) |
| `JO` | 11 | Promos `JO-039`–`JO-049` |
| `FP` | 6 | Fiestas Patrias (`FP 01`–`06`) |
| `TRI` | 3 | `TRI-004`–`TRI-006` |
| `MTP` | 2 | `MTP 01`–`02` |
| `EDICIÓN LIMITADA` | 1 | Chakram |
| **Total** | **256** | |

Por tipo: **142 Aliados**, **47 Talismanes**, **29 Oros**, **20 Tótems** y
**18 Armas**. 29 fichas traen campo `Variante` (9 legendarias, 5 secretas,
3 SP y 12 promos); la rareza final se deduce del código impreso, no solo de
ese campo.

La numeración de ficha va de 001 a 257 con **186 ausente**. El `.md` la
considera la portada; la lista de cartas de la edición (Wiki MyL) la da como
carta (ver §6).

## 2. Formato de la transcripción

- Cabecera con criterios: Fuerza = escudo superior izquierdo; Coste = moneda
  superior derecha; Autor = "ARTE:"; Código = esquina inferior derecha, tal
  cual se imprime.
- `## Índice`: tabla de 256 filas (`Nº | Carta | Tipo | Coste | Fuerza | Código`).
- `## Cartas`: una sección `### NNN · Nombre` por ficha, con viñetas
  `- **Campo:** valor`.

Campos: `Coste`, `Fuerza`, `Tipo`, `Habilidad`, `Ambientación` (opcional),
`Autor`, `Código`, `Archivo` y `Variante` (opcional).

Controles de integridad de la transcripción:

- 256 filas de índice = 256 fichas; 0 duplicados y 0 huérfanas.
- 0 discrepancias índice ↔ ficha en nombre, tipo, coste, fuerza y código.
- Los 8 campos obligatorios están en las 256 fichas.
- 0 habilidades truncadas.
- 15 nombres repetidos; 14 son variantes de arte/rareza con el mismo texto y
  **1 tiene texto distinto** (ver §6).

## 3. Mapeo a la base

`tools/importar_libertadores.py` lee el `.md` y genera
`myl_libertadores.sqlite` con el mismo esquema que la base de Drácula.

| Fuente | DB `cartas` | Decisión |
|---|---|---|
| `### NNN` | `numero` | `2000 + NNN` → 2001..2257; 2186 no existe (186 sin transcribir) |
| `### NNN` | `id` | `40000 + NNN` → 40001..40257 |
| `nombre` | `nombre` | Directo |
| `tipo` | `tipo` | `Aliado`/`Arma`/`Oro`/`Talismán`/`Tótem` |
| raza tras `—` | `raza`, `raza_slug` | `A/B/C` sin espacios; sin raza → `Sin Raza`/`noraza` |
| `Coste` | `coste_oro` | Entero; **NULL si es Oro** (el 0 impreso es el emblema) |
| `Fuerza` | `fuerza` | Entero o NULL |
| Sufijo del `Código` (`U/M/R/C/V/L/S/SP`) y tabla `HA` | `rareza` | Traducción completa; ver §4 |
| `Habilidad` | `habilidad` | Directo |
| `Habilidad` | `palabras_clave` | Derivado con `myl.engine.keywords.keywords_de` |
| `Ambientación` | `sabores` | Directo; `—` → vacío |
| `Autor` | `ilustrador` | Directo |
| `Código` | `codigo_coleccion` | Directo, tal cual se imprime |
| `Archivo` | `imagen_local` | `Edicion Libertadores/<archivo>` |
| `### NNN` | `numero_archivo` | NNN original, para trazar la ficha |

La edición es:

```text
id: 168
slug: libertadores
titulo: LTD - Libertadores
orden: 78
es_imperio: 1
fecha_lanzamiento: NULL
valida_imperio_hasta: NULL
```

`es_imperio` queda como metadato provisional, igual que en Drácula.

## 4. Decisiones de datos

### Base separada

Se creó **`myl_libertadores.sqlite`**, separada de `myl_vigilantes.sqlite` y
`myl_dracula.sqlite`:

- evita colisiones de `numero` entre ediciones;
- no diluye las partidas aleatorias de Ángeles y Demonios ni de Drácula;
- permite cargar la edición con `CardDb.load("myl_libertadores.sqlite")`;
- no modifica las otras dos bases.

### Identidad de la edición (explícita y forzada)

Que este lote sea Libertadores no depende del nombre del fichero. La propia base
lo declara y lo impone:

- `ediciones`: una única fila `168 · libertadores · LTD - Libertadores`.
- `cartas.edicion_id = 168` en las 256 cartas.
- `meta`: `edicion_id`, `edicion_slug`, `edicion_titulo`, `fuente`,
  `generado_por`, `total_cartas`, `numeracion`, `huecos` y
  `version_esquema`.
- Vista `cartas_libertadores`: devuelve cada carta con `edicion_slug` y
  `edicion_titulo`, sin necesidad de hacer el JOIN a mano.
- Triggers `cartas_edicion_libertadores_insert` y
  `cartas_edicion_libertadores_update`: abortan cualquier `INSERT`/`UPDATE`
  con `edicion_id != 168`. La base es exclusiva de Libertadores.

Consultas de comprobación:

```sql
SELECT * FROM meta;
SELECT * FROM cartas_libertadores LIMIT 5;
SELECT edicion_slug, COUNT(*) FROM cartas_libertadores GROUP BY edicion_slug;
```

Esto queda fijado por `test_edicion_libertadores_inequivoca`, que también
intenta insertar una carta de la edición 167 y actualizar una existente, y
exige que ambos intentos fallen.

### Numeración global

Los números son **2001..2257**. El 2186 no existe porque la ficha 186 no está
transcrita (el `.md` la trata como portada). Así el número global conserva una
relación directa con el número de ficha y no hay que renumerar si algún día se
añade la ficha 186.

### Catálogo separado

Se creó `datos/programas_libertadores/`:

- `_comun.json`: copia del catálogo común de verbos/constructores;
- `libertadores.json`: **256 entradas esqueleto**, todas con
  `completo: false`, `completo_carta: false` y un `pendiente` genérico.

No se tocó `datos/programas/` ni `datos/programas_dracula/`.

### Motor

No hizo falta cambiar el motor: `CardDb` ya expone `edicion_id`, `ediciones` y
`by_edition()`, y `Game(..., programas_dir=...)` ya carga un catálogo de otra
edición. El terreno es aditivo.

### Rareza

La rareza se deduce del sufijo impreso, con la escala que usa la lista de
cartas de la edición (Wiki MyL):

| Sufijo | Rareza | Efecto en el motor |
|---|---|---|
| `U` | Ultra Real | **Única** (1 copia) |
| `M` | Mega Real | **Única** (1 copia) |
| `R` | Real | — |
| `C` | Cortesano | — |
| `V` | Vasallo | — |
| `L` | Legendaria | — |
| `S` | Secreta | — |
| `SP` | Real SP | — |
| `HA` | Ultra/Mega/Real según tabla 177–185 | **Única** en las 177–182 |

Las nueve `HA` (Historia Alternativa) no llevan la rareza en el sufijo; se
mapean por número de colección: 177–179 Ultra Real, 180–182 Mega Real,
183–185 Real. Las tandas promocionales (LTD 187–208, MRN, MTF, MTP, JO, FP,
TRI y EDICIÓN LIMITADA) quedan como `Promocional`.

Esto no es cosmético: el motor marca como Única todo nombre con una impresión
Ultra Real o Mega Real. Antes de este mapeo, las 44 cartas U/M (incluidas las
6 HA 177–182) no se reconocían como Únicas.

Distribución resultante: 17 Ultra Real, 27 Mega Real, 42 Real, 41 Cortesano,
39 Vasallo, 9 Legendaria, 5 Secreta, 5 Real SP y 71 Promocional. **0 sin
rareza.**

### Razas y multirraza

Las razas se normalizan a `A/B/C` sin espacios, también cuando el original
separa con espacios (`Caballero Guerrero Héroe` → `Caballero/Guerrero/Héroe`).
Distribución exacta (fijada por `test_razas_y_multirraza_completas`):

| Raza | Cartas |
|---|---:|
| Sin Raza | 122 (114 no Aliados + 8 Aliados sin raza impresa) |
| Bestia | 14 |
| Dragón | 14 |
| Faerie | 14 |
| Guerrero | 14 |
| Héroe | 14 |
| Sombra | 14 |
| Caballero | 13 |
| Eterno | 13 |
| Sacerdote | 13 |
| **Bestia/Dragón/Sombra** | **3** |
| **Caballero/Guerrero/Héroe** | **3** |
| **Eterno/Faerie/Sacerdote** | **3** |
| **Caballero/Héroe** | **2** |

Las **11 cartas multirraza** son:

| Código | Carta | Razas |
|---|---|---|
| `LTD 187` | Ignacio Carrera Pinto | Caballero/Héroe |
| `LTD 192` | Arturo Prat | Caballero/Héroe |
| `MTF 05` | Kwányip | Caballero/Guerrero/Héroe |
| `MTF 06` | Chashkel | Bestia/Dragón/Sombra |
| `MTF 07` | Cénuku | Eterno/Faerie/Sacerdote |
| `MRN 05` | Tangata Manu | Caballero/Guerrero/Héroe |
| `MRN 06` | Aku Aku | Bestia/Dragón/Sombra |
| `MRN 07` | Makemake | Eterno/Faerie/Sacerdote |
| `TRI-004` | Legión Paladín | Caballero/Guerrero/Héroe |
| `TRI-005` | Horda Tenebris | Bestia/Dragón/Sombra |
| `TRI-006` | Espíritu Desafiante | Eterno/Faerie/Sacerdote |

`filtros.razas_de` devuelve todas las razas impresas (no solo la primera), así
que una carta multirraza cuenta en todos sus filtros. En mazos raciales
(`Deck.validar(racial=True)`), las multirraza se rechazan por la regla de
Imperio Racial; en mazos no raciales se admiten.

**Corrección de transcripción:** el `.md` imprime `Eterno Pacífico Sacerdote`
en Makemake (`MRN 07`, global 2228). «Pacífico» no es una raza del juego. La
lista de cartas de la edición (Wiki MyL) y las cartas paralelas `MTF 07` (Cénuku) y
`TRI-006` (Espíritu Desafiante) dan `Eterno/Faerie/Sacerdote`. El importador
aplica la corrección y la registra aquí; el `.md` se conserva literal. Si se
corrige el `.md`, la corrección del importador queda inocua.

## 5. Utilidades de prueba

- `tests/plantilla_libertadores.py`:
  `DB_LIBERTADORES`, `RUTA_DB_LIBERTADORES`, `CATALOGO_LIBERTADORES`,
  `partida_libertadores(seed)`, `def_de_libertadores(numero)`,
  `entrada_de_libertadores(numero)`, `colocar_libertadores(...)`,
  `relleno_libertadores(...)`, `jugar_libertadores(...)`,
  `poner_oro_libertadores(...)`, `activar_libertadores(...)`,
  `responder_libertadores(...)` y `PlantillaLibertadores`.
  Los helpers aceptan el número global (`2001`) o el de ficha (`1`).
- `tests/test_libertadores_terreno.py` (17 pruebas): edición e identidad
  forzada, numeración, tipos, razas y multirrazas, costes, únicas, catálogo,
  errata de julio 2026, arranque de partida, aislamiento del motor y
  coincidencia
  DB ↔ `.md` e integridad de las otras dos bases.
- `tests/test_libertadores_cobertura.py` (6 pruebas): manifiesto de las 256
  fichas y frescura de los ficheros generados.
- `tools/manifiesto_cobertura_libertadores.py`: genera
  `Documentacion/jugabilidad/LIBERTADORES_COBERTURA.json` y `.md`.
- Suites registradas en `tests/run_all.py`; perfil propio:
  `--perfil libertadores`.

El manifiesto arranca en **0 completas / 0 parciales / 256 pendientes**, que es
el estado real antes de implementar.

## 6. Ambigüedades y pendientes de datos

1. **Imágenes fuera del repositorio.** `otros/Libertadores/Imagenes/` no
   existe; solo se conservan las 256 rutas esperadas en `imagen_local`.
2. **186: portada o carta.** El `.md` dice que `186_libertdores.png` es la
   portada y no la transcribe. La lista de cartas de la edición (Wiki MyL) la
   da como carta **LTD 186 «Libertadores»** (Oro, Promocional, arte MYL). No se
   añadió porque faltan texto y coste, y porque el catálogo no se amplía sin
   instrucción explícita. El hueco 2186 está documentado y probado.
3. **LTD 209 «Transformación».** La lista de la edición incluye una carta más,
   `LTD 209` (Talismán, Promocional), que tampoco está en el `.md`. Es un
   segundo hueco de catálogo, pendiente de confirmar contra imagen.
4. **46 fichas sin ambientación.** 15 no traen el campo y 31 lo traen con
   `—`. Es lore, no reglas.
5. **`HA` = Historia Alternativa.** Las 9 cartas `LTD 177 HA`–`LTD 185 HA` no
   son «Habilidad Alternativa»: la lista de la edición las identifica como
   Historia Alternativa. Su rareza se mapea por carta (U/M/R) en el importador.
6. **Arturo Prat 192/197.** Es el único nombre repetido con **texto y tipo
   distintos**: 192 es `Caballero/Héroe`; 197 es `(sin raza impresa)` y tiene
   otra habilidad. La lista de la edición confirma que son dos promos distintas
   (`LTD 192` y `LTD 197`, esta con sufijo «- SP»). Se conservan ambas;
   confirmar el texto contra imagen antes de implementarlas.
7. **Nombres repetidos.** 15 pares; el motor los trata como copias del mismo
   nombre. 14 son la misma carta con otra rareza/arte.
8. **Corrección aplicada: Makemake.** El `.md` imprime «Pacífico»; la raza
   correcta es `Eterno/Faerie/Sacerdote`. Se corrige en el importador y se
   documenta aquí; el `.md` no se modificó.
9. **Programas sin implementar.** Las 256 entradas están pendientes; no hay
   cláusulas declaradas todavía. Como estimación de esfuerzo, la
   transcripción contiene ~777 frases de habilidad (media 3,04 por carta).
10. **Coste de Oro.** El "0" de los Oros es el emblema de laurel; en la base
    se guarda NULL, igual que en Drácula.
11. **Promos sin rareza impresa.** Las tandas MRN/MTF/MTP/JO/FP/TRI y los LTD
    187–208 no llevan letra de rareza en el código; se marcan como
    `Promocional` siguiendo la lista de la edición.
12. **Fe de Erratas Julio 2026.** Se aplican **8 cartas** (9 entradas):
    Escarapela Nacional ×2, Cancha Rayada, ¡Al Abordaje Muchachos!, Hijo de la
    Rebeldía, Plaza de Armas - SP, Lucerna, Manu Tara y Tyet. La errata mezcla
    otras ediciones; solo se aplican las de Libertadores. El detalle está en
    `Documentacion/jugabilidad/LIBERTADORES_ERRATA_JULIO_2026.md`. El `.md`
    incorpora los textos corregidos; el importador solo anota la procedencia en
    la columna `errata`.

## 7. Comandos

```text
python tools/importar_libertadores.py
python tools/manifiesto_cobertura_libertadores.py
python tools/manifiesto_cobertura_libertadores.py --check-actualizado

python -B -m unittest tests.test_libertadores_terreno tests.test_libertadores_cobertura
python tests/run_all.py --perfil libertadores --jobs 6
```

**No volver a ejecutar el importador después de implementar programas**: el
esqueleto de `libertadores.json` se sobrescribe. Para regenerar solo la base,
usar `--sin-catalogo`.

## 8. Verificación de la preparación

| Comprobación | Resultado |
|---|---|
| Importador | 256 cartas · 256 entradas de catálogo |
| `test_libertadores_terreno` | **17/17** |
| Identidad de edición | `meta` + vista `cartas_libertadores` + triggers 168 |
| `test_libertadores_cobertura` | **6/6** |
| `test_lote_libertadores_01` | **25/25** |
| `test_lote_libertadores_02` | **18/18** |
| `test_lote_libertadores_03` (reimpresiones) | **13/13** |
| `test_lote_libertadores_04` | **16/16** |
| `test_lote_libertadores_05` | **7/7** |
| `test_lote_libertadores_06` | **13/13** |
| `test_lote_libertadores_07` | **15/15** |
| `test_lote_libertadores_08` | **10/10** |
| `test_lote_libertadores_09` | **2/2** |
| `test_lote_libertadores_10` | **2/2** |
| `test_lote_libertadores_11` | **4/4** |
| `test_lote_libertadores_12` | **2/2** |
| `test_lote_libertadores_13` | **7/7** |
| `test_lote_libertadores_14` | **5/5** |
| `test_lote_libertadores_15` | **13/13** |
| `test_lote_libertadores_16` | **12/12** |
| `test_lote_libertadores_17` | **10/10** |
| `test_lote_libertadores_18` | **13/13** |
| `test_lote_libertadores_19` | **13/13** |
| `test_lote_libertadores_20` | **13/13** |
| `test_lote_libertadores_21` | **10/10** |
| `test_lote_libertadores_22` | **13/13** |
| `test_lote_libertadores_23` | **13/13** |
| `test_lote_libertadores_24` | **11/11** |
| `test_lote_libertadores_25` | **16/16** |
| `test_lote_libertadores_26` | **11/11** |
| `test_lote_libertadores_27` | **9/9** |
| `test_lote_libertadores_28` | **15/15** |
| `test_lote_libertadores_29` | **8/8** |
| `test_lote_libertadores_30` | **4/4** |
| `test_lote_libertadores_31` | **4/4** |
| `test_lote_libertadores_32` | **5/5** |
| `test_lote_libertadores_33` | **4/4** |
| `test_lote_libertadores_34` | **8/8** |
| `test_lote_libertadores_35` | **4/4** |
| `test_lote_libertadores_36` | **5/5** |
| `test_lote_libertadores_37` | **4/4** |
| `test_lote_libertadores_38` | **4/4** |
| `test_lote_libertadores_39` | **6/6** |
| `test_lote_libertadores_40` | **4/4** |
| `test_lote_libertadores_41` | **7/7** |
| `test_lote_libertadores_42` | **3/3** |
| `test_lote_libertadores_43` | **3/3** |
| `test_lote_libertadores_44` | **6/6** |
| `test_lote_libertadores_45` | **6/6** |
| `test_lote_libertadores_46` | **7/7** |
| `test_lote_libertadores_47` | **9/9** |
| `test_lote_libertadores_48` | **6/6** |
| `test_lote_libertadores_01` | **25/25** (2150 completa) |
| `test_lote_libertadores_49` | **3/3** |
| `test_lote_libertadores_50` | **5/5** |
| `test_lote_libertadores_51` | **3/3** |
| `test_lote_libertadores_52` | **3/3** |
| `test_lote_libertadores_53` | **3/3** |
| `test_lote_libertadores_54` | **4/4** |
| `test_lote_libertadores_55` | **4/4** |
| `test_lote_libertadores_56` | **3/3** |
| `test_lote_libertadores_57` | **4/4** |
| `test_lote_libertadores_58` | **4/4** |
| `test_lote_libertadores_59` | **3/3** |
| `test_lote_libertadores_60` | **3/3** |
| `test_lote_libertadores_61` | **5/5** |
| `test_lote_libertadores_62` | **4/4** |
| `test_lote_libertadores_63` | **3/3** |
| `test_lote_libertadores_64` | **5/5** |
| `test_lote_libertadores_65` | **4/4** |
| `test_lote_libertadores_66` | **4/4** |
| `test_lote_libertadores_67` | **5/5** |
| `test_lote_libertadores_68` | **5/5** |
| `test_lote_libertadores_69` | **4/4** |
| `test_lote_libertadores_70` | **3/3** |
| `test_lote_libertadores_71` | **9/9** |
| `test_lote_libertadores_72` | **8/8** |
| `test_lote_libertadores_73` | **8/8** |
| `test_lote_libertadores_74` | **7/7** |
| `test_lote_libertadores_75` | **12/12** |
| `test_lote_libertadores_76` | **13/13** |
| `test_lote_libertadores_78` | **9/9** |
| `test_lote_libertadores_77` | **7/7** |
| `test_lote_libertadores_79` | **8/8** |
| `test_lote_libertadores_80` | **6/6** |
| `test_lote_libertadores_81` | **4/4** |
| `test_lote_libertadores_82` | **5/5** |
| `test_lote_libertadores_83` | **4/4** |
| `test_lote_libertadores_77` | **7/7** |
| `test_lote_libertadores_85` | **11/11** |
| `test_lote_libertadores_86` | **8/8** |
| `test_lote_libertadores_87` | **4/4** |
| `test_lote_libertadores_88` | **9/9** |
| `test_lote_libertadores_89` | **6/6** |
| `test_lote_libertadores_90` | **4/4** |
| `test_lote_libertadores_91` | **5/5** |
| `test_lote_libertadores_92` | **6/6** |
| `test_lote_libertadores_93` | **5/5** |
| `test_lote_libertadores_94` | **5/5** |
| `test_lote_libertadores_95` | **4/4** |
| `test_lote_libertadores_96` | **4/4** |
| `test_lote_libertadores_97` | **6/6** |
| `test_lote_libertadores_98` | **4/4** |
| `test_lote_libertadores_99` | **4/4** |
| `test_lote_libertadores_100` | **4/4** |
| `test_lote_libertadores_101` | **4/4** |
| `test_lote_libertadores_102` | **4/4** |
| `test_lote_libertadores_103` | **4/4** |
| `test_lote_libertadores_104` | **3/3** |
| `test_lote_libertadores_105` | **4/4** |
| `test_lote_libertadores_106` | **5/5** |
| `test_lote_libertadores_107` | **6/6** |
| `test_lote_libertadores_108` | **6/6** |
| `test_lote_libertadores_109` | **5/5** |
| `test_lote_libertadores_110` | **4/4** |
| `test_lote_libertadores_111` | **5/5** |
| `test_lote_libertadores_112` | **6/6** |
| `test_lote_libertadores_113` | **5/5** |
| `test_lote_libertadores_114` | **4/4** |
| `test_lote_libertadores_115` | **4/4** |
| `test_lote_libertadores_116` | **5/5** |
| `test_lote_libertadores_117` | **19/19** (2075, 2218, 2229 [FAQ], 2233, 2253 — Gemini) |
| Perfil `libertadores` (`--jobs 6`) | **118/118 suites** (pared 5,1 s) |
| L3 (`--perfil lote --jobs 6`) | **471/471 suites** (pared 414,7 s, EXIT=0; lote 2-3) |
| L3 del lote 4-5 | **473/473 suites** (pared 388,4 s, EXIT=0) |
| L3 del lote 6-7 | **475/475 suites** (pared 375,7 s, EXIT=0) |
| L3 del lote 8-12 | **479/480** (el único fallo fue la cobertura por editar durante la ejecución; regenerada) |
| L3 con 52 completas | **481/481 suites** (pared 376,1 s, EXIT=0) |
| L3 con 53 completas | **481/481 suites** (pared 373,7 s, EXIT=0) |
| L3 con 60 completas | **483/483 suites** (pared 352,3 s, EXIT=0) |
| L3 con 65 completas | **484/484 suites** (pared 429,1 s, EXIT=0) |
| L3 con 69 completas | **485/485 suites** (pared 435,2 s, EXIT=0) |
| L3 con 73 completas | **486/486 suites** (pared 406,8 s, EXIT=0) |
| L3 con 78 completas | **488/488 suites** (pared 389,7 s, EXIT=0) |
| L3 con 81 completas | **489/489 suites** (pared 390,9 s, EXIT=0) |
| L3 con 85 completas | **490/490 suites** (pared 383,1 s, EXIT=0) |
| L3 con 89 completas | **491/491 suites** (pared 362,5 s, EXIT=0) |
| L3 con 93 completas | **492/492 suites** (pared 384,3 s, EXIT=0) |
| L3 con 98 completas | **493/493 suites** (pared 380,5 s, EXIT=0) |
| L3 con 101 completas | **494/494 suites** (pared 383,8 s, EXIT=0) |
| L3 con 105 completas | **495/495 suites** (pared 384,7 s, EXIT=0) |
| L3 con 109 completas | **496/496 suites** (pared 393,7 s, EXIT=0) |
| L3 con 110 completas | **498/498 suites** (pared 402,8 s, EXIT=0) |
| L3 con 112 completas | **499/499 suites** (pared 397,6 s, EXIT=0) |
| L3 con 114 completas | **500/500 suites** (pared 379,1 s, EXIT=0) |
| L3 con 115 completas | **501/501 suites** (pared 396,2 s, EXIT=0) |
| L3 con 118 completas | **502/502 suites** (pared 389,2 s, EXIT=0) |
| L3 con 119 completas | **503/503 suites** (pared 378,7 s, EXIT=0) |
| L3 con 121 completas | **504/504 suites** (pared 469,0 s, EXIT=0) |
| L3 con 122 completas | **505/505 suites** (pared 516,8 s, EXIT=0) |
| L3 con 123 completas | **506/506 suites** (pared 487,4 s, EXIT=0) |
| L3 con 125 completas | **507/507 suites** (pared 522,5 s, EXIT=0) |
| L3 con 126 completas | **508/508 suites** (pared 428,3 s, EXIT=0) |
| L3 con 127 completas | **509/509 suites** (pared 423,5 s, EXIT=0) |
| L3 con 128 completas | **510/510 suites** (pared 377,2 s, EXIT=0) |
| L3 con 129 completas | **511/511 suites** (pared 367,7 s, EXIT=0) |
| L3 con 131 completas | **512/512 suites** (pared 385,1 s, EXIT=0) |
| L3 con 133 completas | **513/513 suites** (pared 376,3 s, EXIT=0) |
| L3 con 135 completas | **514/514 suites** (pared 341,8 s, EXIT=0) |
| L3 con 137 completas | **515/515 suites** (pared 343,4 s, EXIT=0) |
| L3 con 139 completas | **516/516 suites** (pared 344,1 s, EXIT=0) |
| L3 con 140 completas | **516/516 suites** (pared 346,9 s, EXIT=0) |
| L3 con 141 completas | **517/517 suites** (pared 343,1 s, EXIT=0) |
| L3 con 142 completas | **518/518 suites** (pared 346,6 s, EXIT=0) |
| L3 con 143 completas | **519/519 suites** (pared 405,9 s, EXIT=0) |
| L3 con 144 completas | **520/520 suites** (pared 414,0 s, EXIT=0) |
| L3 con 145 completas | **521/521 suites** (pared 410,0 s, EXIT=0) |
| L3 con 146 completas | **522/522 suites** (pared 411,0 s, EXIT=0) |
| L3 con 147 completas | **523/523 suites** (pared 437,8 s, EXIT=0) |
| L3 con 148 completas | **524/524 suites** (pared 425,8 s, EXIT=0) |
| L3 con 149 completas | **525/525 suites** (pared 427,9 s, EXIT=0) |
| L3 con 150 completas | **526/526 suites** (pared 439,2 s, EXIT=0) |
| L3 con 151 completas | **527/527 suites** (pared 439,5 s, EXIT=0) |
| L3 con 152 completas | **528/528 suites** (pared 429,3 s, EXIT=0) |
| L3 con 153 completas | **529/529 suites** (pared 432,2 s, EXIT=0) |
| L3 con 154 completas | **530/530 suites** (pared 415,5 s, EXIT=0) |
| L3 con 155 completas | **531/531 suites** (pared 356,0 s, EXIT=0) |
| L3 con 157 completas | **532/532 suites** (pared 378,2 s, EXIT=0) |
| L3 con 158 completas | **533/533 suites** (pared 423,6 s, EXIT=0) |
| L3 con 159 completas | **534/534 suites** (pared 426,4 s, EXIT=0) |
| L3 con 160 completas | **535/535 suites** (pared 428,6 s, EXIT=0) |
| L3 con 161 completas | **536/536 suites** (pared 435,7 s, EXIT=0) |
| L3 con 162 completas | **537/537 suites** (pared 429,6 s, EXIT=0) |
| L3 con 163 completas | **538/538 suites** (pared 417,2 s, EXIT=0) |
| L3 con 165 completas | **539/539 suites** (pared 422,8 s, EXIT=0) |
| L3 con 167 completas | **540/540 suites** (pared 423,5 s, EXIT=0) |
| L3 con 169 completas | **541/541 suites** (pared 426,4 s, EXIT=0) |
| L3 con 171 completas | **542/542 suites** (pared 431,0 s, EXIT=0) |
| L3 con 174 completas | **543/543 suites** (pared 427,5 s, EXIT=0) |
| L3 con 178 completas | **544/544 suites** (pared 452,0 s, EXIT=0) |
| L3 con 181 completas | **545/545 suites** (pared 394,1 s, EXIT=0) |
| L3 con 183 completas | **546/546 suites** (pared 404,7 s, EXIT=0) |
| L3 con 184 completas | **547/547 suites** (pared 395,0 s, EXIT=0) |
| L3 con 185 completas | **548/548 suites** (pared 390,6 s, EXIT=0) |
| L3 con 186 completas | **549/549 suites** (pared 385,5 s, EXIT=0) |
| L3 con 187 completas | **550/550 suites** (pared 389,6 s, EXIT=0) |
| L3 con 189 completas | **551/551 suites** (pared 391,4 s, EXIT=0) |
| L3 con 191 completas | **552/552 suites** (pared 389,9 s, EXIT=0) |
| L3 con 193 completas | **553/553 suites** (pared 393,7 s, EXIT=0) |
| L3 con 194 completas | **554/554 suites** (pared 389,5 s, EXIT=0) |
| L3 con 196 completas | **555/555 suites** (pared 395,0 s, EXIT=0) |
| L3 con 197 completas | **556/556 suites** (pared 383,7 s, EXIT=0) |
| L3 con 198 completas | **no válida**: se solapó con el lote 91 |
| L3 con 199 completas | **558/558 suites** (pared 368,8 s, EXIT=0) |
| L3 con 200 completas | **en ejecución** |
| L3 con 201 completas | **560/560 suites** (pared 370,3 s, EXIT=0) |
| L3 con 202 completas | **no válida**: interrumpida al añadir Tapati |
| L3 con 203 completas | **562/562 suites** (pared 370,9 s, EXIT=0) |
| L3 con 204 completas | **563/563 suites** (pared 371,1 s, EXIT=0) |
| L3 con 205 completas | **564/564 suites** (pared 370,4 s, EXIT=0) |
| L3 con 206 completas | **565/565 suites** (pared 369,5 s, EXIT=0) |
| L3 con 207 completas | **566/566 suites** (pared 371,6 s, EXIT=0) |
| L3 con 208 completas | **567/567 suites** (pared 372,1 s, EXIT=0) |
| L3 con 209 completas | **568/568 suites** (pared 370,8 s, EXIT=0) |
| L3 con 210 completas | **569/569 suites** (pared 370,0 s, EXIT=0) |
| L3 con 211 completas | **570/570 suites** (pared 372,5 s, EXIT=0) |
| L3 con 212 completas | **571/571 suites** (pared 369,6 s, EXIT=0) |
| L3 con 213 completas | **572/572 suites** (pared 369,2 s, EXIT=0) |
| L3 con 214 completas | **573/573 suites** (pared 409,8 s, EXIT=0) |
| L3 con 215 completas | **574/574 suites** (pared 394,0 s, EXIT=0) |
| L3 con 216 completas | **575/575 suites** (pared 399,9 s, EXIT=0) |
| L3 con 217 completas | **576/576 suites** (pared 398,1 s, EXIT=0) |
| L3 con 218 completas | **577/577 suites** (pared 391,8 s, EXIT=0) |
| L3 con 219 completas | **578/578 suites** (pared 413,4 s, EXIT=0) |
| L3 con 220 completas | **579/579 suites** (pared 456,5 s, EXIT=0) |
| L3 con 221 completas | **580/580 suites** (pared 450,0 s, EXIT=0) |
| L3 con 222 completas | **581/581 suites** (pared 452,1 s, EXIT=0) |
| L3 con 223 completas | **582/582 suites** (pared 458,6 s, EXIT=0) |
| L3 con 224 completas | **583/583 suites** (pared 435,1 s, EXIT=0) |
| L3 con 229 completas | **584/584 suites** (300/300 partidas limpias, pared 630,6 s, EXIT=0 — Lote 117 Gemini) |
| Rarezas | 0 sin mapear; 17 Ultra Real · 27 Mega Real · 59 cartas Únicas |
| Bases ajenas | intactas: AyD 302 · Drácula 240 |
| Manifiesto | **229 completas · 0 parciales · 27 pendientes** · 485 cláusulas · 784 tests · 0 completas sin test |

La L3 de los lotes 2-3 terminó en **471/471 suites (pared 414,7 s, EXIT=0)**,
con 10 avisos de tiempos por carga. La L3 de los lotes 4-5 terminó en
**473/473 suites (pared 388,4 s, EXIT=0)**, con 7 avisos de tiempos por carga
(`fuzz` +64 %, `jugar_cartas` +53 %, `partidas_forzadas` +47 %,
`verificacion_fc274ea` +45 %, `auditor` +31 %, `robustez_f1` +26 % y
`batalla` +26 %), sin fallos. **L4 pendiente**: los lotes tocaron el núcleo
(`myl/engine/efectos.py`, `filtros.py`, `continuas.py` y `condiciones.py`), así
que debe ejecutarse antes de commitear.

### Auditoría de razas contra la lista de la edición (2026-11-26)

Se compararon las **230 fichas** que la lista de cartas de la edición (Wiki MyL)
comparte con la base:

- **Razas: 0 diferencias reales.** Las 8 discrepancias aparentes son solo
  separadores (`Caballero Héroe` frente a `Caballero/Héroe`); normalizadas,
  coinciden todas, incluidas las 8 multirraza presentes en la lista.
- **Tipo:** la lista da `MTF 12 Tierra del Fuego` como Tótem; la ficha de
  tienda y el `.md` dicen Talismán. Se mantiene **Talismán**.
- **Código/rareza:** la lista da `LTD 118` como V (Vasallo); la imagen de la
  carta muestra `LTD 118 - 157 C` (Cortesano). Se mantiene **C**.
- La lista tiene además erratas de numeración (`LTD 069/070 - 158` en vez de
  `- 157`), ajenas a la base.

Conclusión: la única corrección de raza es Makemake; el resto de la
clasificación racial y multirracial del `.md` es correcta.

## 9. Próximo paso

Implementar por lotes de 8 **diseños únicos** (31 lotes; las 14 reimpresiones
van con su original), con una prueba por cláusula, en
`datos/programas_libertadores/libertadores.json` y
`tests/test_lote_libertadores_XX.py`.

El análisis de complejidad y el plan por lotes están en:

- `Documentacion/jugabilidad/LIBERTADORES_COMPLEJIDAD.md` (generado por
  `tools/analizar_libertadores.py`).
- `Documentacion/jugabilidad/LIBERTADORES_PLAN_IMPLEMENTACION.md`.
- `Documentacion/jugabilidad/LIBERTADORES_FAQ_ACLARACIONES.md` (20 cartas con
  aclaraciones de interacción; tests obligatorios).

**Lote 1 implementado (2026-11-26):** 2155, 2156, 2131, 2138, 2136, 2117,
2119 y 2150. Quedan **6 completas** y **2 parciales**:

- **2119 Brown Bess:** falta el disparo por su propia entrada y el disparo por
  cambio de portador.
- **2150 Yekamus:** falta impedir el daño directo (Botar) originado por el
  Aliado elegido.

Las decisiones y las incertidumbres están en
`Documentacion/jugabilidad/LIBERTADORES_DECISIONES_LOTE_01.md`. La suite del
lote es `tests/test_lote_libertadores_01.py` (**25/25**).

**Lote 2 implementado (2026-11-26):** 2159, 2104, 2183, 2147, 2163, 2154,
2118 y 2205. **7 completas y 1 parcial**:

- **2205 Cruz de Borgoña:** el ETB está completo; falta el peaje de Barajar
  («tu oponente debe Barajar una carta de su mano»), que el motor no soporta.

Suite `tests/test_lote_libertadores_02.py` (**18/18**). Decisiones y cambios de
motor: `Documentacion/jugabilidad/LIBERTADORES_DECISIONES_LOTE_02.md`.

**Reimpresiones implementadas (2026-11-26):** 2010 y 2176 El Caleuche, 2198
Miguel Grau, 2013 Ciudad de los Césares, 2035 Tesoro de los Césares y 2245
Carcosa. Suite `tests/test_lote_libertadores_03.py` (**13/13**).

**Lote 4 implementado (2026-11-26):** 2039 Hijo de la Tierra, 2058 Sirena
Chilota, 2132 Mateo de Toro y Zambrano, 2149 Luisa Recabarren, 2090 Manuel
Bulnes y 2050 Capitán O'Brien. Suite
`tests/test_lote_libertadores_04.py` (**16/16**).

**Lote 5 implementado (2026-11-26):** 2037 Rey del Camino, 2048 Ramón Freire,
2073 Oriflama y 2086 Princesa Tamaya. Suite
`tests/test_lote_libertadores_05.py` (**7/7**).

**Lote 6 implementado (2026-11-26):** 2056 Kuyen, 2070 El Mandinga, 2074 Paso
del Camahueto, 2079 Cueva de Salamanca, 2083 Levisterio y 2089 Tuyango. Suite
`tests/test_lote_libertadores_06.py` (**13/13**).

**Lote 7 implementado (2026-11-26):** 2097 Wayra Tata, 2098 Ángel del
Desierto, 2102 Rosa Pincheira, 2103 Bandido Liberona, 2120 Mosquete
Charleville y 2122 Virreinato del Perú. Suite
`tests/test_lote_libertadores_07.py` (**15/15**).

**Lote 8 implementado (2026-11-26):** 2116 Magia de Serpientes (compleja),
2124 Garrote Vil, 2129 Deñ, 2130 Beauchef y 2135 Lluhay. Suite
`tests/test_lote_libertadores_08.py` (**10/10**).

**Lotes 9-11 implementados (2026-11-26):** 2042 Desafiar la Autoridad, 2066
Huenchur y 2076 Duelo Mágico, las tres complejas restantes del plan original.
Suites `_09` (**2/2**), `_10` (**2/2**) y `_11` (**4/4**). Con 2116, las
**cuatro complejas del plan original están implementadas**.

**Lote 12 implementado (2026-11-26):** 2139 Chuviño, con el nuevo presupuesto
compartido Barajar Mano/Cementerio y la anulación del daño de los bloqueados.
Suite `_12` (**2/2**).

**Lote 13 implementado (2026-11-26):** 2110 Brujo Mendigo, 2107 Javiera
Carrera y 2140 Sumpall, completada con el observador global de `movida` para
movimientos ajenos fuera del juego. Suite `_13` (**7/7**).

**Lotes 14-15 implementados (2026-11-26):** 2099 Huenchula, 2113 Invunche,
2153 Hanuch, 2158 Forma Canina, 2189 Chupilca del Diablo, 2222 Ahu Tongariki
y 2239 Veborg. Suites `_14` (**5/5**) y `_15` (**13/13**).

**Lote 16 implementado (2026-11-26):** 2182 Los Pincheira, 2213 Chashkel,
2193 La Esmeralda, 2217 Espíritu Kotaix y 2148 María Cornelia. Suite `_16`
(**12/12**).

**Lotes 17-21 implementados (2026-11-26):** 2143 Vicente Benavides, 2208
Cueva de Xalpen, 2257 Espíritu Desafiante, 2177 Abrazo de Maipú, 2036 Aurora
de Chile, 2027 Voladora, 2062 Calfucurá, 2069 Calchona, 2051 Nguruvilú, 2054
Viracocha, 2084 Rey de los Pájaros, 2128 Cahuelche, 2038 Bandido Esqueleto,
2097 Wayra Tata, 2138 Pucatrihuekeche, 2147 Ignacio de la Carrera, 2122
Virreinato del Perú, 2102 Rosa Pincheira, 2105 Luis Carrera, 2129 Deñ, 2145
Hipólito Villegas y 2114 Ataque Bandido. Suites `_17` a `_21` (**10/10**,
**13/13**, **13/13**, **13/13** y **10/10**).

**Lote 116 implementado (2026-11-27):** 2215 Danza Celestial. Suite
`_116` (**5/5**). Se cierra la parcial: el modo «jugar» ya no exige una
carta impresa sin habilidad, sino una carta propia EN JUEGO que está sin
habilidad por conversión o silencio (`sin_habilidad_no_oro`); se destierra
y se juega la MISMA copia desde el Destierro con `jugar_mostradas`,
reduciendo su coste en 1 hasta un mínimo de 0. Motor: `desterrar` admite
`deja_referencia` y el validador de `resolucion_talisman` permite `zonas`
y `deja_referencia` junto al objetivo.

**Lote 115 implementado (2026-11-27):** 2243 Rey de Amarillo. Suite
`_115` (**4/4**). Búsqueda en un Castillo de una carta por Aliado +1
(`conteo` con `sumar`); una vez por turno sacrifica un Aliado para
silenciar una carta de coste ≤ 3 o robar dos, con límite compartido por
`grupo_limite`.

**Lote 114 implementado (2026-11-27):** 2241 Shoki. Suite `_114`
(**4/4**). `modificar_coste` y `recargo_disparar` aceptan `filtro` (aquí
coste ≤ 3); al atacar solo recarga las habilidades del rival y Destruye
hasta una carta de coste ≤ 3; en la Fase Final destierra dos de un
Cementerio y roba una.

**Lote 113 implementado (2026-11-27):** 2238 Ryujin el Atormentador. Suite
`_113` (**5/5**). `reduccion_por_botar` admite `por_oro` (Botar 4 para
1 Oro); al atacar Destierra hasta dos cartas con coste total ≤ 3; 1/turno
Baraja hasta tres del Cementerio y Roba dos.

**Lote 112 implementado (2026-11-27):** 2192 Arturo Prat. Suite
`_112` (**6/6**). Condición `ataca_solo`; duplica su Fuerza por el
turno y se programa su destrucción en la Fase Final. `salida_aliado`
y `dano_aliado` comparten límite de una vez por turno para Barajar una
carta de coste 3 o menos.

**Lote 111 implementado (2026-11-27):** 2100 Ño Carmelito. Suite
`_111` (**5/5**). Dos disparadores (`movida` de un Aliado barajado de
la Mano por un Aliado y `jugada` de Talismán) comparten clave y límite
de dos por turno; el observador `movida` ya se despacha aunque la carta
movida no tenga una disparada propia; Aliados oponentes -1 Fuerza.

**Lote 110 implementado (2026-11-27):** 2235 Tukuturi. Suite
`_110` (**4/4**). ETB que silencia los demás Oros; disparador `robo`
filtrado por `fuente_tipo:"oro"` que convierte el Oro en Oro sin
habilidad, silencia los Oros por el turno y roba dos.

**Lote 109 implementado (2026-11-27):** 2047 El Cuero. Suite
`_109` (**5/5**). `reduccion_por_descarte` acepta `por_carta` y
`reduccion_por_destruir` acepta `n` como tope de cartas; ambas vías son
alternativas (declinar el descarte deja paso a Destruir). Activada de
Vigilia que Bota por la Fuerza de un Aliado, a un jugador elegido; los
demás Aliados ganan Imbloqueable.

**Lote 108 implementado (2026-11-27):** 2219 Tierra del Fuego. Suite
`_108` (**6/6**). Talismán modal con `elige` 1..3: cada jugador Baraja
un Aliado de coste 1 o menos; paga 1 Oro para Desterrar un Arma o
Tótem; paga 1 Oro para Robar tres; se Destierra al resolver.

**Lote 107 implementado (2026-11-27):** 2020 Caicai Vilu. Suite
`_107` (**6/6**). Límite de copias; peaje global para jugar Talismanes
con `jugar_mismo_tipo` (`n:0`, filtro `talisman`) y escape Barajar una
carta de la Mano; coste combinado Botar 4 + 1 Oro para jugarlo desde el
Cementerio sin pagar su coste; al ser Destruido sube a la Mano.

**Lote 106 implementado (2026-11-27):** 2029 Cancha Rayada. Suite
`_106` (**5/5**). `buscar` admite el origen combinado
`castillo_y_cementerio_propio` con `suma_coste_max` y autoriza jugar
cada carta desde su zona real; si la suma solo admite una, el mínimo
se ajusta al máximo legal. `regla_global_batalla` admite
`duracion:"fin_resolucion"` con filtro `tipo` (normalizado sin
acentos) y `prohibicion_global` reconoce el `uid` de `MarcoJugada`.

**Lote 105 implementado (2026-11-27):** 2123 Fuerte de Niebla. Suite
`_105` (**4/4**). Previene Anulación descartando o destruyendo un
Arma; Oro para Armas y búsqueda; Aliados portadores ganan Furia.

**Lote 104 implementado (2026-11-27):** 2125 Kultrung. Suite `_104`
(**3/3**).

**Lote 103 implementado (2026-11-27):** 2068 Moraleda. Suite `_103`
(**4/4**).

**Lote 102 implementado (2026-11-27):** 2197 Arturo Prat
(intercambio). Suite `_102` (**4/4**).

**Lote 101 implementado (2026-11-27):** 2055 Antu. Suite `_101`
(**4/4**). Muestra las cinco primeras y sube todas las del tipo;
`buscar` con `todas`; activada desde Cementerio.

**Lote 100 implementado (2026-11-27):** 2063 Paula Jaraquemada.
Suite `_100` (**4/4**). Coste reducido en ventana de Bloqueo;
recargos a no-Aliado/no-Arma y al oponente en tu Vigilia.

**Lote 99 implementado (2026-11-27):** 2025 Camilo Henríquez. Suite
`_99` (**4/4**). ETB destierra coste ≤2 y reparte el tope; coste 0
pierde habilidad y cuesta +1 Oro.

**Lote 98 implementado (2026-11-27):** 2060 Santos Pincheira. Suite
`_98` (**4/4**). Evento `habilidad_cancelada`; +2 permanente por
Anulación o cancelación; +Fuerza igual al coste Desterrado.

**Lote 97 implementado (2026-11-27):** 2202 Humberstone. Suite
`_97` (**6/6**). Inmunidad condicional por activaciones/Talismanes
rivales; jugar Aliado desde Mano o Cementerio con -1 Oro (min 1).

**Lote 96 implementado (2026-11-27):** 2185 Escudo Nacional. Suite
`_96` (**4/4**). Coste `pagar` con N Oros fisicos y filtro; filtro
`copia_de_escudo_nacional`; copias ilimitadas en el Castillo.

**Lote 95 implementado (2026-11-27):** 2232 Tapati, cierra la última
parcial. Suite `_95` (**4/4**). Reparto único con presupuesto
`2 x Desterradas`; `repartir` admite cantidad dinámica.

**Lote 94 implementado (2026-11-27):** 2119 Brown Bess, cierra la
parcial. Suite `_94` (**5/5**). Disparo por su propia entrada y por
cambio de portador; evento `cambio_portador`; aura +2 al portador.

**Lote 93 implementado (2026-11-27):** 2247 Drácula. Suite `_93`
(**5/5**). ETB roba dos; prevención de cancelación/anulación
convirtiéndose en Oro sin habilidad; cancela hasta dos ataques.

**Lote 92 implementado (2026-11-27):** 2092 Ambrosio O'Higgins.
Suite `_92` (**6/6**). Ventana `ataque_inicio`; verbo
`prohibir_atacar`; activada desde Mano o Cementerio.

**Lote 91 implementado (2026-11-27):** 2144 Bandido Salas. Suite
`_91` (**5/5**). ETB modal (buscar Aliado o intercambiar Oros y
pagarlos); aura a los Bandido con dos o más en juego.

**Lote 90 implementado (2026-11-27):** 2205 Cruz de Borgoña. Suite
`_90` (**4/4**). Peaje `ser_barajado` con escape de Barajar desde Mano;
el oponente paga al Barajar cartas controladas por el dueño.

**Lote 89 implementado (2026-11-27):** 2206 Patria Vieja. Suite `_89`
(**6/6**). Aura `no_destruido_al_bloquear`; mira las seis primeras del
Castillo y pone un Oro en Reserva; habilidad no cancelable.

**Lote 88 implementado (2026-11-27):** 2007/2173 Manuel Rodríguez.
Suite `_88` (**9/9**). Doble daño al Destierro; ataque en solitario
roba y recarga afectar; comienzo de turno Oro/Aliados o Barajar coste ≤3.

**Lote 87 implementado (2026-11-27):** 2022 Pincoya. Suite `_87`
(**4/4**). Jugable al comienzo de cualquier fase; modos anular/robar;
aura de -2 Fuerza y sin Furia a Aliados oponentes.

**Lote 86 implementado (2026-11-27):** 2003/2169 Trentren Vilu.
Suite `_86` (**8/8**). `no_jugable_sin_pagar`; `barajar` con
`excluir_fuente`; filtro `aliado_coste_4_o_menos`.

**Lote 85 implementado (2026-11-27):** 2006/2172 Antonio Pincheira.
Suite `_85` (**11/11**). `poner_en_reserva` admite el Cementerio
rival y mueve el Oro a la Reserva del controlador.

**Lote 84 implementado (2026-11-27):** 2001/2167 Mocha Dick. Suite
`_77` (**7/7**). Formula `fuerza_carta_movida` (lee el primer
movimiento por clave, sin depender del contexto de fuente). #2232
Tapati queda parcial por el reparto dinamico por cada Desterrada.

**Lote 83 implementado (2026-11-27):** 2191 Héroes de la Concepción.
Suite `_83` (**4/4**). Modos redirigir/barajar; el modo redirigir solo
se ofrece como respuesta.

**Lote 82 implementado (2026-11-27):** 2108 Águeda Monasterio.
Suite `_82` (**5/5**). El coste `desterrar` admite `o_en_juego`
(Mano o mesa) y cierra el parcial.

**Lote 81 implementado (2026-11-27):** 2244 Tyet. Suite `_81` (**4/4**).
Filtro `oro_o_arma`; `poner_en_oro_pagado` admite refs de objetivo;
seleccion del Oro movido por el propio verbo.

**Lote 80 implementado (2026-11-27):** 2041 Rey del Disfraz. Suite
`_80` (**6/6**). Hecho `jugada_sin_coste` en el historial; coste
propio condicionado; modos desterrar/destruir coste 0. #2108 Agueda
queda parcial (ranura mano+mesa).

**Lote 79 implementado (2026-11-27):** 2044 Gran Escape y 2077 Macuñ.
Suite `_79` (**8/8**). Habilidad concedida con dano al Destierro;
Exhumar concedido desde el Cementerio; filtro
`caballero_guerrero_o_heroe`.

**Lote 78 implementado (2026-11-27):** 2004/2170 Ngenechén y 2094
Basilisco Chilote. Suite `_78` (**9/9**). `poner_en_castillo` admite
origen Mano. Mocha Dick (2001/2167) vuelve a parcial por el contexto
del registro al reanudar elecciones anidadas.

**Lote 76 implementado (2026-11-27):** 2002/2168 Bernardo O'Higgins y
2080/2179 Plaza de Armas. Suite `_76` (**13/13**). Recargo continuo
`recargo_jugar` por tipo/fase; filtro `arma_o_aliado_caballero`.

**Lote 75 implementado (2026-11-27):** 2014/2180 Escarapela Nacional y
2151 Viuda de Negro. Suite `_75` (**12/12**). Condiciones
`oros_no_mas_que` y `busco_en_castillo_rival_turno_anterior`;
`prohibir_poner_oro`; filtro `aliado_u_oro`.

**Lote 74 implementado (2026-11-27):** 2031 Pistolas de Duelo y 2011
Tempilcahue. Suite `_74` (**7/7**). `usar_etb` sobre el portador con
opciones condicionadas; Talisman con modos y `regla_global_batalla`.

**Lote 73 implementado (2026-11-27):** 2017 Padre de la Patria y 2028
Batalla de Rancagua. Suite `_73` (**8/8**). `jugar` con
`coste_no_mayor_que`; filtro `aliado_coste_3_o_menos_o_totem`.

**Lote 72 implementado (2026-11-27):** 2046 Tue Tue y 2043 ¡Aún
tenemos patria!. Suite `_72` (**8/8**). `destruir` con
`a: cada_jugador`; `proteger_jugada` y `primera_jugada.indice` para la
N-esima jugada no anulable.

**Lote 71 implementado (2026-11-26):** 2184 Plaza de Armas - SP y
2023 Mariano Osorio. Suite `_71` (**9/9**). `nombrar_tipo` admite
`mientras_en_juego` con `recargo_oro`; recargo por tipo nombrado;
`unica_en_juego`.

**Lote 70 implementado (2026-11-26):** 2071 Peripill?n. Suite `_70`
(**3/3**). Sin cambios de motor.

**Lote 69 implementado (2026-11-26):** 2230 Ava Rei P?a. Suite
`_69` (**4/4**). Evento `robo`; f?rmula `cantidad_evento`.

**Lote 68 implementado (2026-11-26):** 2194 Salitre. Suite `_68`
(**5/5**). Aura `permite_oro_cementerio`; `carta_a_cementerio` con
`tipos`/`causa`.

**Lote 67 implementado (2026-11-26):** 2224 Manu Tara. Suite `_67`
(**5/5**). Gating por zona de la fuente, `carta_a_cementerio` con
`cuando.dueno` y restricci?n `agrupar`.

**Lote 66 implementado (2026-11-26):** 2127 Dinosaurio Chilesaurus.
Suite `_66` (**4/4**). Contador `fuerza_total_aliados`; filtro
`aliado_no_dinosaurio`.

**Lote 65 implementado (2026-11-26):** 2234 Hiva. Suite `_65`
(**4/4**). Aura `prohibe_oros_sin_aliados`.

**Lote 64 implementado (2026-11-26):** 2093 Culebr?n y 2133 Cuchivilu.
Suite `_64` (**5/5**). Verbo `pagar_hasta`.

**Lote 63 implementado (2026-11-26):** 2236 Cristo de Mayo. Suite
`_63` (**3/3**). Filtro `oro_o_talisman`.

**Lote 62 implementado (2026-11-26):** 2121 Casa Colorada. Suite
`_62` (**4/4**). Sin cambios de motor.

**Lote 61 implementado (2026-11-26):** 2220 Flechas Xoon. Suite
`_61` (**5/5**). Sin cambios de motor.

**Lote 60 implementado (2026-11-26):** 2214 C?nuku. Suite `_60`
(**3/3**). Sin cambios de motor.

**Lote 59 implementado (2026-11-26):** 2190 Toma del Morro. Suite
`_59` (**3/3**). `buscar` admite `coste_no_mayor_que` con referencia
a un paso registrado.

**Lote 58 implementado (2026-11-26):** 2088 Dinosaurio Carnotaurus.
Suite `_58` (**4/4**). Contadores `cartas_en_mano` y
`cartas_en_mano_rival`; `aliados_en_juego` con filtro.

**Lote 57 implementado (2026-11-26):** 2142 Pablo Pincheira. Suite
`_57` (**4/4**). `jugar` admite `no_cancelable`; filtros de Pincheira.

**Lote 56 implementado (2026-11-26):** 2111 Chon Ch?n. Suite `_56`
(**3/3**). Historial de b?squedas y condici?n
`busco_en_castillo_rival_reciente`.

**Lote 55 implementado (2026-11-26):** 2126 Tesoro del Santiaguillo.
Suite `_55` (**4/4**). Sin cambios de motor.

**Lote 54 implementado (2026-11-26):** 2207 Primer Escudo. Suite
`_54` (**4/4**). `poner_en_reserva` admite Cementerio y
Mano+Cementerio.

**Lote 53 implementado (2026-11-26):** 2087 Alicanto. Suite `_53`
(**3/3**). `descartar` admite `hasta_tener`; condici?n
`mano_menos_que_rival`; filtro `aliado_fuerza_5_o_menos`.

**Lote 52 implementado (2026-11-26):** 2021 Pachamama. Suite `_52`
(**3/3**). Sin cambios de motor.

**Lote 51 implementado (2026-11-26):** 2072 ?nimas de Cucao. Suite
`_51` (**3/3**). `nombrar_tipo` admite `sin_habilidad` y
`prohibe_botar`; silencio por tipo y veto de Botar con caducidad.

**Lote 50 implementado (2026-11-26):** 2200 Ca??n Naval. Suite `_50`
(**5/5**). Sin cambios de motor.

**Lote 49 implementado (2026-11-26):** 2240 Depredar. Suite `_49`
(**3/3**). Sin cambios de motor.

**Cierre 2150 (2026-11-26):** Yekamus completa. Suite `_01` (**25/25**).
Estado `no_hace_dano` consultado por `botar`; la fuente se conserva al
reanudar un programa suspendido por objetivos.

**Lote 48 implementado (2026-11-26):** 2112 La Fiura y 2115 Duelo a
Siete Pasos. Suite `_48` (**6/6**). Las ranuras de Talism?n excluyen
cartas sin definici?n (Oro de prueba); `coste_no_mayor_que` ya no
revienta con ellas.

**Lote 47 implementado (2026-11-26):** 2026 Recta Provincia y 2228
Makemake; 2102 Rosa Pincheira refrescada con pruebas. Suite `_47`
(**9/9**). Sin cambios de motor.

**Lote 46 implementado (2026-11-26):** 2096 Illapa y 2162 Piedra de la
Iglesia. Suite `_46` (**7/7**). Sin cambios de motor.

**Lote 45 implementado (2026-11-26):** 2057 Pincoy y 2101 Laftrache.
Suite `_45` (**6/6**). Filtro `aliado_fuerza_menor_que_fuente` y
`barajar` recibe la fuente en el `Contexto`.

**Lote 44 implementado (2026-11-26):** 2059 Kanillu y 2141 Tres
Pascualas. Suite `_44` (**6/6**). Marcador `cuando.propia` para los
disparadores ?Cuando SEA Barajado?.

**Lote 43 implementado (2026-11-26):** 2081 Tesoro de la Marquesa. Suite
`_43` (**3/3**).

**Lote 42 implementado (2026-11-26):** 2078 Corvo Campesino. Suite `_42`
(**3/3**).

**Lote 41 implementado (2026-11-26):** 2070 El Mandinga y 2106 H?sares de la
Muerte. Suite `_41` (**7/7**).

**Lote 40 implementado (2026-11-26):** 2091 Juan Mackenna. Suite `_40`
(**4/4**).

**Lote 39 implementado (2026-11-26):** 2064 Juan Jos? Carrera y 2065 Justo
Estay. Suite `_39` (**6/6**).

**Lote 38 implementado (2026-11-26):** 2033 Palacio de la Real Audiencia.
Suite `_38` (**4/4**).

**Lote 37 implementado (2026-11-26):** 2061 Bandido Neira. Suite `_37`
(**4/4**).

**Lote 36 implementado (2026-11-26):** 2226 Tangata Manu y 2250 Fonda.
Suite `_36` (**5/5**).

**Lote 35 implementado (2026-11-26):** 2095 Chinivilu. Suite `_35`
(**4/4**).

**Lote 34 implementado (2026-11-26):** 2160 Sable Corto, 2137 Abuelito
Huenteao y 2134 Piruquina. Suite `_34` (**8/8**).

**Lote 33 implementado (2026-11-26):** 2034 Quicav?. Suite `_33` (**4/4**).
2165 Peral Encantado queda pendiente por el filtro `oro_sin_habilidad`.

**Lote 32 implementado (2026-11-26):** 2211 Arco Patag?n y 2152 La Lola.
Suite `_32` (**5/5**). 2161 Mina Maldita queda pendiente.

**Lotes 29-31 implementados (2026-11-26):** 2245 Carcosa, 2248 Chakram, 2252
Anticucho y 2255 Legi?n Palad?n. Suites `_29` (**8/8**), `_30` (**4/4**) y
`_31` (**4/4**).

**Lote 28 implementado (2026-11-26):** 2231 Ivi Atua, 2256 Horda Tenebris,
2008/2174 Chilpilla. Suite `_28` (**15/15**).

**Lote 27 implementado (2026-11-26):** 2246 Drag?n Dorado, 2221 Pintura
Sagrada, 2251 Empanada y 2254 Pebre. Suite `_27` (**9/9**).

**Lote 26 implementado (2026-11-26):** 2005 y 2171 Millalobo, 2019 San
Mart?n. Suite `_26` (**11/11**).

**Lote 25 implementado (2026-11-26):** 2009 El Trauco, 2030 Abrazo de
Maip? y 2012 Espada de O'Higgins (reimpresiones), 2015 Dragones de la Reina y
2016 H?sar de las Sombras. Suite `_25` (**16/16**).

**Lotes 22-24 implementados (2026-11-26):** 2164 Trapelacucha, 2187 Ignacio
Carrera Pinto, 2204 La Estrella Solitaria, 2181 Hijo de la Rebeldía, 2203
Combate Naval de Iquique, 2157 Monstruo de la Laguna, 2178 Espada de
O'Higgins, 2196 Combate de Punta Gruesa, 2227 Aku Aku, 2175 El Trauco, 2199
Abordaje y 2216 Orígenes. Suites `_22` (**13/13**), `_23` (**13/13**) y `_24`
(**11/11**).

**Lotes 117–122 implementados (2026-11-28, rama `edicion-libertadores-Gemini`):** se cierran las 32 cartas pendientes finales (6 lotes, `test_lote_libertadores_117..122.py`, ambigüedades `AMB-336..353` documentadas y todas las aclaraciones normativas de `LIBERTADORES_FAQ_ACLARACIONES.md` cubiertas, incluidas 2188 El Huáscar y 2223 Ta Kona).

Estado global: **256 completas · 0 parciales · 0 pendientes**, con
541 cláusulas y 869 pruebas (`Manifiesto al dia`, 0 completas sin test por cláusula, 0 textos divergentes; perfil `libertadores` 123/123). El goal operativo está en
`Documentacion/goals/GOAL_EDICION_LIBERTADORES.md`.

## 10. Rotación de la edición

Cuando la edición salga de rotación, la orden **«la edición Libertadores
rota»** significa retirar la edición **completa** del motor, no cartas sueltas.

El motor no referencia Libertadores (`test_motor_no_depende_de_libertadores`
exige 0 referencias en `myl/`), así que la retirada es data-only y no toca
Ángeles y Demonios (302) ni Drácula (240):

1. Archivar o renombrar `myl_libertadores.sqlite` y
   `datos/programas_libertadores/`.
2. Retirar `tests/plantilla_libertadores.py`, `tests/test_libertadores_*.py`,
   `tools/importar_libertadores.py`,
   `tools/manifiesto_cobertura_libertadores.py`,
   `Documentacion/EDICION_LIBERTADORES_TERRENO.md`,
   `Documentacion/goals/GOAL_EDICION_LIBERTADORES.md` y
   `Documentacion/jugabilidad/LIBERTADORES_COBERTURA.*`.
3. Quitar las suites `libertadores_*` y el perfil `libertadores` de
   `tests/run_all.py`. Si se deja el perfil sin suites, responde «No hay
   suites de Libertadores registradas».
4. Verificar `python tests/run_all.py --perfil lote --jobs 6`: las suites de
   Ángeles y Demonios y de Drácula no dependen de Libertadores.
5. Conservar este documento y el manifiesto como archivo histórico si se
   quiere trazabilidad.

No hay que borrar cartas de `myl_vigilantes.sqlite` ni de
`myl_dracula.sqlite`: las 256 cartas de Libertadores (edición 168) nunca
estuvieron ahí. La tabla `meta` y la vista `cartas_libertadores` dicen
exactamente qué se retira.

## Correcciones del sondeo (2026-12-27)

Las cartas que no seguían su texto impreso en el sondeo se corrigieron. Los
criterios están en `jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`, sección «Sondeo de
Drácula, Onyria y Libertadores», y las pruebas en `tests/test_sondeo_libertadores.py`.
