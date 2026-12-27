# Edición Onyria — análisis y terreno preparado

**Fecha:** 2026-12-02  
**Fuente:** `Edicion Onyria/Onyria.md`  
**Estado (2026-12-04):** **384/384 fichas completas (100 %)** (F0 26/26, F1 113/113, F2 94/94, F3 106/106, F4 45/45). Manifiesto global: 384 completas, 0 parciales y 0 pendientes; 0 completas sin test por cláusula y 0 textos divergentes (F4 en revisión de auditoría).

## 1. Qué contiene la transcripción

El fichero tiene 5.128 líneas y transcribe **384 cartas** a partir de 385 imágenes PNG (`otros/Onyria/Imagenes/`, donde `310_onyria.png` es la portada y no está transcrita).

Reúne la edición principal **Onyria (`ONY`)** más sus tandas paralelas, Inmortales y promocionales:

| Prefijo / Tanda | Fichas | Observación |
|---|---:|---|
| `ONY` (con sufijo U/M/R/C/V/L/S/SP) | 254 | 14 U · 19 M · 39 R · 40 C + 40 Foil C · 40 V + 40 Foil V · 9 Legendarias · 5 Secretas · 8 SP |
| `ONY` (sin sufijo: 176–197) | 22 | Cartas promocionales / temáticas `ONY 176..197` |
| `INM` | 50 | `INM-051..080`, `INM-020..038`, `INM-015` (Inmortales: 30 no-Oro + 20 Oro) |
| `MA` | 18 | Tanda *Alicia en Wonderland* (`MA 00..17`) |
| `MDQ` | 18 | Tanda *Don Quijote* (`MDQ 00..17`) |
| `JO` | 14 | Promos `JO - 025..038`, `JO-034` |
| `ORP` | 5 | `ORP 01..05` |
| `NACIONAL` | 2 | `NACIONAL IMPERIO` (Promo y Campeón) |
| `TK25` | 1 | `TK25-48` (Oro Promocional) |
| **Total** | **384** | Numeración de archivo `001..385` sin `310` |

Por tipo: **208 Aliados**, **75 Talismanes**, **58 Oros**, **22 Tótems** y **21 Armas**.

Controles de integridad de la transcripción:

- 384 filas de índice = 384 fichas; 0 duplicados y 0 discrepancias índice ↔ ficha en nombre, tipo, raza, coste, fuerza y código.
- Los 8 campos obligatorios están presentes en las 384 fichas (`Coste`, `Fuerza`, `Tipo`, `Raza`, `Habilidad`, `Autor`, `Código`, `Archivo`).
- 0 habilidades vacías o truncadas.

## 2. Mapeo a la base

`tools/importar_onyria.py` lee `Edicion Onyria/Onyria.md` y genera `myl_onyria.sqlite` con el mismo esquema que Drácula y Libertadores. A diferencia de `Libertadores.md`, en `Onyria.md` la `Raza` viene en su propio campo bullet `- **Raza:** ...`.

| Fuente | DB `cartas` | Decisión |
|---|---|---|
| `### NNN` | `numero` | `3000 + NNN` → `3001..3385`; `3310` no existe (`310` es portada) |
| `### NNN` | `id` | `50000 + NNN` → `50001..50385` (sin `50310`) |
| `nombre` | `nombre` | Directo |
| `Tipo` | `tipo` | `Aliado` / `Arma` / `Oro` / `Talismán` / `Tótem` |
| `Raza` | `raza`, `raza_slug` | Normalizada a `A/B` sin espacios; `(sin raza impresa)` o `—` → `Sin Raza` / `noraza` |
| `Coste` | `coste_oro` | Entero en texto; **`NULL` si es Oro** (el `0` impreso es el emblema) |
| `Fuerza` | `fuerza` | Entero en texto solo en `Aliado`; `NULL` en el resto |
| `Código` (sufijo o prefijo `INM`) | `rareza` | `U/M/R/C/V/L/S/SP`, `INM` → `Inmortal`, resto → `Promocional` |
| `Habilidad` | `habilidad` | Directo |
| `Habilidad` | `palabras_clave` | Derivado con `myl.engine.keywords.keywords_de` |
| `Ambientación` | `sabores` | Directo; `—` → vacío |
| `Autor` | `ilustrador` | Directo |
| `Código` | `codigo_coleccion` | Directo |
| `Archivo` | `imagen_local` | `Edicion Onyria/<archivo>` |
| `### NNN` | `numero_archivo` | `NNN` original |

La edición es:

```text
id: 169
slug: onyria
titulo: ONY - Onyria
orden: 79
es_imperio: 1
fecha_lanzamiento: NULL
valida_imperio_hasta: NULL
```

## 3. Decisiones de datos e identidad

- **Base separada (`myl_onyria.sqlite`):** evita colisiones de `numero`, no diluye partidas de Vigilantes/Drácula/Libertadores y mantiene intactas las otras tres bases.
- **Identidad forzada:** `meta`, vista `cartas_onyria` y triggers `cartas_edicion_onyria_insert` / `cartas_edicion_onyria_update` impiden mezclar cartas con `edicion_id != 169`.
- **Catálogo separado (`datos/programas_onyria/`):** `_comun.json` + `onyria.json` con **384 entradas esqueleto** (`completo: false`, `completo_carta: false`). No se toca `myl/engine/*`.
- **Rarezas mapeadas (0 sin rareza):** `14 Ultra Real`, `19 Mega Real`, `39 Real`, `80 Cortesano`, `80 Vasallo`, `9 Legendaria`, `5 Secreta`, `8 Real SP`, `50 Inmortal`, `80 Promocional`.
- **Razas y multirraza:** 181 `Sin Raza` (176 no-Aliados + 5 Aliados `(sin raza impresa)`: `3278 Nanna`, `3279 Cleopatra VII`, `3321 Malevolente`, `3333 Alicia en Wonderland`, `3351 Don Quijote`), 193 Aliados monoraza (`22 Bestia`, `20 Caballero`, `21 Dragón`, `21 Eterno`, `22 Faerie`, `22 Guerrero`, `22 Héroe`, `22 Sacerdote`, `21 Sombra`) y **10 Aliados multirraza** normalizados sin espacios:
  - `3335 El Rey y el Verdugo` (`Caballero/Guerrero`)
  - `3336 Jabberwocky Desatado` (`Dragón/Sombra`)
  - `3337 Líder del Comité` (`Bestia/Faerie`)
  - `3348 Atenea en Wonderland` (`Eterno/Héroe`)
  - `3349 Nefertiti de Corazones` (`Caballero/Sacerdote`)
  - `3356 Batallón de Ovejas` (`Bestia/Guerrero`)
  - `3362 Sancho Panza` (`Caballero/Guerrero`)
  - `3363 Dulcinea` (`Eterno/Héroe`)
  - `3364 Dorotea` (`Faerie/Sacerdote`)
  - `3365 Caballero Espejado` (`Caballero/Sombra`)

## 4. Plan por lotes y dificultad

`tools/analizar_onyria.py` colapsa las **103 variantes** (Foil, SP, Legendaria, Secreta, Promo) con su diseño representante (**281 diseños únicos**) y divide la implementación en **44 lotes** ordenados por dificultad (`Documentacion/jugabilidad/ONYRIA_COMPLEJIDAD.md`):

| Fase | Criterio | Lotes | Diseños únicos |
|---|---|---:|---:|
| **F0** | Reimpresiones exactas de Vigilantes / Drácula / Libertadores | 3 (lotes 01–03, 8/lote) | 24 (26 fichas) |
| **F1** | **N1 Base / N2 Simple** (1–2 cláusulas, primitivas directas) | 10 (lotes 04–13, 8/lote) | 77 |
| **F2** | **N3 Media** (2–3 cláusulas, condiciones, zonas o reducción) | 9 (lotes 14–22, 8/lote) | 70 |
| **F3** | **N4 Compleja** (combate/control/escalado o mecánica especial) | 13 (lotes 23–35, 6/lote) | 77 |
| **F4** | **N5 Compuesta** (multi-modo, copia/reemplazo o interacción compuesta) | 9 (lotes 36–44, 4/lote) | 33 |

### Mecánicas especiales detectadas para revisión con el especialista

Sin precedente textual directo en las tres ediciones previas (marcadas en F3/F4 para dictamen o revisión de núcleo antes de implementar):

- `cambiar_portador`: `#3125 Lord John Roxton`, `#3126 Roderick Usher`
- `cuando_mostrado`: `#3023 Hook`, `#3056 Long John Silver`, `#3098 Capitán Flint`
- `con una raza a tu elección` al entrar (`elegir_raza_etb`): `#3279 Cleopatra VII`, `#3321 Malevolente`
- `no puede bloquear`: `#3356 Batallón de Ovejas`
- `debe atacar todos tus turnos` + `no puedes atacar con otros aliados`: `#3099 Jonathan Harker`
- `sólo puede atacar el turno que entra` + `doble de daño`: `#3058 Quasimodo`
- Otras de alta complejidad ya conocidas pero delicadas: `intercambio_control` (`#3052 Nodens`), `gana_habilidad` (`#3149 A Través del Espejo`, `#3329 H.P. Lovecraft`, `#3346 Capa de Invisibilidad`), `repite` (`#3109 Semilla de Destrucción`), `copia` (`#3273 Endimión`, `#3303 Grimorio`), `en_vez_de` (`#3006 Dhampir`, `#3350 Mesa del Té`).

## 5. Observaciones de transcripción (sin modificar `Onyria.md`)

1. **8 diferencias tipográficas menores entre carta base y variante Foil/SP:**
   - `#144` vs `#243 Dr. Armitage`: `Imbloquable` vs `Imbloqueable`.
   - `#110` vs `#209 ¡Elemental!`: `Aliado Sherlock Holmes` vs `Aliado Holmes`.
   - `#037` vs `#076 En las Montañas de la Locura`, `#104` vs `#203 Melmoth el Errabundo`, `#106` vs `#205 Primer Shoggoth`, `#126` vs `#225 Roderick Usher`: `controlas` vs `controles` (en `#037`/`#076` también un espacio).
   - `#105` vs `#204 Lucy`: `una carta` vs `una carta carta`.
   - `#135` vs `#234 Oruga Feérica`: `una cartas` vs `una carta`.
   El agrupador de lotes las reúne en el mismo diseño único; al implementar se debe tomar como canónico el texto sin erratas de copia, verificando contra imagen si hay duda (`Sherlock Holmes` vs `Holmes` en `#110`/`#209`).
