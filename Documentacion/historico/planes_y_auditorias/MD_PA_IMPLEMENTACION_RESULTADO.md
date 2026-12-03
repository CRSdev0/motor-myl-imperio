# MD-PA — Resultado de implementación

**Fecha:** 2026-11-14  
**Base:** `HEAD` `d943ada` + cambios de este lote (sin commit todavía).  
**Alcance:** implementar en el motor las respuestas del subagente especialista
para el banco MD-PA, con cartas ficticias de laboratorio y pruebas persistentes.
No se modifica el catálogo real de 302 cartas ni `datos/programas/`.

## A. Resumen ejecutivo

> **Decisión del usuario (2026-11-14):** se cierran los cinco pendientes con
> estos criterios: A05 peso 0 y capacidad por suma de pesos; A06 al perder el
> peso 0 vuelve a contar y se conserva la última portada; E04 sin inventar
> requisitos por controlador, distinguiendo iniciales de permanentes; E08 el
> Arma anexada depende del controlador del portador; G06 la pérdida de una
> continua es recomputación y se respeta la Marca de los Justos. Esta decisión
> prevalece sobre la recomendación anterior del especialista de no implementar
> A05/A06/E04/E08/G06.

- Se recibió el documento del especialista:
  `Resoluciones Interacciones Complicadas/Mezcla Portar armas + Proteccion y
  Perdida de habilidades/Respuesta a Interacciones de Lote_MD_PA_Perdida_
  Proteccion_Habilidades_y_Portar_Armas.md`.
- Respuestas: **66/66**; confianza **22 Seguro, 30 Poco Seguro, 14 Muy
  Inseguro**; naturaleza **11 Oficial, 35 Deducción, 16 Provisional, 4 Vacío**.
- Se cerraron también los cinco pendientes: **A05/A06** con peso de Arma
  (0 = no cuenta), **E08** con la zona correcta del Arma al cambiar de control,
  y **E04/G06** con pruebas y diagnóstico, sin inventar primitivas. A07, A08 y
  A10 se mantienen como comportamiento actual/provisional sin reescribir B2 ni
  los datos de #051.
- Pruebas nuevas: **41** en `tests/test_md_pa_interacciones.py`.
- Suites dirigidas: **473/473 OK**.
- L3: **pendiente de la ejecución final**.
- L4: **pendiente de la ejecución final**.

## B. Reporte del especialista

El documento completo está en la ruta indicada. Su tabla resumen contiene las
66 respuestas, una por caso, con cobertura del motor, respuesta en una línea,
confianza y naturaleza. Los puntos de detención que el especialista marcó son:

1. **A07/A08 frente a B2:** el DAR dice «última Arma portada», no «última
   jugada». No se cambió el criterio B2; se mantiene el orden real de anexión.
2. **A10 y #051 Sariel:** la prohibición de portar desaloja las Armas ya
   anexadas. El motor ya lo hacía; no se tocó #051.
3. **C03/C07 y atomicidad:** se implementó `simultaneo` opt-in; lo secuencial
   sigue siendo el comportamiento por defecto.
4. **E03:** premisa incompatible con DAR 3.2; no se creó un estado de Arma
   controlada por un tercero mientras está anexada.
5. **F01/F04:** la anexión debe romperse al dejar de ser Arma; se corrigió el
   motor (ver D).
6. **F06/G08 y #170:** se añadió el flag opt-in
   `requisitos_portador_silenciables`; no se reclasificaron cartas reales.
7. **G02/G03 y requisitos continuos:** no se cambiaron los datos; el umbral de
   Fuerza sigue siendo inicial por defecto.
8. **H07 y pasada única:** se implementó el punto fijo acotado.

## C. Matriz de implementación

