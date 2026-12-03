# F4 oleada 3 / D.HIST: historial del turno (2026-10-31)

## 1. Alcance

- Registro de historial por jugador (`PlayerState.historial`) del turno en curso y de los dos anteriores, con reinicio por turno.
- Condiciones declarativas `historial` y `controlas_tipos`, y cantidad dinámica `historial`, todas puras.
- Fragmento `datos/programas/oleada3_hist.json`: diez diseños (#080, #089, #120, #129, #155, #160, #161, #176, #230, #285). Siete completos y tres parciales (#089, #120, #160). #120 extiende `A1_buscar.json` y #285 extiende `base.json` mediante `extensiones` (no se duplica ningún número ni se toca `base.json`, congelado para las referencias de Paso D).
- Sin cambios en `CardDb`, en los textos impresos, en los `F*_adopciones.md` ni en `criterios_provisionales/especialista_claude/`.

## 2. Contrato

| Tema | Regla |
|---|---|
| Registros | `RegistroHistorial` (`zones.py`): `turno` global, `evento`, `tipo_carta`, `coste`, `uid`, `token`, `def_id`, `cantidad`. `GameState.registrar_historial` los escribe sin tocar log ni RNG (las huellas de partida no cambian). |
| Eventos | `jugada` (al final del Paso B, junto a `jugadas_este_turno`; ECL-005 Q9: cuenta aunque luego se anule; tipo y coste **B1**), `entrada` (toda carta que entra en juego bajo un control, por cualquier vía: `GameState.mover` → `_registrar_entrada_para_limites`), `ataque` (un registro por Aliado declarado), `dano_hecho` (por Aliado, su aportación al daño de combate al Castillo) y `dano_recibido` (total aplicado), `barajo` (cada carta que pasa al Castillo por la acción Barajar: razones `barajada`, `elegida_por_jugador`, `coste_barajar`, `barajar_cementerio`; el actor es el controlador del marco en curso). |
| Turnos | «Este turno» = el turno global en curso. «Turno propio anterior» (`anterior_propio`) = dos turnos atrás si es el turno del jugador; uno atrás si es el del rival (`GameState.turno_historial`). `registrar_inicio_turno_oro_virtual` poda lo anterior a `turno - 2`. Los registros del reparto inicial (Oro inicial) llevan `turno 0`. Los booleanos `ataco_este_turno` / `ataco_turno_anterior` siguen como estaban. |
| Identidad de copia | `ataque` y `dano_hecho` guardan `orden_entrada`: la misma copia mientras no salga del juego (cambiar de Línea renueva `identidad_copia` pero no esto). La condición con `fuente: true` solo cuenta los registros de la copia fuente. |
| Condición `historial` | `{"tipo": "historial", "turno": "este" \| "anterior_propio", "evento": ..., "tipo_carta"?: str \| [str], "coste_min"?, "coste_max"?, "filtro"?: nombre de filtro, "jugador"?: "propio" \| "rival" \| "que_juega", "fuente"?: bool, "min"?, "max"?}`. Sin `min` ni `max` basta uno; solo con `max` el mínimo es 0 (`{"max": 0}` = «ninguno»). Forma inválida = no se cumple (`validar` lanza `ValueError`). Funciona en activadas (también fuera de juego: se evalúa para quien tiene la carta), disparadas, continuas, restricciones, constructor `si` y costes. |
| Condición `controlas_tipos` | `{"tipo": "controlas_tipos", "tipos": ["arma", "totem"], "n": 2}`: suma de cartas en juego de varios tipos (#230). |
| Cantidad dinámica | `{"tipo": "historial", "turno", "evento", "tipo_carta", ...}` en cualquier `n` (suma `cantidad`). Fórmula inválida = cero + evento `*_cantidad_no_resuelta` (como el resto de D.CANT). |
| Costes | `coste_propio.condicion` y `modificadores_coste.condicion` admiten `historial` (`modcoste._cumple`); con `jugador: "que_juega"` se evalúa para quien paga (Raguel recarga a cada jugador según su propio historial). |
| Restricción `primera_jugada` | `ser_anulado` sobre `jugadas_propias` con `primera_jugada: {tipo_carta, coste_min, coste_max, turno: "propio"}`: la inmunidad cubre solo la primera jugada del jugador que cumple el criterio este turno (`Game._es_primera_jugada_de`, pura; se evalúa al anular, como el resto de inmunidades continuas, ECL-005 Q13). |
| Mirar | Ranura opcional `"mano?"` en `destinos`: el jugador elige una carta para ese destino o ninguna; la ranura siguiente recoge la carta que quede («elegir ponerla en tu mano o Cementerio»). |
| `carta: "fuente"` | `desterrar`, `modificar_fuerza` y `poner_en_juego` aceptan `carta: "fuente"` (la propia carta del programa) y se resuelve a su UID en `_aplicar_paso`. |
| Otros | `_prohibicion_portar_arma` entiende `objetivo: "propia"` («No puede portar Armas» de la propia carta); filtro `aliado_o_bandido`; `Game._evaluar_activacion` evalúa las condiciones declarativas de una activada fuera de juego para su titular (antes fallaban cerradas por no tener controlador). |

## 3. Cartas

| Carta | Estado | Cláusulas (un test por cláusula) |
|---|---|---|
| #080 Armaros | completa | reduce un Oro si jugaste Aliados de coste 1 o más este turno; ETB: Baraja hasta tantas cartas oponentes de coste 2 o menos como Aliados de distinto coste controles; ETB: Roba dos |
| #089 Abraham | **parcial** | no puede perder su habilidad; al comienzo del turno oponente, si no hiciste daño en tu turno anterior, Desterrar una carta de tu mano para Robar. Falta: Botar o Desterrar esta carta del tope por daño o efecto oponente (D.TRIGMOV) |
| #120 Raguel | **parcial** (extiende A1_buscar) | ETB de búsqueda (ya probado en A1); jugar Talismanes cuesta un Oro adicional si ya jugaste Talismanes ese turno (ambos jugadores). Falta «Los jugadores solo pueden poner un Oro en juego en su turno» (DUDA 1) |
| #129 Los Señalados | completa | Imbloqueable; no puede portar Armas; en la Fase Final, si hizo daño al Castillo oponente, gana 2 de Fuerza permanentemente |
| #155 Yehadiel | completa | reduce su coste en un Oro por cada Aliado que controles (mínimo 0); en tu Fase Final, Baraja y/o Destierra hasta tantas cartas de los Cementerios como Talismanes y Aliados hayas jugado este turno |
| #160 Mártires | **parcial** | en la Fase Final, si este Aliado atacó, Destiérralo. Falta «Cuando ataque, no se pueden utilizar habilidades ni jugar cartas por el resto de la Batalla Mitológica» (restricción global temporal, D.REST2) |
| #161 Cuatro Esposas | completa | no puede atacar; Vigilia, una vez por turno: Baraja hasta tantas cartas de tu Cementerio como su Fuerza; tu Fase Final: si no Barajaste cartas este turno, el oponente Bota tres |
| #176 Tesoro de Bandido | completa | ETB: busca un Aliado o Bandido en tu Castillo; Vigilia, si no has puesto Oros en juego este turno, pon un Oro del Cementerio oponente en tu Reserva; tus Aliados Bandido ganan 1 de Fuerza |
| #230 Trono divino | completa | comienzo de tu Vigilia, con dos o más Armas y/o Tótems: mira la primera carta y ponla en tu mano o Cementerio; la primera Arma o Tótem de coste 2 o más que juegues en tu turno no puede ser Anulado |
| #285 Infernum vox | completa (extiende base.json) | Vigilia, si no pusiste Oros en juego este turno: ponlo de tu mano en tu Reserva; ETB: Roba una carta; una vez por turno, mira seis cartas del tope de un Castillo y devuélvelas en tope y/o fondo; los Aliados oponentes pierden 1 de Fuerza |

## 4. Criterios

- No se abre CP-090: ninguna lectura nueva exige un aviso de auditoría. El registro de jugadas aplica ECL-005 Q9 (ya canonizado) y las demás lecturas dudosas se modelan de forma conservadora y quedan como DUDA (§6). Siguiente CP libre: CP-090.

## 5. Pruebas

- Motor: `tests/test_historial_turno.py` (40): registro de cada evento por la ruta real (jugada, entrada de Oro, ataque, daño hecho y recibido, Barajar), reinicio y poda por turno, turno propio anterior en el turno propio y en el del rival, condición `historial` (min / max / tipo / coste / jugador / `fuente` / filtro / formas inválidas), `controlas_tipos`, cantidad dinámica, condiciones de coste (`coste_propio` y `modificadores_coste` con `que_juega`), pureza (condiciones, cantidades y `acciones_legales` no cambian log, RNG ni historial), carga de `primera_jugada` y ranura opcional de Mirar.
- Cartas: `tests/test_cartas_oleada3_hist.py` (88): un test por cláusula (`test_cNNN_*`) más casos límite (rival, otro tipo, otro turno, opcionalidad, sin la fuente en juego).
- Registradas en `tests/run_all.py`; `tests/test_programas.py::CARTAS_COMPLETAS` recoge #080, #129, #155, #161, #176, #230 y #285.
- **Roja** (escritas antes que el código): contra el código previo, 30 de las 33 pruebas de motor de entonces fallaban (28 errores + 2 fallos; las 3 que pasaban eran negativas triviales). Las 7 pruebas de `ContratoAmpliado` se añadieron después, con el motor ya hecho, y no se vieron en rojo. Con el fragmento `oleada3_hist.json` ausente, 54 de las 88 pruebas de cartas fallan (43 fallos + 11 errores); las 34 que pasan sin él son negativas o de fijaciones que ya existían (p. ej. la entrada de #120 en `A1_buscar`).
- Cambios de contrato en tests existentes (todos por conectar cartas, riesgo ya anotado en `F4_oleada3_cant.md` §5), sin cambiar lo que prueban:
  - `tests/auditoria_mirar_cartas.py` (#285): ahora tiene dos activadas, así que la de Mirar se ofrece y se activa con `Action.habilidad(uid, objetivo=0)` (índice de la activada), no sin objetivo.
  - `tests/test_continuas_ampliadas.py::aliado` y `tests/test_cartas_F3_agrupar_exhumar.py::aliado_de_coste`: al conectarse #155 Yehadiel (el único Aliado de coste 4 sin programa) y #129 Los Señalados (el único con Imbloqueable sin programa) ya no queda ninguno sin programa; los fixtures admiten, en segunda pasada, una definición conectada (`colocar` no registra sus habilidades, así que no dispara nada). Afectaba a `cartas_F3_silenciar`, `cartas_F3_convertir`, `continuas_ampliadas`, `cartas_oleada1_continuas`, `cartas_F3_agrupar_exhumar` y `ecl019`.
- La primera pasada de `run_all` dio 156/163 por esos fixtures; tras corregirlos se repitió completa (ver línea final).

## 6. DUDAS

1. **#120 Raguel, «Los jugadores solo pueden poner un Oro en juego en su turno».** Se lee como dos límites a la vez (solo en el turno propio y como máximo uno por turno), pero no hay un punto único que impida las puestas de Oro por efecto (`poner_en_juego`, `buscar` al Oro Pagado, etc.): ni siquiera el límite de copias (D.LIMITE) lo comprueba fuera de `_poner_oro` y de jugar. La carta queda parcial (residuo D.REST2). La acción de poner un Oro de la mano ya es una vez por turno y solo en el turno propio.
2. **Coste B1 en «Aliados de coste 1 o más» (#080) y «Arma o Tótem de coste 2 o más» (#230).** Se mide con el coste B1 de la jugada (reducciones sí, recargos B2 no), por analogía con ECL-005 Q13 / ECL-009 Q15 («de coste X» de `anular`). Alternativa: el coste impreso.
3. **«Si no Barajaste cartas este turno» (#161).** Cuenta cada carta que pasa al Castillo por la acción Barajar que ejecuta el jugador (efecto o coste), sea de quien sea; el actor es el controlador del marco en curso. Barajar 0 cartas, «Baraja tu Castillo» (sin mover cartas), el mulligan y el reparto inicial no cuentan.
4. **«No has puesto Oros en juego este turno» (#176, #285).** Cuenta toda entrada de un Oro en juego bajo tu control por cualquier vía (Oro de turno, efecto, ETB, puesto desde un Cementerio); el Oro de turno de #176 la hace falsa. Alternativa: solo la acción de poner un Oro de la mano.
5. **#176 «un Aliado o Bandido».** Un Aliado, o una carta Bandido (por nombre, `arquetipos`) de cualquier tipo (p. ej. Rito del Bandido, Daga del Bandido). Alternativa: solo Aliados, con Bandido como calificativo.
6. **#230 «La primera Arma o Tótem de coste 2 o más que juegues en tu turno no puede ser Anulado».** Una jugada anulada cuenta como jugada (ECL-005 Q9): si la primera Anulada ya gastó la inmunidad, la siguiente no la tiene. La inmunidad se evalúa al anular, no se fija en el Paso A (como las demás continuas, ECL-005 Q13). «En tu turno» = el turno propio de quien juega.
7. **«Hizo daño» / «no hiciste daño» (#129, #089).** Daño de combate al Castillo (no el Botar de efectos), atribuido a cada Aliado cuya aportación fue > 0 cuando el Castillo recibió alguna carta (un Escudo de Daño que lo absorbe todo no cuenta). El Botar por efectos «daño» no se registra.
8. **«En la Fase Final» sin «tu» (#129, #160).** Se lee como la Fase Final de cualquiera de los dos jugadores (`turno: ambos`), con las condiciones sobre el turno en curso.
9. **Huecos, no dudas.** #089 (tercera cláusula, D.TRIGMOV), #160 (restricción global hasta el final de la Batalla, D.REST2) y #120 (punto 1) quedan parciales.

## 6 bis. Actualización (2026-11-01, ECL-028)

DUDA 1 (#120): resuelta por el usuario como dos límites a la vez y aplicada con un punto único de control (CP-092); #120 queda completa. DUDA 3 (#161): «Barajaste» cuenta ahora también el «Barájalo» de un Talismán resuelto y el «Baraja el resto» con resto (CP-091). DUDA 7 (#129/#089): «daño» abarca también el Botar por efecto a un Castillo ajeno (CP-091). Detalle en [F4_ecl028](F4_ecl028.md).

## 7. Verificación final

`python tests/run_all.py` **163/163 suites en 1228.2 s** (repetida completa tras corregir los fixtures de §5); `test_costes.py` OK (235 aserciones); `test_criterios_provisionales_eventos` + `test_trazabilidad_criterios` 68 pruebas OK; `validar_matriz_integracion_avisos.py` y `--self-test` OK; `py_compile` OK; `auditar_partidas.py` sin hallazgos; `generar_reimpresiones.py --check` OK; `metricas_catalogo.py --estricto` OK (167 con entrada, 73 completas).
