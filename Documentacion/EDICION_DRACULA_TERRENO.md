# Edición Drácula — análisis y terreno preparado

**Fecha:** 2026-11-20  
**Fuente:** `Edicion Dracula/dracula_maestro.json`  
**Estado:** datos y esqueleto listos; cartas **sin implementar**.

## 1. Qué contiene el JSON

El archivo es una **lista de 240 cartas**, no 300.

| Dato | Valor |
|---|---:|
| Total | 240 |
| Aliados | 102 |
| Talismanes | 53 |
| Oros | 45 |
| Armas | 20 |
| Tótems | 20 |
| Códigos `DRAC` | 190 |
| Códigos `INMDRAC` (otra procedencia/Inmortal) | 50 |
| Nombres repetidos | 9 |
| Cartas con `texto_lore` | 163 |

### Distribución de rarezas

| Rareza | Cartas |
|---|---:|
| Promo | 62 |
| Real | 39 |
| Inmortal | 30 |
| Cortesano | 20 |
| Vasallo | 20 |
| Oro | 20 |
| Ultrareal | 15 |
| Megareal | 15 |
| Extra | 10 |
| Legendaria | 9 |

### Nombres repetidos

Hay 9 nombres con dos impresiones (Legendaria + Ultrareal), por ejemplo
`EL LOBO`, `BALAUR` y `EL CONDE DRÁCULA`. Son copias del mismo nombre a efectos
de construcción de mazo; sus códigos de colección son distintos.

### Razas

Hay 18 valores de raza, incluidos `None` y multiraza con el formato
`"Caballero / Héroe"`. Se normalizaron a `"Caballero/Héroe"` y
`"caballero/heroe"` para que `filtros.razas_de` las separe correctamente.

## 2. Campos del JSON y mapeo a la base

| JSON | DB `cartas` | Decisión |
|---|---|---|
| `numero_archivo` | `numero` | Número global `1000 + numero_archivo` → 1001..1240 |
| `nombre` | `nombre` | Directo |
| `tipo` | `tipo` | Directo (`Aliado`, `Talismán`, `Oro`, `Arma`, `Tótem`) |
| `raza` | `raza`, `raza_slug` | Normalizada; `None` → `Sin Raza` / `noraza` |
| `fuerza` | `fuerza` | Entero o `NULL` |
| `coste` | `coste_oro` | Entero o `NULL` |
| `rareza` | `rareza` | `Ultrareal` → `Ultra Real`; `Megareal` → `Mega Real` |
| `codigo_coleccion` | `codigo_coleccion` | Columna nueva en la DB Dracula |
| `ilustrador` | `ilustrador` | Directo |
| `habilidades_clave` | `palabras_clave` | Unidas con `; ` |
| `texto_lore` | `sabores` | Directo o vacío |
| `texto_habilidad` | `habilidad` | Directo |
| `archivo` | `imagen_local` | Referencia `Edicion Dracula/<archivo>`; las imágenes no están en el repo |

## 3. Decisiones de datos

### Base separada

Se creó **`myl_dracula.sqlite`**, separada de `myl_vigilantes.sqlite`:

- evita colisiones de `numero` entre ediciones;
- evita que las 240 cartas diluyan las partidas aleatorias de AyD;
- permite cargar la edición con `CardDb.load("myl_dracula.sqlite")`;
- no modifica la base de Ángeles y Demonios.

La edición es:

```text
id: 167
slug: dracula
titulo: DRAC - Dracula
orden: 77
es_imperio: 1
fecha_lanzamiento: NULL
valida_imperio_hasta: NULL
```

`es_imperio` queda como metadato provisional; no se usa aún para validar mazos.

### Numeración global

Los números de carta son **1001..1240**. Así no colisionan con AyD (001..302)
y el cargador existente puede mapear catálogo y DB por número sin cambios.
El código impreso se conserva en `codigo_coleccion`.

### Catálogo separado

Se creó `datos/programas_dracula/`:

- `_comun.json`: copia del catálogo común de verbos/constructores;
- `dracula.json`: **240 entradas esqueleto**, todas con
  `completo: false`, `completo_carta: false` y un `pendiente` genérico.

No se tocó `datos/programas/`.

## 4. Cambios de motor preparatorios

- `CardDef` ahora tiene `edicion_id`.
- `CardDb` conserva `ediciones` y expone `by_edition()`.
- `CardDb.load()` acepta `edicion_id=` para filtrar una edición de una base
  compartida.
- `Game(..., programas_dir=...)` permite cargar un catálogo de otra edición.
- No se cambiaron reglas, cartas ni pruebas existentes.

## 5. Utilidades de prueba

`tests/plantilla_dracula.py`:

- `DB_DRACULA`;
- `CATALOGO_DRACULA`;
- `partida_dracula(seed)`;
- `def_de_dracula(numero)`;
- `entrada_de_dracula(numero)`;
- `colocar_dracula(...)`.

`tests/test_dracula_terreno.py` verifica:

- 240 cartas y edición 167;
- números 1001..1240 únicos;
- tipos y rarezas normalizadas;
- multiraza;
- catálogo de 240 entradas;
- arranque de `partida_dracula`.

## 6. Ambigüedades y pendientes de datos

1. **240 vs 300:** el archivo entregado tiene 240 cartas. Faltan 60 si el
   objetivo real es 300. No se inventaron.
2. **50 cartas INMDRAC:** no coinciden por nombre con ninguna carta de AyD;
   probablemente vienen de otra edición/Inmortal. Se incluyen como cartas de la
   edición Dracula. Confirmar su procedencia y si deben jugar como edición
   propia.
3. **`codigo_coleccion` irregular:** hay códigos como `DRAC 001-109 U`, que no
   son un número de carta limpio. Se conserva el código tal cual y se usa
   `numero_archivo` para la numeración global.
4. **Nombres repetidos:** 9 pares Legendaria/Ultrareal. Se conservan ambos; el
   motor los trata como copias del mismo nombre.
5. **Rarezas normalizadas:** `Ultrareal`/`Megareal` se convierten a
   `Ultra Real`/`Mega Real` para que la regla de Única funcione.
6. **Imágenes:** el JSON referencia archivos `.png`, pero no están en el
   repositorio. `imagen_local` solo guarda la ruta esperada.
7. **Vigencia Imperio:** `es_imperio=1` es provisional; no hay fecha de
   vigencia en el JSON.
8. **Programas:** todas las cartas están sin implementar. El esqueleto no
   declara `programa`, `continuas`, `restricciones` ni `completo_carta: true`.

## 7. Comandos de regeneración

```text
python tools/importar_dracula.py
```

El script regenera la DB y el esqueleto del catálogo. **No volver a ejecutarlo
después de implementar programas**, o se sobrescribirá `dracula.json`.

## 8. Verificación

- `tests/test_dracula_terreno.py`: 8/8.
- `tests/test_dracula_cobertura.py`: 6/6 (manifiesto de las 240 cartas).
- L3 (`--perfil lote --jobs 6`): **317/317 suites** (317,1 s de pared).
- L4 (`--perfil completo --jobs 10`): **318/318 suites** (1 352,3 s de pared).
- Perfil rápido de la edición: `python tests/run_all.py --perfil nuevo --jobs 6`.
- Manifiesto: `Documentacion/jugabilidad/DRACULA_COBERTURA.md`.

## 9. Próximo paso

Implementar las cartas por lotes de 8–10, con una prueba por cláusula, en
`datos/programas_dracula/dracula.json` y `tests/test_lote_dracula_XX.py`.
El goal operativo está en `Documentacion/goals/GOAL_EDICION_DRACULA.md`.

## Correcciones del sondeo (2026-12-27)

Las cartas que no seguían su texto impreso en el sondeo se corrigieron. Los
criterios están en `jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`, sección «Sondeo de
Drácula, Onyria y Libertadores», y las pruebas en `tests/test_sondeo_dracula.py`.