| Caso | Decisión | Mecanismo / prueba |
|---|---|---|
| A01 | Implementado / cubierto | Última Arma portada; `test_a01...` |
| A02 | Implementado / cubierto | Punto fijo; `test_a02...` |
| A03 | Implementado / cubierto | Capacidad del Arma y orden; `test_a03...` |
| A04 | Sin cambio (el rechazo es correcto) | `test_a04...` documenta el rechazo |
| A05 | **Implementado** | Peso de Arma 0; capacidad por suma de pesos; `test_a05...` |
| A06 | **Implementado** | Peso 0 silenciado vuelve a contar; sin reanexión; `test_a06...` |
| A07 | Provisional, sin cambio de B2 | El cupo actual decide el controlador; documentado |
| A08 | Sin cambio de B2 | Orden de anexión; `test_a08...` |
| A09 | Implementado | `capacidad_armas_ilimitada`; `test_a09...` |
| A10 | Sin cambio (ya expulsaba) | `test_a10...` |
| B01–B06 | Sin cambio (ya cubierto) | `test_armas_silencio_p1`, `test_silenciar` |
| B07 | Implementado | «Entra sin habilidad» permite concesiones externas; `test_b07...` |
| B08 | Implementado (opt-in) | `simultaneo=True`; `test_b08...` |
| C01–C03 | Implementado | Protección `portador`; `test_c01...`, `c02`, `c03` |
| C04 | Sin cambio (ya cubierto) | `test_fb_pa_complementaria_v` V6 |
| C05 | Implementado | Protección impresa vs externa; `test_c05...` |
| C06 | Implementado/cubierto | `no ganar` + `no perder` + Fuerza; `test_c06...` |
| C07 | Implementado | `fuentes_bloqueadas="oponente"` + `portador`; `test_c07...` |
| C08 | Sin cambio (ya cubierto) | `test_portar_armas_b5` |
| D01 | Implementado equivalente | Observador `entrada` con `cuando.portador`; `test_d01...` |
| D02 | Sin cambio (ya cubierto) | `test_portar_armas_ab` |
| D03 | Sin cambio (la activada declarada resuelve) | Comportamiento actual; documentado |
| D04 | Sin cambio (recálculo en vivo) | `test_cartas_oleada3_dano` |
| D05 | Sin cambio (lotes atómicos/ secuenciales) | `test_c_bloque_aceptados` |
| D06 | Sin cambio | `test_keywords` / combate |
| D07 | Implementado | Revalidación al vencer; `test_d07...` |
| D08 | Implementado | Punto fijo, sin reversión; `test_h07...` |
| E01 | Implementado/cubierto | Destino por dueño; `test_e01...` |
| E02 | Implementado/cubierto | Control + silencio; `test_e02...` |
| E03 | **No implementado** (premisa inválida) | Documentado; no se crea el estado |
| E04 | **Sin primitiva nueva / cubierto** | Inicial vs continua y controlador falla cerrado; `test_e04...` |
| E05 | Provisional, sin cambio | Unidad de resolución; documentado |
| E06 | Implementado/cubierto | Prohibición de control y silencio; `test_e06...` |
| E07 | Implementado/cubierto | No reanexión; `test_e07...` |
| E08 | **Corregido** | Arma anexada sigue al portador y queda en Apoyo; `test_e08...` |
| F01 | Implementado | Desanexión al convertir Arma→Aliado; `test_f01...` |
| F02 | Sin cambio (ya cubierto) | `test_convertir` |
| F03 | Sin cambio (ya cubierto) | `test_convertir` / `test_fb_pa...` |
| F04 | Implementado | Desanexión Arma→Tótem; `test_f04...` |
| F05 | Sin cambio (ya cubierto) | `test_arrastre_armas` |
| F06 | Implementado opt-in | Requisito categórico silenciable; `test_f06...` |
| F07 | Implementado | Conversión sin habilidad y `C.silenciada`; `test_f07...` |
| F08 | Implementado | Vencimientos y una revisión; `test_d07...` |
| G01 | Sin cambio (correcto) | `test_g01...` |
| G02 | Sin cambio (Fuerza inicial) | `test_portar_armas_ab` |
| G03 | Sin cambio (Fuerza inicial) | `test_portar_armas_ab` |
| G04 | Implementado provisional | `Aura.raza` + `raza_efectiva`; `test_g04...` |
| G05 | Implementado provisional | Punto fijo de requisitos mutuos; `test_g05...` |
| G06 | **Sin primitiva nueva / diagnosticado** | Marca de los Justos y continuas; `test_g06...` |
| G07 | Sin cambio (correcto) | Destrucción real respeta Indestructible |
| G08 | Implementado opt-in | Igual que F06; cubierto por `test_f06...` |
| H01 | Implementado/cubierto | Punto fijo, sin reanexión; `test_a02...` |
| H02 | Sin cambio (ya cubierto) | `test_portar_armas_b5` |
| H03 | Implementado/cubierto | Salidas antes de disparadas; `test_h03...` |
| H04 | Sin cambio (el verbo ya resuelve `ref=portador`) | `test_h04...` |
| H05 | Provisional, sin cambio | Circuito capacidad/protección; documentado |
| H06 | Sin cambio (C3-50/54) | `test_c_bloque_aceptados` |
| H07 | Implementado | Punto fijo con cascada; `test_h07...` |
| H08 | Provisional/cubierto | Protección, capacidad y silencio; `test_h08...` |