2. **4 pares con variante de acento o artículo en el nombre:**
   - `#003 Padre Dagon` (`U`) vs `#163 Padre Dagón` (`L`) — `CardDb` marca `es_unica` por igualdad exacta de nombre; `#003` es `U` (ya Única), mientras que `#163` (`L`) no hereda la marca `U` por la tilde salvo que se normalice o se confirme si comparten identidad de nombre.
   - `#132 Ángel Eistibus` (`V`) vs `#231 Angel Eístibus` (`V`, Foil).
   - `#017 Frankenstein o el Nuevo Prometeo` (`SP`) vs `#036 Frankenstein o el Moderno Prometeo` (`M`).
   - `#038 Viaje al Centro de la Tierra` (`SP`) vs `#077 Un Viaje al Centro de la Tierra` (`R`).
3. **24 diseños (26 fichas) con coincidencia textual exacta en ediciones previas:** `#014`/`#015 Drácula`, `#278 Nanna`, `#290..#309` (20 Oros Inmortales de Vigilantes), `#315 Dulce Canasta`, `#322 Invocar Anfibios`, `#381 Abu Simbel` y `#383 Dragón Dorado`.
4. **Imágenes PNG fuera del repositorio:** `imagen_local` conserva la ruta `Edicion Onyria/<archivo>.png`.

## 6. Utilidades de prueba y comandos

- `tests/plantilla_onyria.py`: `RUTA_DB_ONYRIA`, `DB_ONYRIA`, `CATALOGO_ONYRIA`, `partida_onyria`, `def_de_onyria`, `entrada_de_onyria`, `colocar_onyria`, `relleno_onyria`, `jugar_onyria`, `poner_oro_onyria`, `activar_onyria`, `responder_onyria`, `PlantillaOnyria`.
- `tests/test_onyria_terreno.py` y `tests/test_onyria_cobertura.py`.
- Perfil del runner: `python tests/run_all.py --perfil onyria --jobs 6`.

```text
python tools/importar_onyria.py
python tools/manifiesto_cobertura_onyria.py
python tools/manifiesto_cobertura_onyria.py --check-actualizado
python tools/analizar_onyria.py
python tools/analizar_onyria.py --check-actualizado
```

**No volver a ejecutar `importar_onyria.py` sin `--sin-catalogo` después de implementar programas**: sobrescribiría `datos/programas_onyria/onyria.json`.

## 7. Registro de avance por lotes

### F0 — Reimpresiones exactas (lotes 01–03)

| Lote | Fichas | Suite | Tests | Completas | Parciales |
|---|---:|---|---:|---:|---:|
| 01 | 8 | `tests/test_lote_onyria_01.py` | 15 | 8 | 0 |
| 02 | 9 | `tests/test_lote_onyria_02.py` | 21 | 9 | 0 |
| 03 | 9 | `tests/test_lote_onyria_03.py` | 23 | 9 | 0 |

- Programas copiados de las entradas ya probadas de Vigilantes, Drácula y
  Libertadores (incluidas sus `extensiones` de fragmentos, que completaban
  #0210, #0212, #0217, #0223 y #0236). Texto impreso de Onyria conservado
  literalmente; el manifiesto no reporta divergencias.

### F1 — N1 Base y N2 Simple (lotes 04–13)

| Lote | Fichas | Suite | Tests | Completas | Parciales | Pendientes |
|---|---:|---|---:|---:|---:|---:|
| 04 | 9 | `tests/test_lote_onyria_04.py` | 23 | 9 | 0 | 0 |
| 05 | 11 | `tests/test_lote_onyria_05.py` | 26 | 11 | 0 | 0 |
| 06 | 11 | `tests/test_lote_onyria_06.py` | 31 | 11 | 0 | 0 |
| 07 | 12 | `tests/test_lote_onyria_07.py` | 25 | 12 | 0 | 0 |
| 08 | 14 | `tests/test_lote_onyria_08.py` | 30 | 14 | 0 | 0 |
| 09 | 12 | `tests/test_lote_onyria_09.py` | 27 | 12 | 0 | 0 |
| 10 | 11 | `tests/test_lote_onyria_10.py` | 22 | 11 | 0 | 0 |
| 11 | 13 | `tests/test_lote_onyria_11.py` | 37 | 13 | 0 | 0 |
| 12 | 13 | `tests/test_lote_onyria_12.py` | 28 | 13 | 0 | 0 |
| 13 | 7 | `tests/test_lote_onyria_13.py` | 23 | 7 | 0 | 0 |
| **Total** | **113** | - | **246** | **113** | **0** | **0** |

- Total F0+F1: **139 fichas**, **139 completas**, **0 parciales** y **0
  pendientes**. No se ha falseado ninguna cláusula.
- Cerradas en esta pasada: #3110/#3209 y #3124/#3223 (filtro `aliado_holmes` y
  búsqueda en Castillo), #3041 Mr. Hyde (`requiere_fuente_raza`), #3072 Gatling
  (`limite_atacantes` dinámico por Oros), #3285 Trafalgar (contador
  `aliados_controlados_rival`), #3037/#3076 En las Montañas de la Locura
  (observador global `afectado` + `desterrar_tope`), #3080/#3120/#3219 La
  Isla del Tesoro (pago de Oro con la carta jugada), #3042 Dinosaurio
  Megalosaurus (disparador `gana_fuerza` filtrado por fuente) y #3053 Humpty
  Dumpty (entrada bajo control rival + obligación de atacar por Fuerza) y
  #3327 Y Vivieron Felices (restricción y robo de Fase Final desde el
  Destierro), #3373 Haquika Tasherit (reparto elegido de los sacerdotes
  mostrados) y #3269 Dodomeki (`si` con `carta_capturada_cumple` en una
  activada con objetivo declarado), #3175 Espectro del Padre (respuesta a la
  Destrucción de un Aliado propio y vía gratuita sin componentes) y
  #3081/#3180 Pulpo Colosal (Exhumar desde el Cementerio y estado
  `no_cancelable`) y #3330 E.A. Poe (pago sin tope y Destierro dinámico con
  robo por tipo) y #3270 Vlad Tepes (mirar privado de seis, jugar un Guerrero
  barato y barajar el resto) y #3147/#3246 El Horla (observador de Destierros
  por un Aliado y ETB de búsqueda con Destierro) y #3057 Sandokán (Fuerza de
  la carta mostrada y Cementerios sin habilidad hasta el próximo turno) y
  #3109/#3208 Semilla de Destrucción (mostrar hasta Oro con todas al Cementerio
  y repetición opcional pagando) y #3318 Envidia Mortal (tipo elegido, manos
  mostradas y comparación por tipo) y #3357 León Indiferente (pago mínimo,
  conversión y protección `no_sale`/`no_cambia_control`), #3139/#3238 Arthur
  Gordon Pym (daño de bloqueados anulado al bloquear y tope de agrupaciones) y
  #3334 Sabiduría de la Oruga (topes temporales de ataque y robo por efectos) y
  #3340 ¡Aquí Están Todos Locos! (copia completa de otro Aliado del mismo
  coste).
- Primitiva general: el evento `afectado` deja de entregarse solo a la carta
  afectada; `disparar_afectado` también avisa a los observadores EN JUEGO con
  un disparador `afectado` (con `hecho {tipo, jugador}`) y
  `_instantanea_afectables` captura el controlador previo de todas las cartas
  en juego.
- Primitiva general: el evento `pago_oro` viaja con la carta jugada
  (`parametros_extra["carta_jugada"]` y `hecho {tipo, coste, jugador}`), y
  `_resolver_cantidad_dinamica` resuelve `coste_carta` desde esa referencia.
  `gana_fuerza` viaja con la copia afectada (`carta_evento`) y el nombre de la
  fuente; `cuando.fuente_nombre_no` la excluye por nombre, y
  `modificar_fuerza`/`conceder_keyword` aceptan `carta: "evento"`.
  `ganar_control` acepta `carta: fuente/evento/portador` y `nuevo:
  rival/propio`; `auras_que_afectan(permitir_fuerza=True)` permite que
  `debe_atacar` filtre por Fuerza. Nuevo evento `jugada_anulada` (con
  `carta_evento` para `subir` la anulada), filtro `pago_oro` por `coste_min`
  de la carta jugada, evento `habilidad_usada` (al activar una habilidad, con
  `hecho {jugador, tipos}`), restricciones con `zona: destierro` activas desde
  el Destierro, disparadores `desde_zonas` fuera de juego (Fase Final) y
  `desterrar_mostradas` (reparto elegido de un conjunto mostrado). Las
  condiciones PURAS de un `si` (`carta_cumple`/`carta_capturada_cumple`)
  pueden referenciar un objetivo del Paso A: cuentan como uso válido de la
  ranura y no rompen la validación de refs de las activadas. La respuesta
  `en_respuesta` admite `evento: destruir_aliado_propio` (Aliado en juego
  controlado por el respondedor) y `puede_jugar_carta(..., como_respuesta=True)`
  distingue la ventana del Paso D del juego normal. Las ranuras con
  `de: propio/rival` sobre cartas FUERA de juego comparan por DUEÑO (no hay
  controlador), lo que habilita objetivos del Cementerio propio. `pagar_hasta`
  admite `n: "todas"`, se atribuye a la fuente en el evento y la fórmula
  `oros_pagados_hasta` (con `sumar`) alimenta `desterrar_tope` dinámico.
  `jugar_mostradas` admite `filtro` y el origen `castillo` (autorizado por el
  efecto); `barajar_mostradas` mezcla solo las copias miradas que siguen en el
  Castillo. Evento global `destierro_por_aliado` despachado al Destierro con
  fuente Aliado (observadores también desde la Mano). Regla global de
  Cementerio `sin_habilidad_en_cementerio` con `duracion: proximo_turno` y
  filtro opcional (todas las cartas). `mostrar.todas_reveladas_destino` mueve
  también las reveladas que no cumplen el requisito y la condición
  `pago_hasta_realizado` permite repetir un efecto tras el pago voluntario.
  Condición pura `mano_tipo_compara` (tipo efectivo en Mano, `de` y `cmp`).
  Condición `pago_coste_min` (Oros pagados por jugar la fuente) y estado
  temporal `no_cambia_control` (bloquea ganar/intercambiar control). Verbo
  `anular_dano_de_bloqueados` (anula el daño de los atacantes bloqueados) y
  restricción `limite_agrupaciones` con contador por turno. Tope temporal
  `limites_robos_efectos` consultado por `robar` (contador por jugador/turno).
  `convertir` con `copia_de` (tipo, Fuerza, raza, nombre y caja de texto del
  modelo) y ranura con `coste_igual_a`.
