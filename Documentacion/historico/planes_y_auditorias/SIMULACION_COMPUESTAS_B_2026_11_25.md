# Simulacion de 800 partidas - perfil B (cartas compuestas distintas)

**Fecha:** 2026-11-25
**Herramienta:** `tools/simular_compuestas.py --perfil b --workers 8`
**Semillas:** 200000-200799 (800 partidas)
**Resultado final:** **798/800 OK**, 721,67 s; turno medio 16,6; maximo 196;
152 acciones medias. Quedan **2 huecos** localizados. Verificacion: L3 466/466 (370,7 s); L4 467/467 (1796,5 s), `regresion` 1444,5 s.

## Metodo

- Cada partida elige **40 cartas compuestas distintas** de un pool de 191
  (todas las cartas Dracula con `programa`, `activadas`, `continuas`,
  `restricciones` o `resolucion_talisman`, salvo las 48 del perfil A), mas 10
  cartas de relleno.
- Bot de acciones legales con RNG local por semilla.
- Invariantes tras cada accion: UID en una sola zona, sin `jugandose` (salvo
  partida terminada), sin marcos/elecciones abiertos, Oro no negativo.
- Se registran excepciones, acciones ofrecidas/rechazadas, bloqueos y trazas.

## Hallazgos corregidos

### 1. `KeyError: 'ataque_declarado'` (9 partidas)

Dos observadores de la declaracion de ataque abrian la eleccion de orden APNAP
sin clave (Lady Mina y otras). **Corregido** con
`orden_disparadores_ataque_declarado`. Regresion: dos copias de Lady Mina.

### 2. Varios `debe_bloquear` frente a varios atacantes (5 partidas)

Solo se ofrecia `declarar_bloqueo([])`, pero habia Aliados obligados y
atacantes libres; al aplicar, `_declarar_bloqueo` rechazaba. **Corregido**
ofreciendo una cobertura completa con bloqueadores distintos (un atacante por
bloqueador). Regresion: dos obligados y dos atacantes.

### 3. `debe_bloquear` sobre un Aliado que no puede bloquear (Renfield)

El Aliado con `no_bloquea` seguia contando como obligado. **Corregido**
excluyendo `es_no_bloqueable` del calculo de obligados en la oferta y en el
cobro. Regresion en `test_regresiones_simulacion_compuestas.py`.

## Huecos pendientes (localizados)

### A. Objetivos obligatorios dependientes (seed 200635)

**Carta:** Angel Jeremiel, activada «Destruye un Totem que controles para
ganar el control de una carta oponente del mismo o menor coste».

El primer objetivo (Totem propio) puede elegirse con una copia cuyo coste no
tiene ninguna carta rival elegible; al abrir el segundo objetivo no hay
candidatas y el motor lanza `GameError`. La accion es legal para **algunos**
Totems, pero no para todos: falta filtrar el primer objetivo por la existencia
de un segundo objetivo legal (o reabrir la eleccion).

### B. Oro virtual en activadas (seed 200704)

**Carta:** Sacrificio Solar (en Mano), coste `barajar la fuente + 1 Oro`.
La accion se ofrece con `seleccion_oro_virtual=None` y al aplicarla exige
exactamente 1 credito virtual. Falta enumerar en `acciones_legales` las
selecciones de Oro virtual pagables o abrir la eleccion correspondiente.

## Resultado

| Estado | Partidas |
|---|---:|
| OK | 798 |
| Excepcion (gap A) | 1 |
| Rechazo (gap B) | 1 |
| **Total** | **800** |

No aparecio una ambiguedad de reglas nueva: los casos son huecos de
implementacion frente a textos claros. El resto de los 798 juegos termino con
las invariantes intactas.

## Reproduccion

```powershell
python tools/simular_compuestas.py --partidas 800 --desde 200000 --perfil b --workers 8
```

JSON: `Documentacion/jugabilidad/SIMULACION_COMPUESTAS_B_2026_11_25.json`.