## D. Cambios de motor

### D.1 Protección y objetivo `portador`

- `continuas.restriccion_alcanza_carta`: nuevo caso `objetivo="portador"`:
  el Aliado que porta la fuente (Arma) es el alcanzado.
- `continuas._protegidas`: precalcula las continuas
  `no_pierde_habilidad` con `ambito="portador"` y protege solo al portador.
  Se cachea por versión para no degradar el cálculo de silencio.
- `game._prohibicion_portar_arma`: admite `objetivo="portador"`.
- Archivos: `myl/engine/continuas.py`, `myl/engine/game.py`.

### D.2 Revalidación hasta punto fijo y vencimientos

- `game._revalidar_armas` devuelve cuántas Armas salieron y admite
  `despachar=False`.
- Nuevo `game._revalidar_armas_estable`: repite
  `estado → salidas → disparadas` hasta punto fijo, con tope de 16 pasadas y
  registro `revalidacion_armas_inestable` si no converge.
- `Game.aplicar` usa la versión estable.
- `_concluir_efectos_de_turno` revalida después de vencer efectos.
- `state._expirar_efectos` incrementa `_armas_version` cuando vence algo.
- Archivos: `myl/engine/game.py`, `myl/engine/state.py`.

### D.3 «Entra sin habilidad» y conversión

- `continuas.keywords_con_auras`: solo la conversión «sin habilidad» bloquea
  las keywords externas de Armas; `entrada_sin_habilidad` ya no las bloquea.
- `continuas.silenciada`: una conversión con `habilidad="sin_habilidad"` cuenta
  como carta sin caja propia, aunque la protección haya omitido el
  `EFECTO_SILENCIO`.
- `state.convertir`: si una carta anexada deja de ser Arma, se rompe la
  relación sin enviarla al Cementerio.
- `game._revalidar_armas`: elimina anexos que ya no son Arma.
- Archivos: `myl/engine/continuas.py`, `myl/engine/state.py`,
  `myl/engine/game.py`.

### D.4 Requisitos categóricos, raza y capacidad

- `game._cumple_requisitos_portador`: si la entrada declara
  `requisitos_portador_silenciables` y el Arma está silenciada, no exige el
  requisito categórico.
- `game._requisitos_portador_silenciables`: flag opt-in por entrada.
- `continuas.Aura.raza`/`raza_slug` y `game.raza_efectiva`: raza concedida por
  aura; se usa en los requisitos.
- `continuas.Aura.capacidad_armas_ilimitada` y
  `game.capacidad_armas`: capacidad «cualquier número» con centinela.
- `game._hay_capacidad_armas`: detecta capacidad concedida por conversión.
- Archivos: `myl/engine/continuas.py`, `myl/engine/game.py`.

### D.5 Silencio simultáneo y observador de portación

- `efectos._silenciar_cartas(..., simultaneo=True)`: evalúa protección e
  inmunidad de todos los objetivos con el estado previo.
- `efectos.perder_habilidad(..., simultaneo=True)` y el verbo
  `perder_habilidad` admiten `simultaneo`.
- `movimientos`: `cuando.portador` en observadores de `entrada`; el `hecho`
  incluye `es_portador` y solo coincide con el Aliado que porta la carta.
- Archivos: `myl/engine/efectos.py`, `myl/engine/movimientos.py`,
  `myl/engine/game.py`.