- Manifiesto global al cerrar F1 y F2: **233 completas**, 0 parciales, 151
  pendientes (F3/F4 fuera del encargo), 436 cláusulas, 588 tests
  `test_cNNNN_*`, 0 completas sin test por cláusula y 0 textos divergentes.
- Correcciones de auditoría aplicadas:
  - #3128/#3227 Tormenta Feroz: la primera cláusula se dispara desde el
    Cementerio y sube la propia carta (`desde_zonas: [Cementerio]`,
    `fuente_propia`).
  - #3054 Cheshire: modo Cementerio con un único objetivo y
    `destino_final: destierro` (soporte general de `destino_final` con `ref`).
  - #3176/#3323: «Barajar una carta de tu mano» es ahora un coste adicional
    de jugada (`coste_jugada`, Paso B, atómico, se paga aunque se Anule).
  - #3065 Jack: ETB obligatorio; aura de atacantes con `atacando_ahora`
    (solo durante el combate).
  - #3043 Watson: el Aliado armado puede ser de cualquier jugador
    (`de: cualquiera`).
  - #3156/#3255 Gran Maelström: dispara en la Fase Final de ambos jugadores.
  - #3083/#3182 Gabriel-Ernest: se juega desde el Cementerio con -2
    (`jugable_desde` + `coste_propio`, vía Exhumar sin keyword).
  - #3101/#3200 Profesor Challenger: salida en turno oponente con
    `condiciones: turno_oponente`.
  - #3037/#3076 En las Montañas: segunda cláusula con `buscar` (tope 4,
    todas, revelar); sigue parcial por el observador de la primera.
  - #3373 Haquika: se mantiene **parcial** porque `mostrar` asigna los
    grupos en orden fijo y no permite elegir cuál de los tres va al Destierro.
- Decisiones interpretativas registradas: AMB-354 (Axel), AMB-355 (Capilla,
  corregida con `ataco_este_turno` tras dictamen), AMB-356 (Carnacki),
  AMB-357 (Momificar) y AMB-358 (Holmes, conflicto de transcripción escalado).
- Dictamen del especialista (2026-12-03, solo lectura): A/B/C/D `CUBIERTA`
  con la corrección de B aplicada; E `CONFLICTO` de transcripción, default
  «Holmes» por subcadena y verificación de imagen pendiente.
