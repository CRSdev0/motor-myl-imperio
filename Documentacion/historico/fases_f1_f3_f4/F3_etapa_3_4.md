# F3 etapas 3 y 4: Agrupar por efecto y Exhumar

Sin commits. Rama `jugabilidad-y-especialista-claude` (worktree aislado, base `f1bf9b4`). Criterios canonizados: **CP-051, CP-052, CP-053 y CP-054** (CP-047–CP-050 son de silenciar; CP-055–CP-061 siguen libres). Otros agentes trabajan en paralelo en F3 etapas 1-2 (silenciar) y en lotes de F4; esta etapa solo toca lo necesario fuera de su área (ver «Posibles conflictos de fusión»).

## Alcance

- Etapa 3: `agrupar_carta`, el bucle de la Agrupación natural respeta «no puede ser agrupado» (defecto latente de `GameState.agrupar`, DAR glosario 08:3-8), verbo `agrupar` por efecto y verbo `no_agrupable`. Cierre: **la Agrupación natural respeta el bloqueo** (probado).
- Etapa 4: Exhumar. `exhumables(jugador)` ofrecido en `_acciones_jugar` con `Action.jugar(uid, via_exhumar=True)` sin relajar los tiempos; `MarcoJugada.exhumada`; un Talismán exhumado va al Destierro incluso anulado; no admite coste alternativo. Cierre: **esos tres puntos probados** (`tests/test_exhumar.py`).
- Cartas de prueba conectadas en `datos/programas/F3_agrupar_exhumar.json`.

## Cambios