## E. Cartas ficticias de laboratorio

Se crearon en `tests/ficticias_md_pa.py`, con `CardDb` copiado por partida y
prefijo visible `FIC-MDPA-`. **No** están en `datos/programas/` ni en el
catálogo real. Se usan para:

- `_portador_cap_dos`: Aliado con capacidad propia 2.
- `_totem_cap_dos`: Tótem externo que concede capacidad 2.
- `_arma_silencia`: Arma que silencia a su portador.
- Armas con `ambito="portador"`: protección, capacidad, raza, fuerza,
  silencio, restricción de control, requisitos.
- Aliados con observador `entrada` + `cuando.portador`: el «cuando portes» de
  D01.
- Armas con `requisitos_portador_continuos` y
  `requisitos_portador_silenciables`: F06/G08.
- Armamentos con `capacidad_armas: "ilimitada"`: A09.

Cada ficha se crea con un `id` ≥ 900000 y se inyecta solo en la partida de la
prueba. El nombre `FIC-MDPA-...` y el campo `sabores` advierten de que no es una
carta real.

| Familia ficticia | Texto declarativo | Casos | Pruebas |
|---|---|---|---|
| Portador con capacidad doble | «Puede portar dos Armas» (`ambito="solo_fuente"`, `capacidad_armas:2`) | A01, A02, A03, A08, D07, E02, E07, H08 | `test_a01`, `test_a02`, `test_a03`, `test_a08`, `test_d07`, `test_e02`, `test_e07`, `test_h08` |
| Tótem de capacidad doble | «Tus Aliados pueden portar dos Armas» | C02, C03, E01 | `test_c02`, `test_c03`, `test_e01` |
| Arma que silencia al portador | «El portador pierde su habilidad» (`ambito="portador"`, `silencia`) | A01, A02, A10, C02, C03, D01 | `test_a01`, `test_a02`, `test_a10`, `test_c02`, `test_c03`, `test_d01` |
| Arma protectora | «El portador no puede perder su habilidad» (`objetivo="portador"`, `prohibe="perder_habilidad"`) | C01, C02, C03, C05, C06, C07, F07, H08 | `test_c01`–`test_c07`, `test_f07`, `test_h08` |
| Arma que concede capacidad | «El portador puede portar dos Armas» (`ambito="portador"`, `capacidad_armas:2`) | A03, F01, G04, H07 | `test_a03`, `test_f01`, `test_g04`, `test_h07` |
| Arma que concede raza | «El portador es de raza Bestia» + capacidad 2 | G04 | `test_g04` |
| Arma con requisito racial | `requisitos_portador_continuos={"raza":"Bestia"}` y `requisitos_portador_silenciables` | F06, G08 | `test_f06` |
| Arma de Fuerza +2 | «El portador gana 2 de Fuerza» (`ambito="portador"`) | B07, G01 | `test_b07`, `test_g01` |
| Arma de capacidad ilimitada | `capacidad_armas: "ilimitada"` | A09 | `test_a09` |
| Arma que fija el control | «El portador no puede cambiar de controlador» (`objetivo="portador"`, `prohibe="cambiar_control"`) | E06 | `test_e06` |
| Aliado observador de portación | Programa `entrada` + `cuando={"portador": True}`, `tipos_entrada=["Arma"]` | D01 | `test_d01` |
| Arma de requisito de Fuerza 5 | `requisitos_portador_continuos={"fuerza_min":5}` + +1 de Fuerza | G05 | `test_g05` |
| Arma de requisito de Fuerza 99 | `requisitos_portador_continuos={"fuerza_min":99}` | H03 | `test_h03` |
| Fuente de silencio/control | Aliados ficticios usados como fuente de `perder_habilidad`/`ganar_control` | C07, E01, E06 | `test_c07`, `test_e01`, `test_e06` |

### D.6 Cierre de los cinco pendientes

- **A05/A06:** `Aura.peso_armas` y `Game.peso_arma`. La capacidad se compara
  con la **suma de pesos**, no con el n?mero de Armas. Un Arma con peso 0 no
  consume capacidad; al silenciarla vuelve a pesar 1 y la revalidaci?n conserva
  la ?ltima Arma portada. No hay reanexi?n autom?tica. Se toc? tambi?n la
  prevalidaci?n del lote de `poner_en_juego`.