- Bloqueos estructurales resueltos en esta pasada: copia completa de carta
  (#3340), turno extra (#3108/#3207), restricciones temporales conjuntas
  (#3357), coste compuesto de dos acciones (#3144/#3243), observadores
  globales de ataque o ganancia de Fuerza (#3042/#3139), pago de Oro con pasos
  de programa (#3080), jugar bajo control rival (#3094/#3150/#3093) y ventanas
  gratuitas de respuesta (#3175, #3343). Ya resueltos antes: reducción de
  coste por Aliado rival (#3285), límite dinámico de atacantes por Oros
  (#3072), filtro `aliado_coste_2`, `jugar_mostradas.sin_coste`
  (#3112/#3211) y la duración `hasta_fase_final_proximo_turno`
  (#3143/#3242).

### F2 — N3 Media (lotes 14–22, en curso)

| Lote | Fichas | Suite | Completas | Parciales | Pendientes |
|---|---:|---|---:|---:|---:|
| 14 | 14 | `tests/test_lote_onyria_14.py` | 14 | 0 | 0 |
| 15 | 9 | `tests/test_lote_onyria_15.py` | 9 | 0 | 0 |
| 16 | 15 | `tests/test_lote_onyria_16.py` | 15 | 0 | 0 |
| 17 | 8 | `tests/test_lote_onyria_17.py` | 8 | 0 | 0 |
| 18 | 13 | `tests/test_lote_onyria_18.py` | 13 | 0 | 0 |
| 19 | 8 | `tests/test_lote_onyria_19.py` | 8 | 0 | 0 |
| 20 | 9 | `tests/test_lote_onyria_20.py` | 9 | 0 | 0 |
| 21 | 12 | `tests/test_lote_onyria_21.py` | 12 | 0 | 0 |
| 22 | 6 | `tests/test_lote_onyria_22.py` | 23 | 6 | 0 | 0 |
| **Total** | **94** | - | **93** | **94** | **0** | **0** |

- Completas F2 en esta pasada: #3045 Otto, #3047 Noth-Yidik, #3127 Come
  Tiempo, #3131 Nyctelios, #3132 Ángel Eistibus, #3141 Randolph Carter,
  #3264 Cristalino Amarillo, #3271 Ilunga Mbili, #3276 Lamia, #3280 Ritual de
  Sombras, #3089 Bokrug, #3097 Corsario Negro, #3123 Gnoll, #3272 Odiseo,
  #3285 Trafalgar, #3311 Caperucita Roja, #3331 R. L. Stevenson, #3364
  Dorotea, #3382 Sheut, #3041 Mr. Hyde, #3072 Gatling, #3275 Mama Uqllu,
  #3274 Dís Pater, #3355 Dolor de Rocinante, #3277 Orcus y #3319 Manzana
  Envenenada; en esta sesión #3281 De Rodillas, #3073 Espada de Akmallah,
  #3018 Moby Dick, #3033 Londres, #3371 Jaculus, #3361 Biblioteca de
  Caballería, #3345 Huevos de Oro, #3347 Flechero, #3312 Lobo Malvado,
  #3316 Blanca Nieves, #3317 Reina Bruja, #3336 Jabberwocky Desatado,
  #3012/#3172 Estaca, #3013 Transilvania, #3268 Abramelin, #3034 Nunca
  Jamás, #3025 Van Helsing, #3085 Prendick, #3031 Garfio Pirata, #3038
  Viaje al Centro de la Tierra, #3117 Casa de Opio, #3074 París,
  #3095/#3194 Conejo Puntual, #3086/#3185 John Trelawney,
  #3158/#3257 El Mundo Perdido, #3051 Muerte Roja, #3133/#3232 Ziroonderel,
  #3007/#3167 Alicia, #3030/#3174 Poción del Mal, #3343 Puertas Grandes y
  Pequeñas, las variantes Foil
  #3226/#3230/#3231/#3240/#3234 (lote 14), #3184/#3216/#3220/#3222 (lote 18),
  #3077, #3229 y #3254 (lote 16) y #3188/#3196/#3214 (lote 21), que replican
  el programa de su representante.
- Primitivas generales añadidas para F2: `coste_jugada` (Paso B), `mostrar`
  con zonas Mano/Cementerio, `barajar` con cantidad dinámica por coste de un
  objetivo, `barajar_todas.excluir_fuente`, `requiere_fuente_raza` en
  descartes, `limite_atacantes` con `contar` (Oros), contador
  `aliados_controlados_rival`, filtros de Guerrero por coste y
  `aliado_o_totem_coste_1_o_menos`, contexto de instancia en
  `_candidatas_descartar`, el verbo general `desterrar_tope` (Destierra N
  del tope de un Castillo propio o rival sin ser daño) y
  `destino_si_anulado` con `{a: "oro_pagado", sin_habilidad: true}` (conversión
  de la carta anulada al Oro Pagado).
- Primitivas generales añadidas en esta sesión: `jugar_mostradas.sin_coste`,
  duración `hasta_fase_final_proximo_turno` (`EXP_TURNO_ORDINAL`) para
  `conceder_keyword`, `reduccion_por_desterrar.de_en_juego`, `portador` como
  referencia del Paso A en `jugar`, coste alternativo `destruir` con varias
  zonas, filtros `aliado_coste_2`, `aliado_caballero_portador_libre`,
  `aliado_dragon` y `aliado_dragon_coste_3_o_mas`,
  `barajar.quien_elige="rival"` (el rival elige su propio conjunto y se
  propaga la cantidad con `resultado_paso`), `cancelar` con
  `desterrar_si_coste_hasta`, `reduccion_por_descarte.filtro` y restricciones
  generales `atacar_coste_hasta_contar` (coste del Aliado frente a un contador
  de tipo) y `jugar` con filtro de nombre en Cementerio/Destierro; efecto
  temporal `revelar_mano_temporal` para «juega con su Mano descubierta»,
  `controlador_entrada` en `buscar`/`jugar` (pagador distinto del controlador
  de entrada), `mirar.revelar`/`conteo_mostradas`, observador global
  `gana_fuerza` (con `cuando: {jugador, tipos}` y límite por turno) despachado
  desde `_aplicar_modificar_fuerza`, `bonificar_proximo_talisman` con
  `sin_efecto`/`sujeto` (Talismán rival resuelto sin efecto) y `generar_oro`
  con cantidad dinámica (`coste_carta` de una carta movida por
  `registro_pasos`), `barajar` con la misma cantidad dinámica y restricción
  continua `prohibe: modificar_fuerza` (bloquea `modificar_fuerza` sobre las
  cartas alcanzadas), continua `tasa_habilidad` (recargo de Oro por activar
  habilidades de las cartas que alcanza un aura con `filtro` de Fuerza) y
  `mostrar` con cantidad dinámica, condición `portador_cumple` (filtro sobre
  el portador del Arma), `conceder_estado` con `carta: "portador"` y continua
  `prioridad_guerra` (prioridad inicial de la Guerra al controlador).
  Corrección: `contar_en_juego("arma")` cuenta también las Armas anexadas en
  las tres líneas, no solo la Línea de Apoyo. `permite_jugar` admite además la
  ventana `vigilia_oponente` (D.MOMENTOS: el rival del jugador del turno puede
  jugar el tipo declarado en `vigilia_inicio`), usada por #3074 París.
  `reduccion_por_mostrar` admite una `condicion` declarativa (se evalúa antes
  de ofrecer la muestra y al calcular el descuento) y `puede_cancelar_marco`
  reconstruye la jugada de origen para que las restricciones `ser_cancelado`
  con `primera_jugada` protejan las habilidades del primer Aliado del turno
  (#3086/#3185 John Trelawney). `capacidad_armas` admite `distintas: true`
  (limite por nombres unicos, validado al portar y revalidado) y
  `poner_en_juego` acepta `carta` por referencia (`"evento"`, `{"ref": ...}`)
  y `desde: "zona_actual"` para devolver a juego una carta desde su zona
  actual, usados por #3158/#3257 El Mundo Perdido. `Coste` admite
  `tipo: "compuesto"` con varias acciones independientes y `seleccion_en`:
  valida todas las partes antes de cobrar la primera y las paga en orden
  (#3144/#3243 Dr. Armitage). Cantidad dinámica `suma_coste_objetivos` para
  Botar tantas cartas como el coste impreso de una ranura de hasta dos cartas
  (#3051 Muerte Roja). `mostrar` admite `suma_fuerza_max` en un requisito:
  revela Aliados hasta que añadir el siguiente supere el umbral acumulado
  (#3133/#3232 Ziroonderel). `tasa_habilidad` como aura sobre cartas
  oponentes y restricción de jugador `tasa_poner_oro` (con `n` y
  `alcance: oponente`) añaden recargos condicionados al historial rival
  (#3007/#3167 Alicia). `sustituir_atacante` cambia el atacante único por
  otro Aliado propio en la Línea de Ataque, devuelve el original a Defensa y
  despacha su “cuando ataca”; `fuerza_evento` acepta también
  `carta_evento` (#3060 Hombre Invisible). Observadores temporales: un
  disparador declarado con `temporal: true` solo se despacha mientras exista
  una entrada vigente en `state.disparadores_temporales`; el verbo
  `activar_disparador_temporal` la registra hasta el final del turno y
  `_continuar_disparadores_entrada` fija el `jugador_programa` de la elección
  que abre la disparada a su controlador (no al jugador del evento), usados por
  #3030/#3174 Poción del Mal. Turno extra general `turno_extra` (consumido por
  `_avanzar_turno`, con supresión de daño al rival durante ese turno),
  `prevenir_proximo_dano.duracion: "turno"` para que el escudo caduque sin
  usarse, filtro `aliado_en_linea_ataque` y vía gratuita de respuesta con
  `condicion_ventana: dano_directo` (evento `afectar_jugador` con `verbo:
  botar`), usados por #3108/#3207 Viaje Temporal y #3343 Puertas Grandes y
  Pequeñas.
- Verificación final (2026-12-04): L4 completa **618/618 suites**,
  **1 478,4 s** con `--jobs 10`, EXIT=0, sobre las 233 fichas del encargo
  completas; fuzz completo y determinismo incluidos. L3 previa: 617/617
  suites, 365,7 s. `test_costes` (248 aserciones), `test_filtros` (342),
  perfil Onyria 24/24, manifiesto 233/0/151, analizador y 24 reimpresiones al
  día.

### Fase F3 — Sublote F3-A (2026-12-04)

- **Alcance:** 12 diseños únicos / 19 fichas completadas (`completo_carta: true`):
  `#3016`/`#3035` Alicia en el País de las Maravillas, `#3021` Shub-Niggurath,
  `#3046` Gusano Blanco, `#3055` Ahab, `#3079`/`#3119`/`#3218` Veinte Mil Leguas
  de Viaje Submarino, `#3088`/`#3187` Duque Glauru, `#3092`/`#3191` Ithaqua,
  `#3118`/`#3217` El Cuervo y Otros Poemas, `#3159`/`#3258` La Isla del Doctor
  Moreau, `#3266` Veela, `#3283` Desafío del Ingenio y `#3369` Necronomicon.
- **Primitivas generales añadidas (100% data-only):**
  - `myl/engine/zones.py` + `myl/engine/game.py`: nuevo evento de historial
    `"habilidad"` registrado al cometer habilidades activadas y al resolver
    habilidades disparadas no canceladas (usado por `#3055` Ahab con filtro
    combinado `["jugada", "habilidad"]`).
  - `myl/engine/game.py`: `limite_por_nombre` generalizado de booleano a
    booleano o entero positivo (almacenando `(turno, conteo)` en
    `_usos_por_nombre`), habilitando límites de 2 usos/turno por nombre desde
    Mano/Cementerio (`#3088`/`#3187` Duque Glauru).
  - `myl/engine/continuas.py` + `myl/engine/game.py`: restricción
    `limite_jugadas_sin_coste` por jugador y turno en `puede_jugar_carta`
    (respetando silencio de fuente) y registro `jugada_sin_coste` en historial
    cuando se juega con `sin_coste` o `sin_pagar_coste_impreso` (`#3369`
    Necronomicon).
  - `myl/engine/costes.py`: `solo_en_juego` extendido a `desterrar` sobre las
    cinco zonas en juego del pagador (`#3118`/`#3217` El Cuervo y Otros Poemas).
  - `myl/engine/efectos.py`: `buscar_castillo` añade `excluir_nombre_fuente`
    (`#3055` Ahab); `poner_en_castillo` añade `minimo` con `hasta=True`
    (`#3369` Necronomicon); `mostrar_y_elegir` resuelve sin abrir elección
    vacía cuando el modo elegido declara `n == 0` (`#3266` Veela).
- **Suite dedicada:** `tests/test_sublote_onyria_f3a.py` (37 tests, registrada
  en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f3a`).
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **252/384
    completas** (0 parciales, 132 pendientes, 472 cláusulas, 630 tests, 0
    completas sin test por cláusula, 0 textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`:
    345 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **25/25 suites OK** (6,5 s).

### Sublote F3-B — Combate, portadores, armas y restricciones (2026-12-04)

- **Alcance (12 diseños únicos / 17 fichas):**
  `#3032` Arpón Ballenero, `#3058` Quasimodo, `#3066` Novias de Drácula,
  `#3090`/`#3189` Skarl, `#3099`/`#3198` Jonathan Harker, `#3113`/`#3212`
  Lanza Sacra, `#3125`/`#3224` Lord John Roxton, `#3154`/`#3253` Peacemaker,
  `#3178` Ballesta Abismal, `#3179` Bastón de la Noche, `#3356` Batallón de
  Ovejas y `#3365` Caballero Espejado.
- **Primitivas generales añadidas (100% data-only):**
  - `myl/engine/condiciones.py`: soporte booleano `negar` en
    `fuente_entro_este_turno` (`#3058` Quasimodo) y ventana `"batalla"` en
    `_en_ventana` delegando en `timing.es_batalla` (`#3066` Novias de Drácula).
  - `myl/engine/filtros.py`: registrados `con_exhumar_o_sin_habilidad`,
    `arma_distinto_nombre_entre_ellas` (con `_relacion_buscar = "distinto_nombre"`)
    y `arma_con_portador_alternativo` (criterio AMB-327).
  - `myl/engine/efectos.py`: `mover_a_linea_ataque` admite referencias
    simbólicas vía `_carta_de_referencia` (como `carta: "fuente"` para `#3356`);
    `cambiar_portador` integrado en `_VERBOS_CON_OBJETIVO`, `_objetivo_con_efecto`
    y `_aplicar_paso_con_objetivo` para operar sobre objetivos declarados en
    Paso A (`#3125`/`#3224`).
  - `myl/engine/game.py`: registrado `"cambiar_portador": frozenset({"portador"})`
    en `Game._VERBOS_REF_HABILIDAD`.
- **Suite dedicada:** `tests/test_sublote_onyria_f3b.py` (40 tests, registrada
  en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f3b`).
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados y creados.
  - `tests/test_sublote_onyria_f3b.py -v`: **40/40 tests OK**.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **269/384
    completas** (0 parciales, 115 pendientes, 511 cláusulas, 669 tests, 0
    completas sin test por cláusula, 0 textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`:
    348 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **26/26 suites OK** (6,4 s).

### Sublote F3-C — Respuestas, prevenciones, modos mixtos y jugadas desde Cementerio (2026-12-04)

- **Alcance (12 diseños únicos / 14 fichas):**
  `#3023` Hook, `#3026` Conde Drácula, `#3059` Jim Hawkins, `#3069` Viaje en
  Globo, `#3091`/`#3190` Gobogeg, `#3138`/`#3237` Jane Eyre, `#3342` Trampa
  Dulce, `#3350` Mesa del Té, `#3354` Amor de Dulcinea, `#3367` Visión
  Heroica, `#3372` Gersemi y `#3377` General Washington.
- **Primitivas generales añadidas (100% data-only):**
  - `myl/engine/movimientos.py` + `myl/engine/efectos.py` + `myl/engine/game.py`:
    evento disparable `carta_mostrada` al revelar cartas en `mostrar` (encolado
    y despachado al terminar la acción con soporte de `cuando: {"tipo_fuente": ...}`
    desde cualquier zona, y `limite_por_nombre` generalizado también a
    disparadores; `#3023` Hook).
  - `myl/engine/zones.py` + `myl/engine/efectos.py` + `myl/engine/game.py` +
    `myl/engine/condiciones.py`: estado temporal de turno
    `prevenciones_dano_por_descarte` y verbo `prevenir_dano_por_descarte`
    (descarte voluntario de 1 carta en `_asignar_dano` y en `botar` por efecto)
    + condición declarativa `descarto_por_prevencion_dano` (`#3069` Viaje en
    Globo).
  - `myl/engine/game.py`: parámetros `solo_fuente: bool` y `de: "dueno"`
    (`inst.owner == jugador`) en ranuras `accion_prevenible` (`#3138`/`#3237`
    Jane Eyre y `#3354` Amor de Dulcinea); corrección de doble marca de uso en
    `_activar_habilidad_en_marco` para activadas con `veces_por_turno` y coste
    de Oro (`#3342` Trampa Dulce).
  - `myl/engine/state.py` + `myl/engine/game.py`: modo
    `"cambiar_portador_opcional"` en `al_salir_portador` (`#3342` Trampa Dulce).
  - `myl/engine/efectos.py` + `myl/engine/game.py`: `excluir_nombre_fuente: bool`
    en `jugar` y en ranuras de declaración, y descuento de pago B2
    `oros_menos: int` (puede reducir el pago a 0 sin alterar `coste_b1` para
    efectos de anulación; `#3377` General Washington).
- **Suite dedicada:** `tests/test_sublote_onyria_f3c.py` (31 tests, registrada
  en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f3c`).
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados y creados.
  - `tests/test_sublote_onyria_f3c.py -v`: **31/31 tests OK**.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **283/384
    completas** (0 parciales, 101 pendientes, 541 cláusulas, 699 tests, 0
    completas sin test por cláusula, 0 textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`:
    348 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **27/27 suites OK** (7,5 s).

### Sublote F3-D — Destierro, Cementerio, costes compuestos y destino por origen (2026-12-04)

- **Alcance (12 diseños únicos / 18 fichas):**
  `#3008`/`#3168` Dr. Frankenstein, `#3028` Cuervo Nocturno, `#3061` Dr. Moreau,
  `#3102`/`#3201` Mina Harker, `#3105` Lucy, `#3106` Primer Shoggoth,
  `#3107`/`#3206` Lenore, `#3116`/`#3215` Leng, `#3137`/`#3236` Vathek,
  `#3152`/`#3251` Jauría, `#3313` Cruzar el Bosque y `#3378` Animita.
- **Primitivas generales añadidas (100% data-only):**
  - `myl/engine/efectos.py`: ampliado `_calcular_conteo` para aceptar
    `"reserva_oro"` y `"oro_pagado"` (`#3116`/`#3215` Leng).
  - `myl/engine/continuas.py` + `myl/engine/game.py`: añadido `"exhumar": K.KW_EXHUMAR`
    en `continuas._bit_keyword` y consulta directa a `keywords_con_auras` en
    `Game._tiene_exhumar` para Exhumar concedido por continua desde Cementerio
    (`#3028` Cuervo Nocturno).
  - `myl/engine/game.py`: habilitado `CardType.TALISMAN` en `_validar_via_destierro`,
    `_validar_resolucion_talisman` / `_validar_resolucion_con_modos` / `_validar_resolucion_dict`,
    `_jugar_carta` y `_acciones_jugar` (`via_destierro`); soporte de `destino_final`
    condicional `{"por_origen": {"mano": "destierro", "destierro": "barajar_castillo"}}`
    (y `"barajar_castillo"` en anulación) aplicado en Paso E tanto al resolver
    como al ser Anulado (`#3313` Cruzar el Bosque).
  - `myl/engine/costes.py` + `myl/engine/game.py`: soporte de `fuente: true` y
    `otra` en `accion: "poner_en_castillo"` (validación previa atómica, selección
    de orden y pago antes del Paso D; `#3028` Cuervo Nocturno).
- **Suite dedicada:** `tests/test_sublote_onyria_f3d.py` (44 tests, registrada
  en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f3d`).
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados y creados.
  - `tests/test_sublote_onyria_f3d.py -v`: **44/44 tests OK**.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **301/384
    completas** (0 parciales, 83 pendientes, 583 cláusulas, 742 tests, 0
    completas sin test por cláusula, 0 textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`:
    348 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **28/28 suites OK** (8,7 s).

### Sublote F3-E — Castillos protegidos, revelación sin barajar, anulación parcial y salidas por efecto (2026-12-04)

- **Alcance (10 diseños únicos / 15 fichas):**
  `#3010`/`#3170` Reflejo Maldito, `#3011`/`#3171` Perder la Razón,
  `#3048` Septimus, `#3056` Long John Silver, `#3067` Hundir Barcos,
  `#3082`/`#3181` Dinosaurio Allosaurus, `#3098`/`#3197` Capitán Flint,
  `#3103`/`#3202` Lobon, `#3325` El Cazador y `#3332` Conan Doyle.
- **Primitivas generales añadidas (100% data-only):**
  - `myl/engine/state.py` + `myl/engine/game.py` + `myl/engine/efectos.py`:
    restricción temporal `prohibiciones_botar_desterrar_castillos` (verbo
    `prohibir_botar_y_desterrar_castillos`, vigencia `proximo_turno`, consulta
    pura `castillos_protegidos_efectos`) evaluada en `efectos.botar` y en
    `Game.desterrar_varias` cuando la carta está en `Zone.CASTILLO` por efecto
    (sin bloquear daño de combate ni costes); soporte de `cualquier_cantidad: true`
    en `barajar` con `suma_coste_max` (`#3010`/`#3170`).
  - `myl/engine/efectos.py` + `myl/engine/game.py`: parámetro `reordenar: bool = True`
    en `mirar` (y disparo `registrar_cartas_mostradas` al revelar), verbo
    `poner_oro_pagado_mostradas` leyendo `game._referencia_mostradas` sin consumir
    la cuota manual de Vigilia, y soporte de `elegir_entre` con `durante_resolucion: true`
    en `resolucion_talisman` (`#3011`/`#3171`).
  - `myl/engine/movimientos.py` + `myl/engine/game.py`: captura de `razas_fuente`
    en `registrar_cartas_mostradas` y filtro `raza_fuente` en `CLAVES_CUANDO["carta_mostrada"]`
    (`#3056`, `#3098`/`#3197`).
  - `myl/engine/game.py` + `myl/engine/efectos.py`: inmunidad parcial `no_anulable_por`
    evaluada en `puede_anular_marco` contra `tipo_efectivo(fuente)`, filtro
    `requiere_solo_efecto` en disparadores `descarte`, y parámetro `desde` en
    `convertir` para convertir una carta en Cementerio en Oro sin habilidad en
    `Zone.ORO_PAGADO` (`#3067`).
  - `myl/engine/game.py`: soporte de `jugable_sin_coste_si` en `_coste_alternativo_de`
    (respetando `limite_jugadas_sin_coste` de `AMB-430`) y habilitación en ventanas
    `solo_talismanes` cuando la carta declara `momentos_jugar: ["guerra"]` (`#3325`).
  - `myl/engine/zones.py` + `myl/engine/game.py`: evento de historial `"salida_efecto"`
    registrado en `_preparar_salidas_lote` sobre el controlador del efecto causante
    (excluyendo daño de combate, costes y reglas de arrastre), consultable vía
    `historial` para `#3332` Conan Doyle en Fase Final propia u oponente.
- **Suite dedicada:** `tests/test_sublote_onyria_f3e.py` (27 tests, registrada
  en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f3e`).
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados y creados.
  - `tests/test_sublote_onyria_f3e.py -v`: **27/27 tests OK**.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **316/384
    completas** (0 parciales, 68 pendientes, 605 cláusulas, 768 tests, 0
    completas sin test por cláusula, 0 textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`:
    348 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **29/29 suites OK** (9,5 s).
### Cierre Sublote F3-F (2026-12-04)
- **Alcance:** 10 diseños únicos / 11 fichas (`#3052` Nodens, `#3134`/`#3233` Tweedledum y Tweedledee, `#3279` Cleopatra VII, `#3314` Descubrir Disfraz, `#3328` Julio Verne, `#3341` Jurado Descontento, `#3344` Zapatillas Rojas, `#3352` Honor del Quijote, `#3362` Sancho Panza, `#3370` Trofeo de Cazador), todas marcadas `completo: true` y `completo_carta: true` en `datos/programas_onyria/onyria.json`.
- **Decisiones registradas:** `AMB-447` (F1 `#3328` Julio Verne), `AMB-448` (F2 `#3370` Trofeo de Cazador) y `AMB-449` (F3 `#3362` Sancho Panza) en `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`.
- **Primitivas data-only añadidas:**
  - `myl/engine/continuas.py`: contador `cartas_coste_0_o_ajenas` en `CONTADORES2` (`#3134`/`#3233`), `ambito: "nombrada"` en `alcanza_aura` y soporte de zonas en `tasas_habilidad_continuas` (`#3344`), flags continuos `no_bloqueable_por_mayor_fuerza` (`#3279`) y `controla_bloqueo_oponente` (`#3362`), acotación de `limite_jugadas_por_tipo` por `jugador`/`tipo_carta`/`esta_vigilia` (`#3370`), y restricciones `solo_desde_mano` / `solo_pagando_coste` en `puede_jugar_carta` (`#3328`).
  - `myl/engine/filtros.py`: predicados `no_dueno` y `aliado_o_totem_no_dueno` (`#3341`).
  - `myl/engine/condiciones.py`: parámetro opcional `tipo_carta` en `cartas_en_mano` (`#3370`).
  - `myl/engine/modcoste.py` + `myl/engine/game.py`: contador `cartas_jugadas_rival_turno`, reducción propia opcional/variable (`hasta: true`, `_ofrecer_reduccion_propia_variable`, `reduccion_propia_elegida`, `#3352`), decisor real y lectura del defensor en `TP.DECLARAR_BLOQUEO` para `controla_bloqueo_oponente` (`#3362`), chequeo de `no_bloqueable_por_mayor_fuerza` (`#3279`), `excluye_fuente` en `restricciones_que_afectan_a_si_misma` (`#3279`), `solo_desde_mano` / `solo_pagando_coste` en `_jugar_carta` y `puede_jugar_por_efecto` (`#3328`), `conceder_limite_jugadas_por_tipo` con `jugador`/`tipo_carta`/`esta_vigilia` (`#3370`), y `controlador_origen`/`razon` en `_registros_pasos` (`#3341`).
  - `myl/engine/state.py` + `myl/engine/efectos.py`: verbo `elegir_raza` (`#3279`), `coste_max` en `nombrar` (`#3344`), `nombre_de_objetivo` en `buscar_castillo` (`#3314`), `cualquier_cantidad` en `subir`, `de_paso`/`zona_requerida` en `retardar` y `bonus_fuerza`/`fuerza_al_entrar` en `jugar` (`#3328`), `controlador`/`razon` en `_movimientos_de_registro` (`#3341`), y `de`/`tipo_carta`/`esta_vigilia` en `limitar_jugadas_por_tipo` (`#3370`).
- **Suite dedicada:** `tests/test_sublote_onyria_f3f.py` (24 tests, registrada en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f3f`).
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados y creados.
  - `tests/test_sublote_onyria_f3f.py -v`: **24/24 tests OK**.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **327/384 completas** (0 parciales, 57 pendientes, 626 cláusulas, 791 tests, 0 completas sin test por cláusula, 0 textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`: 350 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **30/30 suites OK** (12,1 s pared).

### Cierre Sublote F3-G y cierre 100% de Fase F3 (2026-12-04)
- **Alcance:** 9 diseños únicos / 10 fichas (`#3019` Lupin, `#3044` Nemo, `#3068` Lucha de Saurios, `#3149`/`#3248` A Través del Espejo, `#3329` H.P. Lovecraft, `#3338` Desafío de Humpty Dumpty, `#3339` Comité de Animales, `#3346` Capa de Invisibilidad, `#3359` Yelmo de Mambrino), todas marcadas `completo: true` y `completo_carta: true` en `datos/programas_onyria/onyria.json`. Con este sublote queda **cerrada al 100% la Fase F3** (Sublotes F3-A a F3-G: 104 fichas implementadas en Fase F3).
- **Decisiones registradas:** `AMB-450` (G1 `#3019` Lupin), `AMB-451` (G2 `#3068` Lucha de Saurios) y `AMB-452` (G3 `#3338` Desafío de Humpty Dumpty) en `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`.
- **Primitivas data-only añadidas:**
  - `myl/engine/efectos.py`: verbo general `convertir_en_armas_y_portar` (0..N cartas en juego con `suma_coste_max`, conversión permanente a Arma `sin_habilidad` y asignación a Aliados propios con capacidad libre, `#3019`).
  - `myl/engine/state.py` + `myl/engine/game.py` + `myl/engine/costes.py` + `myl/engine/efectos.py`: marca temporal por turno `jugar_primera_botada_nombre`, registro `_ultima_barajada_efecto` en `_barajar_una`, verbo `programar_jugar_primera_botada` y hook `_ofrecer_jugar_primera_botada` desde `despachar_botadas` y coste `botar` para ofrecer jugada opcional sin coste desde Cementerio la primera vez que el rival Bote ese nombre en el turno (`#3068`).
  - `myl/engine/efectos.py` + `myl/engine/game.py`: `zonas_origen` y `permitir_fuera_de_juego=True` en `_declaracion_habilidad_copiada`, `_fuentes_para_copiar`, `_copiar_habilidad_a`, `copiar_habilidad` y `_params_conversion` (copia desde Cementerio en `#3149`/`#3248` y `copia_de` desde Mano rival en `poner_en_juego` para `#3338`).
  - `myl/engine/game.py` + `myl/engine/efectos.py`: inmunidad parcial `no_anulable_por_coste_max` en `puede_anular_marco` y `no_prevenible_por_coste_max` en `puede_prevenir_marco`; `de="ambos"` en `controladas_con_filtro`, `n` dinámico (`_resolver_cantidad_dinamica`) y `raza: "elegida"` en `poner_en_juego` desde `tope_castillo` (`#3339`).
  - `myl/engine/game.py` + `myl/engine/efectos.py`: `grupo_limite` compartido en `_usos_disparador_en_copia` / `_marcar_disparador_usado_en_copia` y `alcance: "ambos"` en `_tope_castillo_seleccionado` / `_poner_tope_castillo_en_juego` (`#3359`).
- **Suite dedicada:** `tests/test_sublote_onyria_f3g.py` (22 tests, registrada en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f3g`).
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados y creados.
  - `tests/test_sublote_onyria_f3g.py -v`: **22/22 tests OK**.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **337/384 completas** (0 parciales, 47 pendientes, 642 cláusulas, 812 tests, 0 completas sin test por cláusula, 0 textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`: 350 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **31/31 suites OK** (11,7 s pared).

### Auditoría completa e integración final Fase F3 (2026-12-04)
- **Auditoría exhaustiva tras integración de `F3_COMPLETA`:**
  - Revisión de los 77 diseños únicos y 29 variantes de F3 (106 fichas totales), lectura línea por línea del diff completo de `myl/engine/efectos.py` y `myl/engine/game.py` (+2.687 inserciones / -319 borrados en `myl/engine/*` sobre `71e1f94`, 0 menciones a edición/números de carta/`ev.turno`) y auditoría línea por línea de los 225 tests de `tests/test_sublote_onyria_f3a..f3g.py` (5.999 líneas leídas, 0 tests cosméticos).
  - **Correcciones en motor (`100% data-only`):**
    - `myl/engine/efectos.py` (`_barajar_cementerio_elegido`): excluye Cementerios con menos de `minimo` cartas elegibles cuando `de == "elegir"` y `hasta=False`, evitando el deadlock reproducido en el stress test (`seed=182` con `#3137` Vathek).
    - `myl/engine/efectos.py` (`_ALIAS_TOPE_CASTILLO_PONER_EN_JUEGO` + `_tope_castillo_seleccionado`): agrega el alias opt-in `"tope_castillo_elegido": "ambos"` para `#3359` Yelmo de Mambrino y restaura `ErrorDeEfecto` cuando se usa `desde="tope_castillo"` con `alcance="ambos"`, preservando íntegro el contrato de `tests/test_estirpe_maldita.py`.
    - `myl/engine/costes.py`: añade `"mostrar"` a `ACCIONES_FUENTE_PROPIA` (validado en `Zone.MANO` antes de cobrar Oro) para soportar costes de revelación de la propia fuente (`#3088`/`#3187`).
    - `myl/engine/efectos.py` + `myl/engine/game.py`: añade `permitir_destierro` (opt-in, default `False`) e `incluir_fuente` a `subir`/`_estado_subir`/`resolver_subir`, permitiendo subir cartas del Destierro cuando el verbo lo autoriza (`#3113`/`#3212`) e incluir la propia fuente en juego junto al Cementerio (`#3079`/`#3119`/`#3218`).
    - `myl/engine/efectos.py` + `myl/engine/game.py`: soporte `en_medida_de_lo_posible` en ranuras `objetivos_declaracion` (`#3105`/`#3204`), completitud de kwargs `reentrada` en `_ofrecer_reduccion_propia_variable`, y habilitación de `carta="fuente"` con `desde="mano"` en `poner_en_oro_pagado` (`#3016`/`#3035`).
  - **Correcciones en catálogo (`datos/programas_onyria/onyria.json`) y pruebas:**
    - `#3088`/`#3187` Duque Glauru (mostrar propia fuente como coste Paso B); `#3046`, `#3055`, `#3369`, `#3021` y `#3066` (`limite: "en_tu_turno"`); `#3125`/`#3224`, `#3113`/`#3212` y `#3365` (sustitución de `buscar` por `subir`/`jugar` sin disparar observadores de búsqueda); `#3056` Long John Silver (precondición de 1 Aliado en Mano); `#3079`/`#3119`/`#3218` (`incluir_fuente: true`); `#3105` (`minimo: 2`, `en_medida_de_lo_posible: true`); `#3359` (`desde: "tope_castillo_elegido"`); variantes Foil faltantes `#3204` Lucy y `#3205` Primer Shoggoth completadas y testeadas; y ajustes menores en `#3008`/`#3168`, `#3367` (`una_vez_por_turno: false`) y `#3016`/`#3035` (`desde: "mano"`).
  - **Verificación de cierre (post-auditoría y post-fix `tope_castillo_elegido`):**
    - **Manifiesto y matriz:** `384 cartas | completas 339 | parciales 0 | pendientes 45 (F4) | 646 cláusulas | 817 tests | 0 completas sin test | 0 textos divergentes`; validador `CP-NNN` OK.
    - **Suites focalizadas y perfil Onyria:** `test_estirpe_maldita.py` + `test_poner_en_juego*` + `test_sublote_onyria_f3g.py` (**119/119 OK**), `test_programas.py` (**2701 aserciones, 0 fallos**), `test_costes.py` (**267 aserciones, 0 fallos**), `test_filtros.py` (**350 aserciones, 0 fallos**), `--perfil onyria --jobs 6` (**31/31 suites OK**, 7.7s pared).
    - **Stress test F3 (106 cartas F3 + Oros):** **200/200 partidas limpias**, 0 fallos (incluyendo `seed=182`, 105/106 en mazos, 92/106 jugadas en vivo; realizado tras corregir `seed=182` y antes del ajuste de alias `#3359`, luego cubierto en L3/L4 y `test_sublote_onyria_f3g.py`).
    - **Regresión L3 (`--perfil lote --jobs 6`):** **624/624 suites OK** y **300/300 partidas limpias** (407.1s pared).
    - **Regresión L4 (`--perfil completo --jobs 10`):** **625/625 suites OK** y **2500/2500 partidas limpias** (`determinismo_hashseed` OK, 1785.0s pared).

### Fase F4 — Cierre Sublote F4-A (2026-12-04)
- **Alcance:** 9 diseños únicos nuevos + 2 variantes Foil de F3-D = **16 fichas** (`#3204` Lucy Foil, `#3205` Primer Shoggoth Foil, `#3004`/`#3164` Ángel Vengador, `#3005`/`#3165` Peter Pan, `#3039`/`#3078` Las Aventuras de Sherlock Holmes, `#3142`/`#3241` Lady Madeline, `#3145`/`#3244` Mung, `#3262` Pipin el Breve, `#3326` Siete Enanos, `#3351` Don Quijote, `#3366` La Mancha), todas marcadas `completo: true` y `completo_carta: true` en `datos/programas_onyria/onyria.json`.
- **Decisiones registradas:** `AMB-453` (F4A-1 `#3142`/`#3241` Lady Madeline: disparo «Cuando sea Desterrado» desde cualquier zona mediante `salida` + `movida` desde `["Mano", "Cementerio", "Castillo"]`, coherente con `AMB-356`) en `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`.
- **Primitivas data-only añadidas:**
  - `myl/engine/continuas.py`: contador genérico `cartas_en_zona` en `CONTADORES2` (soporta `zonas`/`zona`, `de`, `excluye_fuente`, `mismo_nombre_fuente` y `filtro` vía `cumple_filtro`, usado en `#3039`/`#3078` y `#3262`).
  - `myl/engine/efectos.py`: soporte de `cualquier_cantidad=True` en `barajar` cuando `objetivo == "cementerio"` (`#3004`/`#3164`) y parámetro `mismo_nombre_fuente: bool = False` en `buscar_castillo` (`#3039`/`#3078`).
  - `myl/engine/filtros.py`: fallback a `bool(getattr(d, "texto_flags", 0) & KW_IMBLOQUEABLE)` en `_con_imbloqueable` cuando `inst is None or game is None` y registro del filtro `aliado_imbloqueable_o_caballero_o_arma_coste_2_o_menos` (`#3262`).
  - `myl/engine/cards.py` + `myl/bot/deckbuilder.py`: soporte declarativo `sin_limite_copias` (`CardFlag.SIN_LIMITE_COPIAS`, `CardDef.sin_limite_copias`, exención del tope de 3 copias en `Deck.validar` y `construir_mazo`, `#3326`).
- **Suite dedicada:** `tests/test_sublote_onyria_f4a.py` (43 tests, registrada en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f4a`). También se alineó `_neutralizar` en `tests/test_sublote_onyria_f3b.py` y `tests/test_sublote_onyria_f3g.py` con `neutralizar_onyria` para limpiar `continuas_declaradas`/`restricciones_declaradas` de fixtures inertes (`#3005` Peter Pan).
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados y creados.
  - `tests/test_sublote_onyria_f4a.py -v`: **43/43 tests OK**.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **353/384 completas** (0 parciales, 31 pendientes, 683 cláusulas, 853 tests, 0 completas sin test por cláusula, 0 textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`: 351 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **32/32 suites OK** (14,1 s pared).

### Fase F4 — Cierre Sublote F4-B (2026-12-04)
- **Alcance:** 9 diseños únicos / **10 fichas** (`#3003`/`#3163` Padre Dagon / Padre Dagón, `#3049` Angel Gadreel, `#3063` Wendy, `#3064` James Moriarty, `#3321` Malevolente, `#3360` Cueva de Montesinos, `#3363` Dulcinea, `#3368` Miguel de Cervantes, `#3374` Hattori Hanzo), todas marcadas `completo: true` y `completo_carta: true` en `datos/programas_onyria/onyria.json`.
- **Decisiones registradas:** `AMB-454` (F4B-1 `#3360` Cueva de Montesinos), `AMB-455` (F4B-2 `#3374` Hattori Hanzo) y `AMB-456` (F4B-3 `#3003`/`#3163` Padre Dagon / Padre Dagón) en `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`.
- **Primitivas data-only añadidas:**
  - `myl/engine/movimientos.py` + `myl/engine/game.py`: emisión de `"coste": d.coste_oro` en el `hecho` de `jugada_anulada` (`_cerrar_jugada_anulada`) y soporte de `coste_min`/`coste_max` en `CLAVES_CUANDO["jugada_anulada"]` (`#3368`).
  - `myl/engine/state.py` + `myl/engine/continuas.py` + `myl/engine/game.py` + `myl/engine/efectos.py`: contador `entradas_no_oro_por_jugador_turno` en `state.py` (incrementado en `_registrar_entrada_para_limites`), soporte de `max_por_turno` y `alcance: "rival"` en `continuas.py`, y consulta de restricción continua `prohibe: "poner_en_juego_no_oro"` en `puede_entrar_en_juego` y `efectos.poner_en_juego` (`#3003`/`#3163`).
  - `myl/engine/game.py`: soporte de `n: "todos"` (`minimo: 1`, selección libre de cualquier subconjunto `1..k`) en `_normalizar_ranura_prevenible`, `_umbral_declaracion` y selectores de `accion_prevenible` (`#3003`/`#3163`).
  - `myl/engine/movimientos.py` + `myl/engine/game.py` + `myl/engine/efectos.py`: hook síncrono previo `antes_mover_cementerio` (`_toca_cementerio_antes`, `disparar_observadores_antes_mover_cementerio`) antes de `barajar` o `desterrar` sobre `Zone.CEMENTERIO`, despachando observadores declarados en `Zone.CEMENTERIO` (`#3360`).
- **Suite dedicada:** `tests/test_sublote_onyria_f4b.py` (27 tests, registrada en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f4b`).
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados y creados.
  - `tests/test_sublote_onyria_f4b.py -v`: **27/27 tests OK**.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **363/384 completas** (0 parciales, 21 pendientes, 706 cláusulas, 879 tests, 0 completas sin test por cláusula, 0 textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`: 351 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **33/33 suites OK** (13,7 s pared).

### Fase F4 — Cierre Sublote F4-C (2026-12-04)
- **Alcance:** 8 diseños únicos / **12 fichas** (`#3001`/`#3161` El Monstruo, `#3006`/`#3166` Dhampir, `#3022` Sombrerero Loco, `#3084`/`#3183` Dorian Gray, `#3126`/`#3225` Roderick Usher, `#3273` Endimión, `#3335` El Rey y el Verdugo, `#3375` Imentet), todas marcadas `completo: true` y `completo_carta: true` en `datos/programas_onyria/onyria.json`.
- **Decisiones registradas:** `AMB-457` (F4C-1 `#3006`/`#3166` Dhampir: mostrar un Aliado de la mano es requisito obligatorio vía `pagar_coste_disparador`) y `AMB-458` (F4C-2 `#3084`/`#3183` Dorian Gray: siempre pone `k + 1` cartas del tope del Castillo en tu mano, incluso con `k = 0` o mano vacía) en `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`.
- **Primitivas data-only añadidas:**
  - `myl/engine/game.py`: soporte de `minimo` opcional en `reduccion_por_mostrar` (defecto `1`, permitiendo `0` en `_config_reduccion_por_mostrar`, `_minimo_reduccion_por_mostrar`, `coste_efectivo`, `_reduccion_mostrar_maxima` y `_ofrecer_mostrar_para_reducir`, `#3335`) y en `reduccion_por_descarte` (defecto `0`, permitiendo `1` en `_config_reduccion_por_descarte`, `_ofrecer_descarte_para_reducir` y `_jugar_carta`, `#3001`/`#3161`).
  - `myl/engine/efectos.py`: soporte de `cualquier_cantidad=True` en `barajar` con `objetivo="mano"` (`#3084`/`#3183`), nuevo verbo genérico `mover_tope_castillo_a_mano` (admite `n` dinámico vía `_resolver_cantidad_dinamica`, respeta `prohibicion_poner_en_mano`, no cuenta como Robar y aplica D17, `#3084`/`#3183`), y soporte `carta="elegir"` en `cambiar_portador` (`#3126`/`#3225`).
  - `myl/engine/filtros.py`: registrados los filtros `aliado_faerie` (`#3375`) y `aliado_heroe` (`#3273`).
- **Suite dedicada:** `tests/test_sublote_onyria_f4c.py` (30 tests, registrada en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f4c`). Se neutralizaron además los fixtures inertes que empleaban `#3001` o `#3022` en `test_lote_onyria_13.py`, `test_sublote_onyria_f3e.py`, `test_sublote_onyria_f4a.py` y `test_sublote_onyria_f4b.py`.
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados y creados.
  - `tests/test_sublote_onyria_f4c.py -v`: **30/30 tests OK**.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **375/384 completas** (0 parciales, 9 pendientes, 736 cláusulas, 909 tests, 0 completas sin test por cláusula, 0 textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`: 353 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **34/34 suites OK**.

### Fase F4 — Cierre Sublote F4-D y 100% de la Edición Onyria (2026-12-04)
- **Alcance:** 7 diseños únicos / **9 fichas** (`#3002`/`#3162` Sherlock Holmes, `#3009`/`#3169` Cthulhu, `#3020` Jabberwocky, `#3267` Inti, `#3324` Nombre de Horus, `#3337` Líder del Comité, `#3358` Regresa la Razón), todas marcadas `completo: true` y `completo_carta: true` en `datos/programas_onyria/onyria.json`, alcanzando el **100% de la edición Onyria (`384/384` completas, `0` parciales, `0` pendientes)**.
- **Decisiones registradas:** `AMB-459` (F4D-1 `#3002`/`#3162` Sherlock Holmes: modal exclusiva de origen entre cartas en juego no-Oro, tope de Castillo propio o tope de Castillo oponente), `AMB-460` (F4D-2 `#3009`/`#3169` Cthulhu: escala ambas acciones por cada Aliado que controles — `N` destierros del tope y hasta `2N` barajadas de un Cementerio) y `AMB-461` (F4D-3 `#3267` Inti: solo habilidades activadas de un Tótem en juego propio/rival o en tu Cementerio vía `permitir_activar_fuera` extendido) en `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`.
- **Primitivas data-only añadidas:**
  - `myl/engine/state.py` + `myl/engine/continuas.py` + `myl/engine/game.py` + `myl/engine/efectos.py`: lista `GameState.nombres_sin_habilidad` + parámetro `silencio_persistente: bool = False` en `nombrar` (y verificación de `hasta_turno` en `continuas._estado_silencio_calc` + limpieza al avanzar turno en `_avanzar_turno`), para que el silencio por nombre sobreviva si la fuente sale del juego y caduque limpiamente en `hasta_turno` (`#3337`).
  - `myl/engine/efectos.py` + `myl/engine/game.py`: generalización de `permitir_activar_fuera` y `_permiso_activar_fuera` / `_acciones_activadas` con `tipo: str | None = None`, `coste_max: int | None = 2`, `dueno_zonas_fuera: str = "ambos"` e `incluir_en_juego: bool = False` (`#3267`).
  - `myl/engine/efectos.py`: parámetros `hasta: bool = False`, `suma_coste_max: int | None = None` y `ganar_control: bool = False` en `convertir`/`_convertir_cartas` (`#3002`/`#3162`, `#3009`/`#3169`); soporte dinámico de `n: int | dict` vía `_resolver_cantidad_dinamica` en `desterrar_tope_castillo_elegido` (`#3009`/`#3169`).
  - `myl/engine/efectos.py` + `myl/engine/game.py`: fórmula `"fuerza_impresa"` en `_valor_de_carta`/`_resolver_cantidad_dinamica`/`_ref_en_cantidad` y nuevo verbo genérico `mirar_ambos_castillos` (registrado en `_VERBOS` y `VERBOS_CON_REF_OBJETIVO`) que mira las primeras `N` cartas de ambos Castillos, elige entre poner tus cartas en tu Mano o las oponentes en su Cementerio, y abre `ORDEN` para el Castillo restante (`#3358`).
- **Suite dedicada:** `tests/test_sublote_onyria_f4d.py` (23 tests cubriendo cada cláusula de las 9 fichas, variantes Legendarias `#3162`/`#3169`, `AMB-459`/`AMB-460`/`AMB-461`, persistencia y expiración de `silencio_persistente`, `mirar_ambos_castillos` con ambas ramas y Fuerza impresa vs. modificada, y permisos de `permitir_activar_fuera`), registrada en `tests/run_all.py` bajo `--perfil onyria` como `onyria_sublote_f4d`.
- **Verificación (2026-12-04, entorno remoto, `--jobs 2`):**
  - `py_compile`: OK sobre todos los módulos modificados y creados.
  - `tests/test_sublote_onyria_f4d.py`: **23/23 tests OK**.
  - `tools/manifiesto_cobertura_onyria.py --check-actualizado`: **384/384 completas (100%)** (`0` parciales, `0` pendientes, `757` cláusulas, `932` tests, `0` completas sin test por cláusula, `0` textos divergentes).
  - `tests/test_costes.py`: 261 aserciones, 0 fallos; `tests/test_filtros.py`: 353 aserciones, 0 fallos.
  - `tests/run_all.py --perfil onyria --jobs 2`: **35/35 suites OK** (15,9 s pared).

### Auditoría F4 integrada, Maratón Onyria 4h (70 922 partidas) y cierre final de motor (2026-12-05)
- **Integración limpia F4 sobre `b46b5b6` + auditoría línea por línea de `test_sublote_onyria_f4a..f4d.py` (123 tests):**
  - Merge 3-way de las 45 fichas F4 manteniendo intactas las correcciones auditadas de F3 (`384/384` completas, `0` pendientes).
  - Correcciones previas a la maratón: `mirar_ambos_castillos` frente a derrota D17 en `efectos.py`, exclusión de Talismanes en `puede_entrar_en_juego` (`game.py`), uso único sin doble consumo en `permiso_activar_fuera` (`game.py`), colisión `tipo=` -> `tipo_carta=` en `EventLog.add` (`efectos.py`), y guarda `n <= 0` en `_toca_cementerio_antes` (`efectos.py`).
- **Maratón de estrés Onyria 384/384 (`tools/simular_onyria.py` / `ejecutar_prueba_onyria_4h.bat`):**
  - Fase 0 (manifiesto + matriz `CP-NNN`): OK.
  - Fase 1 (`--perfil completo --jobs 8`): OK (`exit_code: 0`, `1,679.19s`).
  - Fase 2 (**70 922 partidas completas** en 8 workers durante `14,235.59s`, semillas `400000..470921`): **69 855 OK (98,50 %)**, **0 timeouts**, **0 cuelgues**, **0 bucles**, **384/384 cartas presentes en mazos y 384/384 jugadas en vivo**; **1 067 fallos (1,50 %)** reproducibles al 100 % en **9 causas raíz**.
  - Fase 3 (determinismo SHA-256 en 5 perfiles): **10/10 OK**.
- **9 correcciones data-only en `myl/engine/*` para eliminar las 1 067 fallas:**
  1. `myl/engine/oro_virtual.py` (`planificar_consumo_oro_virtual`): propaga `accion=accion` a `_primeras_asignaciones_oro_virtual` al pagar habilidades (`accion="activar"`), corrigiendo elecciones espurias y sobreestimación de créditos (`E`, 8x; `H3`, 1x).
  2. `myl/engine/costes.py` (`pagar_accion`): corta el bucle compuesto si `game.state.ganador is not None` tras pagar una sub-acción (D17 al `botar`), marcando `pagado_derrota` sin lanzar `RuntimeError` (`B`, 305x).
  3. `myl/engine/game.py` (`aplicar` y `auto_avanzar`): limpia `self.elecciones` y descarta marcos huérfanos cuando `self.state.ganador is not None` (`A`, 683x + 19x).
  4. `myl/engine/game.py` (`_aplicar_pago_coste_disparador` y `_resolver_eleccion_en_contexto`): habilita selección `CARTAS` para `coste.accion == "mostrar"` en disparadas con > `n` candidatas, y añade cierre defensivo de `jugar_talisman_reanudar`/`jugar_carta_reanudar` si una continuación aborta (`C`, 23x).
  5. `myl/engine/game.py` (`limite_jugadas_sin_coste`, `puede_sin_coste_alternativo`, `_acciones_sin_coste_alternativo` y Paso D): incorpora límites declarativos `limite_jugadas_sin_coste` activos en juego y alinea oferta/consulta alternativa con `puede_jugar_carta` más recargos `afectar`/`accion` de Talismanes (`D`, 19x; `H1`/`H2`, 2x).
  6. `myl/engine/game.py` (`_evaluar_activacion` y `_acciones_habilidad_activada`): evalúa condiciones de control, objetivos, veto de Oro y costes/pagabilidad sobre `quien_activa` (en lugar de `titular`) y valida costes compuestos cuando hay `len(candidatas_sub) == sub.n` o `coste.acciones` (`F`, 3x; `I`, 1x).
  7. `myl/engine/game.py` (`puede_entrar_en_juego`): excluye `CardType.ORO` y `CardType.TALISMAN` de `st.limites_entradas_no_oro` (`G`, 3x).
- **Cobertura de regresión añadida:**
  - `tests/test_costes.py`: +2 casos compuestos D17 e insuficiencia (270 aserciones, 0 fallos).
  - `tests/test_regresiones_onyria_4h.py`: 11 tests dirigidos cubriendo las 9 familias de causa raíz (`11/11 OK`), registrado en `tests/run_all.py` como `onyria_regresiones_4h`.
- **Verificación integral de cierre (posterior a todas las correcciones):**
  - **Re-verificación 100 % de la maratón:** **1,067 / 1,067 semillas fallidas OK** (`0` fallos, `216.6s`) + **500 / 500 semillas nuevas** (`500000..500499`, `0` fallos, `88.0s`).
  - **L0/L1:** `py_compile` OK; pureza `git diff b46b5b6 -- myl/engine` = 0 menciones a edición/cartas; `tests/test_costes.py` (270 aserciones OK), `tests/test_regresiones_onyria_4h.py` (11/11 OK), `tests/test_filtros.py` (353 aserciones OK), `tests/test_programas.py` (2,701 aserciones OK), `tests/test_lote_dracula_132.py` (24/24 OK), `tests/test_paso_d.py` (73/73 OK), `manifiesto_cobertura_onyria.py --check-actualizado` (**384/384 completas**, 757 cláusulas, 938 tests, 0 sin test, 0 divergentes), `validar_matriz_integracion_avisos.py` (**157/157** filas, `TR-01..TR-33` OK) y `--perfil onyria --jobs 6` (**36/36 suites OK**, 10,8 s pared).
  - **L3 (`--perfil lote --jobs 6`):** **629/629 suites OK** (`300/300` partidas limpias, 361,1 s pared).
  - **L4 (`--perfil completo --jobs 10`):** **630/630 suites OK** (`2,500/2,500` partidas limpias, `determinismo_hashseed` OK, 1,597.6 s pared).

### Auditoría final carta a carta F4 + diff de motor (2026-12-05, post-`e18cc23`)

- **Fidelidad de catálogo F4 (`datos/programas_onyria/onyria.json`, `3001..3375`):** auditoría completa de las 45 fichas de F4 contra `Edicion Onyria/Onyria.md` y `AMB-453..AMB-461`; `0` cambios en cartas ajenas a F4 y `12/12` pares de variantes funcionales idénticos (se mantiene documentada la nota SQLite previa de `#3003 Padre Dagon` vs `#3163 Padre Dagón` en `EDICION_ONYRIA_TERRENO.md`).
- **Diff de motor (`git diff b46b5b6..e18cc23`) y corrección única:** la revisión de los 10 archivos modificados confirmó cumplimiento 100 % data-only y detectó un único bug real en `myl/engine/game.py`:
  1. **`_coste_para_ofrecer` y `_ofrecer_descarte_para_reducir`:** `_coste_para_ofrecer` omitía `reduccion_por_descarte` y `reduccion_por_desterrar` (impidiendo ofrecer en `acciones_legales()` cartas como `#3001/#3161 El Monstruo` con 1–2 Oros y Bestias en mano), y `_ofrecer_descarte_para_reducir` consultaba `estado_pago_oro` sin `filtro_oro`, `coste_impreso`, `razas_carta`, guarda `_exige_coste_impreso` ni evaluación B1+B2 con `coste_efectivo(..., reduccion_efecto=...)`. Se extrajo la lógica pura compartida `_estado_reduccion_descarte`, se integró `_reduccion_descarte_maxima` en `_coste_para_ofrecer` combinando vías alternativas con `max(desc_destruir, desc_descarte)` y se alineó `_ofrecer_descarte_para_reducir` con `_jugar_carta`.
  2. **Cobertura (`tests/test_sublote_onyria_f4c.py`):** ampliado `_check_monstruo_coste_e_inmunidad` (`3001` y `3161`) verificando oferta en `acciones_legales()` con 1 Oro + 3 Bestias, con 1 Oro virtual restringido a Aliados + 2 Bestias (jugable a `LINEA_DEFENSA`), y rechazo con 1 Oro físico + recargo B2 `+1` (`coste_adicional = 1`).
- **Verificación tras el parche (`myl/engine/game.py`):**
  - **L0/L1:** `py_compile` OK; pureza `git diff e18cc23 -- myl/engine` = `0` menciones (`Pureza_hits=0`); `test_sublote_onyria_f4c.py` (**30/30 OK**), `test_gran_diluvio.py` (**11/11 OK**), `test_stonehenge.py` (**6/6 OK**), `test_baphomet.py` (**7/7 OK**), `test_costes.py` (**270 aserciones OK**), `test_regresiones_onyria_4h.py` (**11/11 OK**), `test_filtros.py` (**353 aserciones OK**), `test_paso_d.py` (**73/73 OK**), `test_programas.py` (**2,701 aserciones OK**), `manifiesto_cobertura_onyria.py --check-actualizado` (**384/384 completas**, 757 cláusulas, 938 tests, 0 sin test, 0 divergentes) y `--perfil onyria --jobs 6` (**36/36 suites OK**, 9.8 s pared).
  - **L3 (`--perfil lote --jobs 6`):** **629/629 suites OK** (`300/300` partidas limpias, 318.7 s pared).
  - **L4 (`--perfil completo --jobs 10`):** **630/630 suites OK** (`2,500/2,500` partidas limpias, `determinismo_hashseed` OK, 1,376.6 s pared).

## Correcciones del sondeo (2026-12-27)

Las cartas que no seguían su texto impreso en el sondeo se corrigieron. Los
criterios están en `jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`, sección «Sondeo de
Drácula, Onyria y Libertadores», y las pruebas en `tests/test_sondeo_onyria.py`.
