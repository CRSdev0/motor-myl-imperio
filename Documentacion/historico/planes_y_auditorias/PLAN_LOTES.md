# Plan de lotes para completar el catálogo (F4)

> **Qué es.** Plan de trabajo por **capacidad** (no por carta) para terminar los diseños que
> faltan. Lo produce el subagente de inventario (2026-11-03) a partir del catálogo real
> (`catalogo.cargar_catalogo()`, no de contar JSON) y lo adopta el arquitecto.
>
> **Regla de uso.** Cada lote se cierra con las suites de las cartas + `test_programas` +
> `test_catalogo_fragmentos` + `test_paso_d` + `test_costes` + `test_auditor`, **un L3**
> (`--perfil lote --jobs 6`) y **un L4 al cierre del lote** si tocó el núcleo.
> La política completa (verificación agrupada y subagentes) está en
> `ESTRATEGIA_PRUEBAS.md` §12 y en `AGENTS.md` §3.4; autorizada por el usuario el
> 2026-11-03. Las cartas que no tocan el motor solo exigen su suite + impacto por
> carta, y la L3/L4 al cerrar el lote.

## Estado tras el lote 1 (2026-11-03)

- **263 entradas / 173 completas** antes de #003/#272/#288; con las tres nuevas y sus
  reimpresiones (#034, #290) y despues #106/#199, el catalogo queda en **274 entradas /
  193 completas** (`tools/metricas_catalogo.py`, medido el 2026-11-03).
- El lote 1 queda **cerrado salvo #106 Cuarto Sello y #199 Voces de Hielo**, que siguen
  bloqueadas por cl?usulas ambiguas (coste opcional de descarte propio; ?Anula un T?tem?
  fuera de respuesta). #085 Cam sigue bloqueada por AMB-090.
- Motor nuevo del lote: `fuente_en_zona` en `CONDICIONES_COSTE` y `jugable_desde`
  condicional (#003), `filtros.coste_0`/`coste_0_o_sin_pagar` (#272) y la habilidad
  concedida completa de #288 (sin motor nuevo: el contrato ya existia).

## Estado al cerrar los lotes 1-3e (2026-11-03)

- **284 entradas / 209 completas** de 302 (`tools/metricas_catalogo.py`).
- Quedan **18 disenos sin entrada** (incluidas 3 reimpresiones):
  #018/#036 Guerra Celestial, #021/#040 Gran Diluvio, #074 Caos, #083 Canaan,
  #086 Elias, #088 Matusalen, #105 Conocimiento Prohibido, #107 Tercer Sello,
  #141 Armadura Celestial, #152 Azi del Abismo, #165 Falso Profeta,
  #167 Rugido de Titan, #183 Heracles, #198 Ragnarok, #251 La Ira de Dios,
  #277/#293 Acabar la esperanza, #286 Angelus y #301 Escritura Sagrada.
- Cerradas desde el plan inicial: #085 (AMB-090), #166, #067, #203, #172, #022,
  #064, #248, #157, #238, #207, #195, #062, #255, #075, #178 y #070.
- **Capacidades que cada bloqueo necesita** (ninguna es ?conectar datos?):
  1. Regla temporal ?las cartas puestas en el Cementerio este turno no tienen
     habilidad? (#070).
  2. Disparador del evento ?pago? de un Oro (para copiar la habilidad de #074).
  3. Copiar la caja de texto de otra carta (#083) y ?cuesta un Oro adicional
     Anular/Desterrar? (#286).
  4. ?No recibe dano de los Aliados que bloquea? / bloquear a dos (#086).
  5. Coste compuesto ?esta carta + otra de la Mano? (#088) y redireccion de
     efectos (#251).
  6. Aura temporal que alcanza a las cartas que ENTRAN despues (#107) y
     ?reduce el dano recibido por tu Castillo? (#152).
  7. Bucle ?repite hasta que?? (#165) y eleccion por carta dentro de una
     busqueda (#105).
  8. Permiso temporal de jugar desde el tope del Castillo (#301) y renombre
     con habilidad de disparo de pago (#074).
  9. ?Mostrar de tu Mano? como parte de una reduccion de coste (#167) y
     coste adicional por verbo (#286).
- `#085` (AMB-090) y `#166` quedaron resueltas; la L3/L4 por lote sigue siendo
  el criterio de cierre (`ESTRATEGIA_PRUEBAS.md` ?12).

## Cifras de partida (2026-11-03, tras #092)

- 302 cartas, 273 diseños, 29 reimpresiones.
- **261 entradas / 171 completas**; **232 diseños con entrada, 41 sin entrada**.
- 75 diseños con entrada pero `completo_carta` distinto de `true`.

## Clústeres de los diseños ya conectados (75)

| Capacidad | Diseños | Cartas |
|---|---:|---|
| Conexión pura (todo el contrato existe) | 24 | 022, 029, 064, 096, 101, 123, 148, 158, 162, 170, 172, 203, 204, 205, 216, 221, 229, 248, 252, 264, 267, 274, 279, 297 |
| Restricciones nuevas/temporales | 10 | 046, 108, 127, 135, 160, 174, 247, 262, 268, 282 |
| Buscar y jugar (gratis/descuento) | 7 | 019, 053, 081, 111, 182, 246, 271 |
| Conversión de cartas | 7 | 042, 097, 115, 239, 260, 275, 284 |
| Coste con la propia fuente | 5 | 191, 210, 223, 237, 256 |
| Reducción/recargo al jugar OTRA carta | 5 | 007, 012, 087, 109, 121 |
| Permisos de origen | 4 | 177, 219, 244, 253 |
| Poner en juego convirtiendo | 2 | 024, 063 |
| Protección fuera del juego / recargo evitable | 2 | 026, 045 |
| Ventana «cualquier Fase» + 2 modos | 2 | 254, 302 |
| Mover entre líneas / al fondo | 2 | 013, 138 |
| Zonas elegidas | 2 | 118, 188 |
| Otras (1 cada una) | 5 | 025, 091, 206, 152, 070 |

**51 de 75 (68 %) no necesitan capacidad nueva.**

## Orden de lotes propuesto

| Lote | Tema | Cartas |
|---|---|---|
| 1 | **Sin motor nuevo** | 003, 106, 196, 199, 250, 288, 272 (**085 bloqueada**: ver AMB-090). **Hechas**: 196, 250, 003, 272, 288. **Pendientes**: 106 y 199 (AMB de cl?usulas ambiguas). |
| 2 | Poner en juego con overrides + conceder a otra carta | 067, 084, 147, 166, 074, 238 |
| 3 | Recargos, límites y efectos globales | 183, 255, 286, 107, 157, 062, 021 |
| 4 | Búsqueda/revelado avanzados | 105, 178, 198, 165, 220, 277, 301 |
| 5 | Respuestas y caja de texto | 018, 251, 195, 088, 075, 083, 056 |
| 6 | Combate, Armas y daño | 086, 141, 152, 167, 207, 070 |

## Capacidades nuevas más rentables (diseños sin entrada)

| Capacidad | Cartas | Nº |
|---|---|---:|
| `poner_en_juego` con conversión al entrar | 067, 084, 147, 166 | 4 |
| Conceder/copiar habilidad a otra carta | 074, 083, 238 | 3 |
| `recargo_afectar` configurable (tipos/acciones/fuente) | 183, 255, 286 | 3 |
| Búsqueda/revelado con reparto por carta | 105, 178, 198 | 3 |
| Restricciones/límites temporales | 157, 062, 207 | 3 |
| Respuestas nuevas (`en_respuesta`, `redirigir`) | 018, 251 | 2 |
| Jugar desde el tope del Castillo | 301, 198 | 2 |
| Filtros nuevos (`coste_0`, «aliado con Arma») | 272, 070 | 2 |

## Avisos de coherencia detectados

1. `pendiente` **no** significa «incompleta»: las 171 completas conservan texto ahí. El único
   filtro válido es `completo_carta`.
2. 3 cartas con `completo_carta: true` y `completo: false` (#016/#031, #051).
3. Varios `pendiente` están **obsoletos** (afirman que falta algo que el motor ya tiene:
   #279, #223, #237, #256). Revisar antes de etiquetarlas como «motor nuevo».
4. Contar por `catalogo.cargar_catalogo()`, no por ficheros JSON (`reemplaza`/`extensiones`
   sustituyen entradas antiguas).
