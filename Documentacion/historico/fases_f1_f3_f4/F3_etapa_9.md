# F3 etapa 9 — cierre de F3 (interacciones cruzadas, fuzz, auditor, trazabilidad y pendientes)

Fecha: 2026-10-24. Cierra F3 según `PLAN_CONTINUACION_2026-10-17.md` §4. **No crea CP** (rango de reserva CP-088 a CP-090 sin usar): no se aplicó ninguna interpretación nueva en una resolución efectiva. Los dos defectos funcionales corregidos son fallos de implementación de criterios ya adoptados (ECL-015 Q3 y la marca `sin_pagar_coste` de F3 etapa 5). Los registros `F*_adopciones.md` no se tocaron.

## 1. Método

1. Lectura de los registros `F3_etapa_*.md`, `F3_ecl0*.md` y `F3_adopciones.md` para listar interacciones y pendientes.
2. Casos dirigidos sobre las combinaciones nombradas en el encargo (conversión × silencio × prevención × exhumar × jugar por efecto × combate × disparadas), con sondas previas fuera del repositorio; solo se dejaron como prueba las que no tenían cobertura.
3. **Fuzz de cierre** (nuevo): partidas de bots con mazos cargados de las 84 cartas cuyo programa de catálogo usa convertir, silenciar, prevenir, agrupar, jugar, anular, cancelar, inmunidades, `resolucion_talisman` o Exhumar. Unas 4 800 partidas fuera del repositorio (semillas 0–5 800, `bot_primera` y bot aleatorio, ventana `solo_si_hay_respuesta` y, en una de cada tres, `siempre`) con invariantes (cada dueño conserva 50 cartas, zona declarada = lista, uid único, `jugandose` solo en cartas con su `MarcoJugada` abierto y fuera de juego, sin marcos ni elecciones huérfanos al terminar, siempre hay acciones legales) y el auditor. Las semillas que destaparon defectos pasaron a `tests/test_f3_cierre.py::FuzzF3`.
4. Trazabilidad CP-047 a CP-087 con una comprobación mecánica (ficha, fila de la matriz, README de criterios, índice del Especialista, emisor en el código, prueba con el literal del CP, y pruebas citadas en matriz y ficha que existen).

## 2. Defectos funcionales (corregidos, con prueba roja)