| Archivo | Cambio |
|---|---|
| `myl/engine/cards.py` | `EXP_TURNO_ORDINAL` (vence al final del turno ordinal `hasta_turno`), `EFECTO_NO_AGRUPABLE` y `tiene_exhumar(inst)` (sobre `keywords_efectivas`). |
| `myl/engine/state.py` | `puede_agruparse` (pura) y `agrupar_carta`; `agrupar(dueno)` usa ambas, anota `bloqueadas` (solo si las hay) y emite CP-052; `expirar_efectos_fin_turno` retira los `EXP_TURNO_ORDINAL` vencidos. |
| `myl/engine/efectos.py` | Verbos `agrupar`, `no_agrupable` y `conceder_keyword` (nuevo, #190); `barajar(objetivo="en_juego")` admite `controlador` (`cualquiera`/`oponente`/`propio`) y `hasta`; emisión de CP-051/053/054; `jugar_creditos_oro_reanudar` conserva `via_exhumar`. |
| `myl/engine/game.py` | `exhumables`, `_validar_via_exhumar`, `_ventana_exhumar`; `_acciones_jugar` recorre Mano + exhumables; `_jugar_carta(via_exhumar=...)` (origen Cementerio propio, tiempos normales, sin coste alternativo ni autorización de efecto ni respuesta); destino Destierro del Talismán exhumado en `_finalizar_talisman_jugado` y `_cerrar_jugada_anulada` (prioridad: anulador > Talismán exhumado > `destino_si_anulado` > Cementerio); ranura `con_exhumar` en `jugada_en_curso`; evento `jugada_declarada` lleva `exhumada: true` solo en esa vía. |
| `myl/engine/marcos.py` | `MarcoJugada.exhumada`. |
| `myl/engine/actions.py` | `Action.via_exhumar` (entra en `key()` y `__str__`). |
| `myl/engine/condiciones.py` | Condiciones `oro_agrupable`, `hay_oro_en_juego` y `carta_en_zona`. |
| `myl/engine/filtros.py` | Filtro `aliado_coste_3_o_menos`. |
| `tools/auditar_partidas.py` | R19 («una carta no se juega dos veces») no cuenta una jugada por Exhumar (`jugada_declarada` con `exhumada`), igual que al volver a la Mano. |
| `tests/paso_d_referencia.json` | Huellas de `partidas` y `regresion` recalculadas (ver «Resultados»). |
| `datos/programas/F3_agrupar_exhumar.json` | #124, #144, #190 (completas), #206, #096 (parciales) y extensión de #121. |
| `tests/run_all.py`, `tests/test_programas.py` | Tres suites nuevas registradas; #124, #144 y #190 en `CARTAS_COMPLETAS`. |

## Criterios aplicados

- **ECL-008 D11 / P1** (`F3_adopciones.md`): agrupar es mover y una carta que no cambia de zona no cuenta (CP-051); «no puede ser agrupado» bloquea la Agrupación natural (CP-052); «el próximo turno» = turno siguiente completo (CP-053); los efectos con duración acompañan a la carta dentro del juego y se purgan al salir.
- **ECL-009 D3** (CP-054): «carta con Exhumar» = la copia tiene la habilidad al comprobarlo (impresa o concedida), vaya o no por la vía.
- **ECL-009 D7 y glosario `08:233-256`** (sin CP, literal): Exhumar respeta los tiempos normales, no admite coste alternativo ni «sin pagar su coste», admite reducciones por condiciones de juego, el Talismán exhumado va al Destierro aunque se anule y una carta anulada puede reintentarse.
- **ECL-012 Q1**: «Barajar una carta» sin zona = en juego.
- **CP-044 / E.COSTE0**: un Oro cuenta coste 0 en los filtros de coste de Barajar (afecta a los candidatos de #124).

## Cartas

| Carta | Estado | Cláusulas conectadas | Falta |
|---|---|---|---|
| #124 Castiel | **completa** | Indestructible (texto_flags), ETB y salida (Barajar una carta oponente en juego de coste 3 o menos), Fase Final (Barajar de la mano para agrupar un Oro) | — |
| #144 Magog | **completa** | Elegir un Oro que no pueda agruparse el próximo turno; Destruir un Aliado de coste 3 o menos y Robar | — |
| #190 Laboratorio Maldito | **completa** | Pagar este Oro para buscar un Aliado; un Aliado del Cementerio gana Exhumar por el turno | — |
| #206 Tumba de la Esperanza | parcial | Descartar para Robar dos; Fase Final (Desterrar de la mano para agrupar un Oro) | «Destruir o Anular una carta de coste 0» (activada mixta por modo, ECL-004 Q3) |
| #096 Expulsar el Mal | parcial | Anula una carta con Exhumar y la Destierra (ranura `con_exhumar`) | «Si tenía coste 2 o menos, puedes buscar un Aliado en cada Castillo y ponerlo en la mano o Destierro de su dueño» |
| #121 Tanin | parcial (extensión) | «No puedes controlar más copias» (`limites.controlar_copias`, frena también Exhumar) | Reducción de coste por cartas Boteadas |
| #082, #061, #068, #135, #240, #241, #242, #264, #277/#293 | sin entrada nueva | — | #082: evento «cuando haga daño» y Fuerza permanente; #061: Sellos, destruir en masa, botar con recuento, «Si es Anulado» (E.ANULADO de ECL-010, otra etapa); #068: coste opcional que reduce el coste y Bota con fórmula «o»; #135/#241/#242/#277: modos «elige hasta dos», convertir, silenciar, restricción de jugar y de habilidades; #240: Barajar o Desterrar como coste alternativo por opción y «los Aliados pierden Furia e Imbloqueable»; #264: suma de costes y aura de portador. Se usan como fixtures sobre su definición real. |

## Pruebas

- Nuevas, registradas en `run_all`: `tests/test_agrupar_efecto.py` (53: `puede_agruparse`, `agrupar_carta`, Agrupación natural, flujo de turnos con expiración, verbos `agrupar`/`no_agrupable`/`conceder_keyword`, `barajar` con `controlador` y `hasta`, #061 como efecto, condiciones, CP-051/052/053), `tests/test_exhumar.py` (33: `tiene_exhumar`, `exhumables` y sus tiempos, acciones legales, jugar desde el Cementerio, rechazos sin mutación, coste alternativo, Talismán exhumado, anulado, destino del anulador, reintento) y `tests/test_cartas_F3_agrupar_exhumar.py` (47, un test por cláusula con la convención `test_cNNN_*`; CP-052/053/054 desde cartas reales).
- Ajustadas: `tests/test_programas.py` (`CARTAS_COMPLETAS` y la comprobación de que #206 declara su disparador), `tests/paso_d_referencia.json`.
- **Roja:** `test_agrupar_efecto` falló con `ImportError` (`EFECTO_NO_AGRUPABLE`) contra `f1bf9b4`; `test_exhumar` falló con 28 errores `TypeError: Action.jugar() got an unexpected keyword argument 'via_exhumar'` antes de implementar (4 pasaban trivialmente: `tiene_exhumar` sobre keywords impresas); las tres suites completas se reejecutaron sobre un `git archive` de `f1bf9b4` y fallan con `ImportError` en la primera línea. Las pruebas de las cartas se escribieron junto con el JSON; el comportamiento nuevo que prueban (verbos, condiciones, `con_exhumar`) está cubierto por rojas de mecanismo.
- Defectos hallados por la suite al implementar: el despachador de `salida` ignora `opcional` (por eso la salida de Castiel se expresa como «hasta una carta») y la regla R19 del auditor.

## Fusión con la rama de trabajo (6a74384)

Conflictos resueltos conservando ambos lados en `cards.py` (efectos de silencio + `EXP_TURNO_ORDINAL`/`EFECTO_NO_AGRUPABLE`), `state.py` (imports), `efectos.py` (verbos de silenciar + los míos; `EFECTOS` con todos) y `tests/test_programas.py` (`CARTAS_COMPLETAS`). Silencio: `tiene_exhumar`/`_tiene_exhumar` usan `keywords_con_auras`, así que una carta silenciada por nombre (#234) no se exhuma (`ExhumarYSilencio`). Ninguna de mis cartas está en otro fragmento salvo #121 (extensión sobre `base.json`) y #135 (A8, sin tocar).

## Resultados

- `python tests/run_all.py`, `test_costes` (194, 0 fallos), `unittest` de criterios y trazabilidad (68 OK), validador y `--self-test` (115 filas, 81 enlaces), `py_compile`, `tools/auditar_partidas.py` (sin hallazgos), `generar_reimpresiones.py --check` y `metricas_catalogo.py --estricto`: ver respuesta final del agente (suites: RESUMEN_SUITES).
- `tests/paso_d_referencia.json`: huellas de `partidas` (34 de 60) y `regresion` (27 de 40) recalculadas (clave `recalculadas_f3_etapa_4`); con `Game.exhumables` desactivado las 100 coinciden con la referencia anterior.

## Dudas (sin decidir; opción conservadora aplicada)

1. **«Agrupar un Oro» ¿propio o también del oponente?** Se implementa solo el propio (ECL-010 E.ANULADO dice «de su Oro Pagado» para #061). Si el usuario lo quiere abierto, cambia `efectos._candidatas_agrupar`. Afecta a #124 y #206 (y a #243, no conectada).
2. **Activadas sin «En tu Vigilia»** (#144 segunda activada, #190 segunda) se declaran con los momentos por defecto (Vigilia propia, ECL-004 Q4). El texto literal admitiría también la Guerra y el turno rival.
3. **`salida` no admite `opcional`**: «puedes Barajar» al salir se modela como `hasta: true` (0 elegidas = no usarla), sin declaración ni orden APNAP ni Paso D como un ETB. Conviene que el dispatcher de salida adopte la declaración opcional común.
4. **Exhumar en el Paso D**: la vía no se ofrece como respuesta (`_responder` la rechaza). Ninguna carta del catálogo es a la vez de modo respuesta y con Exhumar.
5. **Exhumar con objetivos de declaración**: un Talismán con `objetivos_declaracion` no se ofrece por Exhumar desde el Cementerio (el contrato `_validar_resolucion_talisman` ya limitaba los objetivos a la Mano). Hoy ninguno de los Talismanes con Exhumar tiene objetivos de declaración conectados.
6. **No implementado de ECL-009 D2/D7**: la plantilla autorreferente `via_cementerio` (#014/#047 Belfegor, #147 Marchosias, con Botar como coste adicional) y la condición de coste «Libro de Enoc» no existen; Exhumar solo funciona con la keyword (impresa o concedida). #014/#047/#147 no se conectaron.
7. **Reducciones de coste con Exhumar**: se usa `coste_efectivo` (modificadores continuos y vetos #174/#116 como en cualquier jugada); la reducción opcional «Descartar una carta para reducir su coste» de #068 no existe.
8. **El cambio de comportamiento en partidas simuladas es real**: los bots de prueba juegan ahora cartas con Exhumar desde el Cementerio (34 de 60 partidas sembradas y 27 de 40 de regresión cambian de huella; con `exhumables` desactivado coinciden con la referencia anterior en las 100).

## Posibles conflictos de fusión

`tests/run_all.py` (suites nuevas), `tests/paso_d_referencia.json` (huellas: regenerar al fusionar con cualquier otra etapa que cambie partidas), la frase de distribución de clases y las expectativas del validador (`EXPECTED_ROWS`/`EXPECTED_LOCAL_LINKS`) en la matriz de avisos, `criterios_provisionales/README.md`, `registro_eventos_aplicacion.md`, `01_arquitectura.md` y el índice `especialista_claude/README.md` (filas ECL-008/009, que comparte con la etapa de silenciar); `cards.py`, `state.py`, `efectos.py` (`EFECTOS`) y `condiciones.py`, que otros agentes también amplían.