- **E04:** no se invent? ning?n requisito por controlador. Se a?adieron pruebas
  que distinguen requisitos iniciales de continuos y que verifican que una
  clave de controlador desconocida falla cerrada.
- **E08:** `_ganar_control` de un Arma sola la deja en **L?nea de Apoyo**, no en
  la zona del portador. Un Arma anexada sigue al portador cuando cambia el
  control de este. Se actualiz? la prueba antigua que esperaba la zona
  incorrecta.
- **G06:** no se cre? la primitiva ?la Fuerza no puede modificarse?. Se prob?
  que la Marca de los Justos duplica la ganancia por efecto de Gog
  (`min(2X,4)`) y que la desaparici?n de una continua es recomputaci?n, no una
  reducci?n bloqueada. Las combinaciones no resueltas quedan como diagn?stico.

## F. Pruebas y resultados

```text
python -B -m unittest tests.test_md_pa_interacciones
→ 41/41 OK

python -B -m unittest tests.test_md_pa_interacciones tests.test_fb_pa_complementaria_v
  tests.test_armas_silencio_p1 tests.test_c_bloque_aceptados tests.test_portar_armas_ab
  tests.test_portar_armas_b5 tests.test_arrastre_armas tests.test_control_ganar
  tests.test_silenciar tests.test_cartas_F3_silenciar tests.test_convertir
  tests.test_ecl026 tests.test_programas tests.test_catalogo_fragmentos
  tests.test_cartas_A1 tests.test_auditoria_habilidades tests.test_gog
  tests.test_modificar_fuerza
→ 473/473 OK

python tests/run_all.py --perfil lote --jobs 6
→ pendiente de la ejecución final

python tests/run_all.py --perfil completo --jobs 10
→ pendiente de la ejecución final
```

Se actualizaron tres expectativas antiguas de `C.silenciada` tras una conversión
«sin habilidad» (`test_convertir`, `test_cartas_A1`,
`test_auditoria_habilidades`): ahora la carta convertida se considera sin caja
propia, coherente con `definicion_efectiva` y con la respuesta F07 del
especialista. No se eliminó ningún test ni semilla.

## G. Límites y pendientes

- **A05/A06:** implementados como peso declarativo y probados solo con cartas
  ficticias; no hay carta real en el catálogo.
- **E04:** sin primitiva nueva; se documenta que no existe requisito por
  controlador y que una clave de controlador falla cerrada.
- **E08:** corregida la zona del Arma sola; no se permite un estado de Arma
  anexada con controlador independiente del portador.
- **G06:** sin primitiva nueva; se documenta la precedencia de la Marca de los
  Justos y la recomputación de continuas.
- **A07:** el cupo simultáneo sigue siendo una elección del controlador; la
  propuesta de orden por controlador del efecto queda provisional.
- **A08/A10:** no se cambió B2 ni #051; el motor ya usa orden de anexión y ya
  desaloja Armas al aplicarse una prohibición.
- **F06/G08:** el flag es opt-in; las cartas reales (p. ej. #170) no se
  reclasificaron hasta una decisión explícita.
- **L4 final:** se actualiza con el resultado de la ejecución en curso.

## H. Archivos modificados

- `myl/engine/continuas.py`
- `myl/engine/efectos.py`
- `myl/engine/game.py`
- `myl/engine/movimientos.py`
- `myl/engine/state.py`
- `tests/ficticias_md_pa.py` (nuevo)
- `tests/test_md_pa_interacciones.py` (nuevo)
- `tests/run_all.py`
- `tests/test_auditoria_habilidades.py` (expectativa F07)
- `tests/test_cartas_A1.py` (expectativa F07)
- `tests/test_convertir.py` (expectativa F07)
- `Documentacion/jugabilidad/MD_PA_AUDITORIA_COBERTURA_MOTOR.md` (nuevo)
- `Documentacion/jugabilidad/MD_PA_PLAN_IMPLEMENTACION.md` (nuevo)