| # | Defecto | Cómo apareció | Corrección | Roja |
|---|---|---|---|---|
| F-1 | **Declaración de disparadas sin acciones legales** con dos o más obligatorias y alguna opcional en el mismo bloque (p. ej. dos Shango #180 y un Castiel #124 en la Fase Final). El juego quedaba **bloqueado**: `acciones_legales` devolvía `[]` con la elección `declaracion_disparadores` abierta. | Fuzz, semillas 863 y 953 | `game._abrir_declaracion_bloque_entrada.validar`: el protocolo acumulativo propone una carta por acción; un prefijo solo puede contener obligatorias hasta tenerlas todas (con una obligatoria nada cambia: sigue siendo la primera); la confirmación y la selección completa siguen exigiendo todas las obligatorias. Aplica ECL-015 Q3 sin cambiarlo (omitir una obligatoria sigue rechazándose sin mutar). | `DeclaracionVariasObligatorias` (7 pruebas): 5 fallos y 2 errores contra `HEAD`, salvo los controles (una obligatoria y consultas puras) |
| F-2 | `carta_jugada` de una jugada **anulada** que no pagaba su coste impreso (Juramento #094 juega a Serafín desde el Cementerio y Santa Diestra #211 la anula) no llevaba `sin_pagar_coste`: el registro era incompleto y el auditor (R19) lo tomaba por un bug de cobro («pagado=0 impreso=N»). | Fuzz, semilla 296 y otras seis | `game._cerrar_jugada_anulada` añade la marca como ya hace el cierre normal de la jugada | `AuditorAnuladaSinPagar` (2 pruebas): 2 fallos contra `HEAD` |

Roja medida contra una copia de `HEAD` (`git archive`) con `tests/test_f3_cierre.py`: los dos grupos anteriores (9 pruebas) → 5 fallos y 2 errores (las dos pruebas verdes son controles); `FuzzF3` → error de `setUpClass` en la semilla 863 («sin acciones legales con elecciones=[declaracion_disparadores]»); `InteraccionesCruzadas` (14 pruebas) y `AuditorF3` → verdes en `HEAD` (cierran huecos de cobertura, no revelan defectos).

**No son defectos** (descartados en el análisis del fuzz): una carta `jugandose` que sigue en la Mano al terminar la partida por derrota en mitad de su resolución (diseño documentado: `_descartar_marcos_huerfanos` no toca la carta); y `D14-D7.2`, que se emite con un identificador que no es un CP (decisión de proyecto D14, descrita en el resumen de la matriz).

## 3. Interacciones cruzadas probadas (`tests/test_f3_cierre.py::InteraccionesCruzadas`, 14 pruebas)

| Interacción | Resultado fijado |
|---|---|
| Tótem convertido en Aliado y silenciado | Se destruye como Aliado sin prevención; prevenido conserva zona, conversión, silencio, copia y `CardDef` intacto; un solo `accion_prevenida` y CP-078 |
| Prevención declarada y conversión que renueva la copia | La prevención no se traslada (`prevencion_sin_efecto`) y el efecto global alcanza la copia nueva (CP-078 + CP-071) |
| Activada de prevención (#128) de carta silenciada o convertida sin habilidad | No se ofrece |
| Aliado convertido en Oro frente a un filtro de coste de la ranura de prevención | No cumple `coste_2_o_menos` (U6); sin conversión sí |
| Talismán exhumado con «Elige 2» | Pregunta la combinación en el Paso A, resuelve los dos modos y va al Destierro |
| Ídem anulado | Destierro sin resolver ningún modo |
| Talismán exhumado cuyo efecto es prevenido | Resuelto «sin efecto» y al Destierro |
| Talismán con `destino_final` convertir y efecto prevenido | Se convierte igualmente (ECL-023 U2); anulado, no |
| Prevenir `salir_del_juego` de uno de dos Aliados con disparada de salida | Solo se dispara la salida del que sale (2 robos sin prevención, 1 con ella) |
| Carta con `inmunidades: ["prevenir"]` jugada por efecto desde el Cementerio | La respuesta de prevención no se ofrece (igual que en la jugada ordinaria); control sin inmunidad: se ofrece |
| `jugandose` durante una prevención | Solo las cartas de jugadas abiertas (la fuente y la respuesta); ninguna es objeto previsto; tras cerrar, ninguna |
| Consultas durante la ventana | Puras (huella de estado, log, RNG y marcos sin cambios) |

Además `AuditorF3` (5 pruebas) hace pasar por el auditor logs reales de: daño de combate prevenido, escudo diferido en combate, efecto prevenido y sin prevenir, Talismán exhumado resuelto y anulado, y conversiones en juego y al resolver: 0 hallazgos.

## 4. Fuzz, regresión, auditor y determinismo

- **Suites existentes**: línea base antes de tocar nada: `python tests/run_all.py` 154/154 en 1199,7 s. Incluyen `fuzz` (operaciones internas), `regresion` (2 500 partidas), `determinismo_hashseed`, `auditor`, `robustez_f1` y `paso_d`. Huellas de referencia (`paso_d_referencia.json` y las de las suites de regresión): **no se regeneraron**; ninguna cambió (ver resultado final).
- **Auditor** (`tools/auditar_partidas.py`): no desconocía los eventos de F3 (solo lee `mover`, `carta_jugada`, `coste_pagado`, etc.), pero ninguna regla vigilaba su semántica y su resumen de cobertura no los mencionaba. Se añadieron, con auto-pruebas en `tests/test_auditor.py` (de 69 a 80 aserciones):
  - **R23** «lo prevenido no se afecta» (CP-078/CP-079): tras `accion_prevenida` (evento `afectar_carta` o `salir_del_juego`) y hasta el cierre de la resolución (`accion`, `talisman_resolucion_finalizada`, `fin_turno`, `jugada_declarada`, `habilidad_activada`), la carta protegida no se mueve por destruir, desterrar, barajar, subir ni convertir (los costes quedan fuera: no son prevenibles, D8.5); y no se previene una carta que ya no está en juego.
  - **R24** «Talismán exhumado va al Destierro» (ECL-009; DAR 08:241-248), también si es anulado.
  - Cobertura F3 en la salida del auditor (`accion_prevenida`, `prevencion_sin_efecto`, `talisman_modo_elegido`, `parte_ligada_omitida`, `escudo_dano_creado`, `convertir`, `conversion_expira`, `perder_habilidad`, `objetivo_no_vigente`, `jugada_anulada`, `jugada_sin_coste`).
  - R23/R24 se ejecutaron sobre las 2 400 partidas del fuzz posteriores a las correcciones sin falsos positivos. El escudo diferido no necesita regla propia: R10/R13 leen `corte_escudo`, el daño menor no viola R13 y `AuditorF3` lo comprueba.
- **Fuzz de cierre**: en esas 2 400 partidas, 0 incidencias (invariantes, acciones legales, `jugandose`, auditor); en las 2 400 anteriores aparecieron F-1 (2 partidas) y F-2 (7 partidas). Cobertura de avisos CP en una muestra de 60 partidas: CP-047, 049, 050, 052–055, 057–060, 063, 065–069, 071, 072, 074–078, 080, 081, 083, 085–087 (el resto solo en las suites dirigidas). Exhumar ocurre en Aliados, Armas y Tótems; **no hay Talismán exhumado en partidas aleatorias** porque ningún Talismán con Exhumar está conectado (se prueba con fixtures).
- **Determinismo**: `FuzzF3` repite cinco semillas y compara la huella del log, y lanza dos procesos con `PYTHONHASHSEED=0` y `4242` y compara las huellas de tres partidas con mazos F3 (idénticas).
- **`FuzzF3`** (en `run_all`, unos 15 s): 39 partidas (9 semillas con defecto y 30 de control), invariantes, auditor, ausencia de marcos huérfanos, avisos CP emitidos ⊆ matriz y los de F3 con `solo_auditoria` (no visibles en las vistas pública ni de jugador), mecánicas F3 ejercitadas.

## 5. Trazabilidad CP-047 a CP-087

Comprobación mecánica de las 41 fichas: **todas** tienen ficha `caso.md`, fila en la matriz maestra (12 columnas), fila en el README de criterios, emisor único en `myl/engine/` (una constante `CP-0NN` con su escenario) y pruebas citadas que existen. Salvo lo indicado, cada CP tiene una prueba con el literal que comprueba el aviso emitido (y, casi siempre, su ausencia en consultas).

**Brechas de trazabilidad** (separadas de los defectos funcionales de §2):

| # | Brecha | Estado |
|---|---|---|
| T-1 | **CP-076**: ninguna prueba comprobaba el aviso (solo lo citaban comentarios) | Corregida: `test_c143_convierte_un_totem...` ahora exige un aviso `solo_auditoria`, y `test_c143_el_aviso_cp076_solo_se_emite_con_fuerza_igual_al_coste` fija que no sale con Fuerza fija ni desde consultas (`tests/test_cartas_F3_convertir_concedida.py`) |
| T-2 | Índice del Especialista: la fila **ECL-011** tenía la columna CP en «—» aunque CP-062 a CP-065 derivan de ECL-011 | Corregida |
| T-3 | Índice del Especialista: **fila duplicada de ECL-020** (la segunda con «—») | Corregida (se conserva la fila con CP-061) |
| T-4 | Índice del Especialista: ECL-024 omitía CP-079 (ampliación a subir a la Mano) y ECL-025 omitía las revisiones CP-079, CP-084 y CP-086 | Corregida |
| T-5 | Los avisos emitidos en partidas reales deben estar en la matriz | Fijado con prueba (`FuzzF3`); solo `D14-D7.2` es un identificador no CP (documentado) |
| T-6 | El texto de cabecera de la matriz maestra («Incluye … CP-001–CP-065 … 111 IDs») está desactualizado frente a las 144 filas | **No corregida** (narrativa histórica; los conteos vigentes y sus validaciones están en «Resumen de progreso» y los comprueba el validador) |

## 6. Pendientes de F3: clasificación

Leyenda: **(a)** hecho, **(b)** bloqueado por una pieza de F4 (nombre de `F4_inventario_catalogo.md` §3), **(c)** pendiente de dictamen (DUDA real, ver §8). «Parcial/sin conectar» se refiere a la carta del catálogo, no al mecanismo.

### 6.1 Mecanismos del plan de F3

| Etapa | Alcance | Clasificación |
|---|---|---|
| 0 | `efectos_temporales`, `keywords_efectivas` | (a) |
| 1–2 | Silenciar (instancia, continuo, anti-bucle, «entra sin habilidad») | (a) |
| 3 | Agrupar por efecto, «no agrupable» | (a) |
| 4 | Exhumar (keyword, tiempos normales, Destierro, sin coste alternativo, objetivos en el Paso A) | (a) |
| 5 | Jugar sin coste, costes alternativos, verbo `jugar`, objetivo de zona pública | (a) |
| 6–7 | Convertir (en juego, temporal, habilidad concedida, al resolver) | (a) |
| 8 | Prevenir (Paso D, ventana de evento, eventos sin objeto, modos, vía gratuita, escudo diferido, anular/cancelar, inmunidades) | (a) |
| 9 | Cierre (esta etapa) | (a) |

### 6.2 Huecos y cartas

| Pendiente | Cartas | Clase | Pieza o motivo |
|---|---|---|---|
| Marca `ligado_a_anulacion` (ECL-025, ECL-005 Q13.2) | — | (a) | Mecanismo hecho y probado (`test_ecl025::P4Serafin228`) |
| Conectar la marca | #021, #096, #166 | (b) | #096: `D.CTORTAL` («si tenía coste ≤ 2» y mano o Destierro del dueño). #021: `D.COSTE` (descartar para reducir coste) + `D.CTORTAL` + `D.ELIGERIVAL`. #166: `D.CTORTAL` + poner en juego bajo tu control (`D.CONTROL`). No se conectaron: un Talismán parcial jugable alteraría las partidas de bots y la marca ya está probada con fixtures |
| «Cuando Botes esta carta por daño» | #041 | (b) | `D.TRIGMOV` |
| Coste adicional por la carta nombrada («nombra una carta…») | #228 | (b) | `D.NOMBRAR` (el verbo `nombrar` ya sirve para silenciar por nombre: #191, #234) |
| Continua «cuatro Aliados Jinete: el oponente puede utilizar hasta tres habilidades» | #268 | (b) | `D.REST2` (+ `D.COND`) |
| Coste «Desterrar esta y otra carta de tu mano» y «Barajarlos al comienzo del siguiente turno» | #088 | (b) | `D.COSTEDECL` (coste compuesto) y efecto diferido (`D.FASE`; E.MATUSALEN ya adoptado: conjunto fijado al resolver). El «prevenir el daño de hasta dos Aliados» ya está soportado (CP-079) |
| Restricciones y costes adicionales que un efecto impone al jugador («afectarte», ECL-025 U3, #280 modo 2) | #135, #228, #254/#292, #045 | (b) | `D.REST2` y `D.COSTE`/`D.NOMBRAR`: no existe el verbo que los cree; `Game._eventos_de_paso` queda listo para añadirlos con la primera carta (prueba `test_restricciones_y_costes_adicionales_no_son_expresables`) |
| `jugar` con reducción de coste («reduciendo su coste en un Oro, mínimo 0») | #001, #015, #028 | (b) | `D.COSTE` (decisión del director sobre `reduccion_coste` en `jugar`, `F3_ecl021` duda 4) |
| Jugar un Talismán desde la Mano por un efecto («una carta de tu mano») | #001, #015, #028 | (b)/(c) | Hoy se rechaza («la jugada desde la Mano es la ordinaria»); ver DUDA 3 |
| Constructores y elección «hasta N» en `resolucion_talisman` | #096, #105, #135, #138, #232, #241, #242, #275, #277/#293 | (b) | `D.CTORTAL` |
| Jugar un Talismán con objetivos por efecto (Buscar→jugar) | #105 | (b) | `D.CTORTAL` + `C.JUGAR` |
| «Al comienzo de cualquier Fase» | #138, #174 (y #103, #106, #125, #260) | (b) | `D.MOMENTOS` |
| «Si es Anulado…» | #037, #061, #277/#293 | (b) | `E.ANULADO`, `B.SIANUL` (oleada 4) |
| Anular o Destruir como activada («cartas de coste 0») | #206 | (b) | `A.ANULAR` como habilidad activada + `E.COSTE0` (adoptado, CP-044) |
| Anular o cancelar (dos categorías) y «jugada sin pagar su coste este turno» | #272/#290 | (b) | `B.CANCELAR`, `E.COSTE0` |
| `buscar`→jugar con `inmunidades_fijadas` y keyword de entrada | #095 | (b) | `A.INMUNANUL` + `D.KWTEMP` + `D.ACTFUERA` |
| Disparada por entrada desde el Cementerio y «hace daño de combate» | #177, #082 | (b) | `D.TRIGMOV`, `D.COMBATE` |
| Continuas y Fuerza permanente | #063 (pierde su Fuerza), #247, #264, #240, #082 | (b) | `D.AURA2`, `D.REST2`, `D.FUERZA`, `D.DANO` |
| Reducir coste descartando; reducir por Botar | #068, #121 | (b) | `D.COSTE`, `D.CANT` |
| Convertir con elección del rival y control | #097 | (b) | `D.ELIGERIVAL`, `D.CONTROL` (+ E.CONTROL) |
| Habilidad concedida: tipo requerido y «no puede salir del juego» | #151, #152, #288 | (b)/(c) | `D.CONCEDER` (oleada 4); ver DUDAS 1 y 2 |
| Disparadas y activadas desde el Cementerio, ETB con modo de pago | #191, #022/#044, #232, #263 | (b) | `D.ACTFUERA`, `D.FASE`, `D.COSTEDECL`, `D.CANT` |
| Plantilla autorreferente de Exhumar y condición «Libro de Enoc» | #014, #047, #147 | (b) | `D.COSTEDECL` + `D.ACTFUERA` (ECL-009 D2/D7, no implementada) |
| Exhumar en el Paso D y con momento propio de Fase Final | (ninguna) | (b)/(c) | Sin carta que lo exija; ver DUDA 4 |
| Efectos con elección en el Paso E y mirar/buscar tras un «Luego» no se previenen | — | (a) | Decidido en ECL-024/025 |
| Revisar interacciones, fuzz, auditor y trazabilidad | — | (a) | Este registro |

### 6.3 Cartas de prueba del plan (estado actual)

- Completas: #212, #134, #202, #234, #193, #124, #144, #190, #133, #116, #208, #094, #211, #245, #181, #180, #143, #090, #289, #136, #280, #023, #059, #276, #291, #008, #017, #035, #131, #278, #295, #102 (más #128 y #192).
- Parciales (conectadas, con la parte restante en §6.2): #138, #191, #063, #206, #096, #135, #121, #174, #247, #232, #097, #275, #041, #022, #044, #268, #228.
- Sin conectar (lotes de F4, piezas en §6.2): #082, #061, #068, #241, #242, #277, #293, #240, #264, #095, #177, #105, #272, #290, #067, #151, #152, #288, #263, #087, #088, #021, #166, #001, #015, #028.

**Conclusión de clasificación:** ningún requisito de F3 queda sin clasificar. Todo lo que no es (a) depende de una pieza nombrada de F4 o de una de las DUDAS de §8. No hay mecanismo de F3 pendiente.

## 7. Limitaciones

- Los 14 casos de §3 y el fuzz demuestran ausencia de defectos en las combinaciones probadas, no en todas las posibles; el fuzz usa dos políticas de bot y el catálogo conectado (los Talismanes con Exhumar y las cartas de la oleada 3 no están conectados, así que esas rutas solo se prueban con fixtures).
- R23 cierra la ventana de prevención con eventos del log y no con identificadores de marco (el log no los lleva en `mover`); es conservadora y no dio falsos positivos en 2 400 partidas.
- La corrección F-1 fija el orden «obligatorias antes que opcionales» en el protocolo de selección acumulativa; es un detalle de la interfaz de elección y no cambia qué conjuntos se aceptan al confirmar.
- El fichero nuevo es `tests/test_f3_cierre.py` (36 pruebas, registrado en `tests/run_all.py`); se tocaron `tests/test_cartas_F3_convertir_concedida.py` y `tests/test_auditor.py`.

## 8. DUDAS reales para un dictamen (candidatas a ECL-026)

Se aplicó siempre lo conservador y no se decidió ninguna regla.

1. **Tipo requerido por una habilidad tras convertir** (#151, #152; DAR `08_glosario.md:141-142`: la carta convertida «no podrá utilizar sus habilidades que requieran un tipo diferente»). El motor no tiene una marca de «tipo requerido» en las activadas: la activada de #151 («convierte este Aliado») seguiría ofrecida si la carta es un Oro. ¿Cuál es el tipo requerido de una habilidad (explícito en el texto, p. ej. «este Aliado», o implícito por la carta)? (`F3_etapa_7B` duda 3.)
2. **«No puede salir del juego» concedido** (#151): ¿alcanza a todos los verbos que sacan del juego (Barajar, Desterrar, Subir, costes) o solo a efectos? Interacción con el marcador existente `no_puede_salir_hasta_turno` (`F3_etapa_7B` duda 4).
3. **Jugar un Talismán desde la Mano por un efecto** («juega una carta de tu mano o de un Cementerio», #001/#015/#028): hoy se rechaza («la jugada desde la Mano es la ordinaria»). ¿Debe permitirse y, de ser así, sus objetivos se eligen en un Paso A propio dentro del efecto y la reducción de coste se aplica a su coste? (DAR 6.34-36.)
4. **Exhumar en el Paso D** (ECL-014 duda 2): ¿puede un Talismán de respuesta con Exhumar jugarse desde el Cementerio como respuesta? Ninguna carta lo exige hoy.
5. **#245 Custodios, «que controles»** (`F3_etapa_8C3` dudas 1-2): ¿un Arma controlada de otro dueño se baraja en el Castillo de su dueño (se aplicó) y «que controles» abarca las cinco zonas en juego (se aplicó)?
6. **Armas enviadas al Cementerio por conversión** (`F3_etapa_6` duda 7): ¿disparan «cuando salga del juego» de Armas? Hoy se mueven sin disparar; ninguna carta conectada lo necesita.
7. **#228 y la cancelación fuera de juego** (`F3_ecl025` dudas 6 y 7): ¿«Aliado o Tótem» cancelado incluye la habilidad usada desde el Cementerio o la Mano, o con la fuente que ya salió del juego como coste? Hoy solo se cubre una fuente en juego.

## 9. Verificación final

Con todos los cambios aplicados (una sola pasada completa, sin correcciones posteriores):

- `python tests/run_all.py`: **155/155 suites en 1243,7 s** (154 previas más `f3_cierre`, 19,5 s). Sin FALLA ni TIMEOUT. `regresion` 934,5 s, `fuzz` 29,4 s, `determinismo_hashseed` 35,6 s, `auditor` 2,5 s.
- `python tests/test_costes.py`: 219 aserciones, 0 fallos.
- `python -m unittest tests.test_criterios_provisionales_eventos tests.test_trazabilidad_criterios`: 68 pruebas OK.
- `validar_matriz_integracion_avisos.py` y `--self-test`: OK (144 filas, 124 enlaces locales, 33/33 escenarios TR).
- `py_compile` de `myl/engine/game.py`, `tools/auditar_partidas.py`, `tests/test_f3_cierre.py`, `tests/test_auditor.py`, `tests/test_cartas_F3_convertir_concedida.py` y `tests/run_all.py`: OK.
- `python tools/auditar_partidas.py`: 600/600 partidas, **sin hallazgos** (cobertura F3: `accion_prevenida` 103, `talisman_modo_elegido` 133, `escudo_dano_creado` 80, `convertir` 1 227, `conversion_expira` 385, `perder_habilidad` 2 667, `objetivo_no_vigente` 118, `jugada_anulada` 30, `jugada_sin_coste` 149; `prevencion_sin_efecto` y `parte_ligada_omitida` no ocurren en partidas aleatorias).
- `python tools/generar_reimpresiones.py --check`: OK (14 reimpresiones).
- `python tools/metricas_catalogo.py --estricto`: salida 0 (la fila de #073 «FALTAN TESTS» pertenece a `base.json`, excluido del modo estricto por ser anterior a la convención).
- Huellas de referencia: sin regenerar y sin diferencias (`git status` no muestra cambios en `tests/paso_d_referencia.json` ni en los datos). F-1 no cambia ningún conjunto de acciones legales que no fuera ya un bloqueo, y F-2 solo añade una clave a un evento de una jugada anulada sin pagar su coste.
