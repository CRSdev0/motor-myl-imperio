# F4 oleada 3 / D.TRIGMOV: disparadores de jugada y movimiento (2026-11-01)

## 1. Alcance

- Eventos nuevos en `EVENTOS_CONOCIDOS`: `jugada`, `movida`, `talisman_resuelto`; los filtros de `salida` y `entrada` se amplían con la clave declarativa `cuando` (módulo puro `myl/engine/movimientos.py`, que valida el formato al cargar y decide si un hecho cumple el filtro).
- Fragmento `datos/programas/oleada3_trigmov.json`: 6 diseños nuevos (#006, #071, #114, #126, #235, #300) y 9 extensiones (#004, #041, #089, #112, #156, #233, #265, #296). No se tocan CardDb ni textos impresos; las reimpresiones (#050, #054) salen de `tools/generar_reimpresiones.py`, que ahora hereda las `extensiones` del diseño.
- Sin cambios en `F*_adopciones.md` ni en `criterios_provisionales/especialista_claude/`.

## 2. Contrato

| Evento | Dónde se despacha | Filtro `cuando` |
|---|---|---|
| `jugada` | Paso C de toda jugada (`_jugar_carta`, tras el pago y el registro de historial; ECL-005 Q9: cuenta aunque luego se anule), en el mismo bloque APNAP que "jugada sin pagar su coste" (`Game.disparar_jugadas`). Una disparada que deje elección se resuelve antes del Paso D y del E. | `jugador` (`propio` por defecto), `tipos`, `coste_min` / `coste_max` (coste B1) |
| `salida` | La propia carta sale del juego (ya existía). El lote lleva ahora `destino` y la carta causante (`fuente`) en destruir, desterrar y barajar. | `causa` (`destruida`, `desterrada`, `barajada`, `botada`, deducida de la razón del movimiento), `a`, `fuente_tipo`, `causante`, `zona_de: controlador_previo` |
| `movida` | La propia carta cambia de zona FUERA del juego: Barajada desde la Mano (efecto y coste), Botada del tope (efecto, daño de combate en C4.c y C4.d, coste), Desterrada de Castillo, Mano o Cementerio. Va por `disparar_salidas_lote` (coordinador APNAP, ECL-015/017). | `de` (obligatorio), `a`, `causa`, `por_dano`, `posicion: tope`, `causante`, `fuente_tipo`, `interrumpe` |
| `entrada` | Ya existía; amplía el filtro y admite observadores fuera del juego con `desde_zonas` (Mano, Cementerio). | `jugador`, `origen` (zona de la que viene), `alternativas` (O de `tipos` y `origen`) |
| `talisman_resuelto` | Fin de `_finalizar_talisman_jugado` cuando el Talismán se resuelve (también sin efecto; no tras error ni aborto). | `jugador`, `filtro` (nombre de filtro, p. ej. `sello`) |

Reglas fijadas:

- **Destruida** = razón de Destruir (efecto, coste o combate). Un Arma enviada por quedarse sin portador (`arma_sin_portador`) y el arrastre del portador no tienen causa: no disparan "Destruida" (ECL-026 P6, decisión 7).
- **"Puesta en tu Cementerio"** (#235, #112): `a: Cementerio` + `zona_de: controlador_previo`; si el dueño no es el controlador al salir, no se dispara (ECL-026 P6, decisión 8; confianza baja).
- **Por daño** (`por_dano`): razón `dano` = Botar de un efecto y daño de combate. El coste de Botar es `botada` pero no "por daño" (DUDA 4).
- **Interrupción** (`cuando.interrumpe`, #089, #233): al moverse la carta, `GameState.botar_castillo` y `danar_castillo` (callback `_callback_interrumpe`) y `Game.desterrar_varias` dejan de mover el resto; la disparada `movida` hace el Destierro de la propia carta.
- `posicion: tope`: la carta salió del tope del Castillo, o de un prefijo contiguo de cartas que se mueven en el mismo lote.
- `GameState.ultimas_botadas` recoge los UID del último Botar o daño; `botar_castillo` y `danar_castillo` aceptan `causante`.
- `barajar` acepta `fuente` (para "por un Aliado"); `carta: "fuente"` vale ahora también en `barajar`.
- Filtros nuevos: `aliado_coste_2_o_mas`, `talisman_coste_1_o_mas`.
- Las consultas siguen puras; el despacho solo ocurre al resolver. Sin observadores declarados, el log y el RNG no cambian.

## 3. Cartas

| Carta | Estado | Cláusulas |
|---|---|---|
| #004 / #054 Uriel | completa | jugarlo de tu Destierro pagando su coste (activada de Vigilia desde el Destierro, DUDA 1); un Uriel por turno; activada de repartir, robar y desterrar; "Desterrado por un Aliado" (salida): Baraja un Aliado de coste 2+ de tu Destierro |
| #006 / #050 Ángel Jofiel | completa | Indesterrable; activada de mostrar y Botar su coste; `jugada` de Tótem de coste 2+ (una vez por turno): el oponente Descarta |
| #041 Visión de Enoc | completa | + `movida`: Botada por daño, puedes Barajar hasta cinco cartas de los Cementerios |
| #089 Abraham | completa | + `movida` con `interrumpe`: Botada o Desterrada del tope por daño o efecto oponente, se detiene el resto y se Destierra |
| #233 Miguel Grau (extra) | completa | + la misma cláusula con "Botas esta carta desde tu Castillo por daño" |
| #156 Yomiel | completa | `movida`: Barajado desde tu mano por un Aliado (efecto o coste): busca y juega un Talismán de coste 1+ pagándolo y Baraja una carta de tu mano |
| #235 Lanza Argenta | completa | portador +2 e Indesterrable; activada de dos modos (cancelar o Robar tres); salida "puesta en tu Cementerio" (solo el del controlador previo) |
| #265 Incensario Seráfico | completa | `entrada` desde la Mano o el Cementerio (oponente, ya puso más de un Oro este turno) |
| #296 La Serpiente del Edén | completa | Furia; ETB; Fase Final; salida con causa destruida |
| #071 Camael | **parcial** | `jugada` de Arma. Falta el ETB: `buscar` con destino jugar no admite `reduccion_coste` (residuo D.COSTE) |
| #112 Diadema Angelical | **parcial** | ETB y salida a Cementerio o Destierro. Falta la activada: el verbo `jugar` no concede "no puede ser Anulado" |
| #114 Los Siete Sellos | **parcial** | No convertible y `talisman_resuelto` (2 veces por turno). Falta "no pagas costes adicionales" (no hay mecanismo de exención) |
| #126 Arakiel | **parcial** | activada y `movida` (Barajar hasta tres de los Cementerios). Falta "Descartar una carta para jugarlo sin pagar su coste" (DUDA 3) |
| #300 Lucifer, el Caído | **parcial** | ETB y `entrada` (Oro o carta de un Cementerio, 2 veces por turno) que silencia una carta EN JUEGO. Falta la rama "en el Cementerio" (silencio fuera del juego, D.CONTCEM) |

## 4. Criterios

- No se abre CP-091: ninguna lectura exige un aviso `solo_auditoria` nuevo (la interrupción es el texto literal de #089 y #233; el resto se modela de forma conservadora y se anota como DUDA). Siguiente CP libre: CP-091.
- Si el director adopta alguna DUDA como criterio, se abrirá entonces el CP con su procedimiento completo y habrá que reflejarlo en la columna CP del índice del Especialista.

## 5. Pruebas

- Motor: `tests/test_disparadores_movimiento.py` (76): módulo `cuando`, `jugada` (filtros, B1, Paso C, límites, APNAP, opcionales, pureza), `salida` filtrada (causas, Arma sin portador, Cementerio del controlador previo, fuente), `entrada` (jugador, origen, alternativas, `desde_zonas`), `movida` (Mano, Castillo, Botar, combate, Desterrar, coste, tope contiguo), `interrumpe`, `talisman_resuelto`.
- Cartas: `tests/test_cartas_oleada3_trigmov.py` (73): un test por cláusula (`test_cNNN_*`).
- Registradas en `tests/run_all.py`; `tests/test_programas.py::CARTAS_COMPLETAS` recoge las 11 completas (incluidas #050 y #054).
- Cambios de contrato: ninguno en tests existentes. `tools/generar_reimpresiones.py` aplica las `extensiones` al diseño antes de copiar (necesario para #054).

## 6. DUDAS

1. **#004 "Puedes jugarlo de tu Destierro pagando su coste".** Se modela como activada de Vigilia desde el Destierro que juega la propia carta (`jugar carta: fuente`), la vía que ofrece el motor. Alternativa: una acción de jugar con origen Destierro. La activada se ofrece aunque no haya Oro para pagar y entonces no hace nada.
2. **"Cuando sea Desterrado / Destruido / puesto en tu Cementerio" solo desde el juego** (#004, #296, #235, #112). Sin "desde tu mano" el texto se lee de la carta en juego.
3. **#126 "jugarlo sin pagar su coste".** Tras Barajarlo la carta es una más de un Castillo barajado: sin origen de jugada, no se conecta.
4. **Botar como coste no es "por daño".** Se dispara `botada` (y `movida`) pero `por_dano` solo vale para Botar de efecto y daño de combate.
5. **#089 y #233, interrupción.** "Dejas de Botar o Desterrar" detiene el resto de ESE Botar o Desterrar (también el daño de combate), nunca las demás partes de la jugada. El Destierro de la propia carta es una disparada (con su Paso D), no un reemplazo.
6. **"Por un Aliado" y "efecto oponente".** La carta causante es la fuente del efecto (o la que paga el coste); "oponente" se mide por el controlador de esa fuente, o por el jugador del efecto en el Botar.
7. **#300 "una carta" (silencio).** Cualquier carta en juego de cualquier jugador; la rama "en el Cementerio" queda fuera.

## 7. Verificación final

- `python tests/run_all.py`: **166/166 suites en 2049.8 s** (pasada completa final; las anteriores dieron fallos por tests que fijaban el estado parcial, por #089/#233 —que ya son Escudo de Daño por su texto— y por el Paso C de las jugadas sin coste, todo corregido y repetido).
- `test_costes.py` 235 aserciones, 0 fallos; `test_criterios_provisionales_eventos` y `test_trazabilidad_criterios` 68 pruebas OK; `validar_matriz_integracion_avisos.py` y `--self-test` OK; `py_compile` OK; `auditar_partidas.py` sin hallazgos; `generar_reimpresiones.py --check` OK (18); `metricas_catalogo.py --estricto` OK (177 con entrada, 87 completas).
- Cambios de contrato en tests existentes (todos por completar cartas): `test_cartas_oleada3_hist` (#089), `test_cartas_robar_nivel1` (#112, #156), `test_cartas_robar_nivel2` (#265), `test_cartas_F3_respuestas` (#041), `test_cartas_A3` (#004/054), `test_cartas_A1` (#296), `test_cartas_oleada1_costes` (#233) y `test_bandido_127` (el Oro Inicial #114 trae su propia restricción).
- #089: el daño lo cubre el Escudo de Daño del motor (`es_escudo_dano`); la disparada `movida` con `interrumpe` cubre solo Desterrar del tope por efecto oponente. #233 queda completa solo por el Escudo.

## 8. Actualización ECL-029 (2026-11-01)

Las DUDAS 1, 3, 5 y 7 y los parciales de §3 quedan superados por [F4_ecl029](F4_ecl029.md): #004/#054 pasa a permiso de jugar desde el Destierro (`Action.jugar(via_destierro=True)`, sin activada); #089 deja la disparada `movida` por un escudo en línea (`interrumpe_movimiento`) y #233 sigue siendo Escudo de Daño; #126 conecta el modo «Descartar para jugarlo»; #300 silencia cartas del Cementerio; #071, #112 y #114 se completan. Con ello las 14 cartas de D.TRIGMOV y sus reimpresiones #050 y #054 quedan completas. El texto de §3 y §6 se conserva como historia.

> **Actualización 2026-11-02 (ECL-030 B2, [F4_ecl030](F4_ecl030.md)):** el ETB de Camael #071 pasa a `modos_declaracion` (Cementerio propio = objetivo del Paso A, CP-068; Castillo propio en el Paso E); Raguel #120 y Remiel #072 conservan la elección de origen en el Paso E (anotado como pendiente de bajo impacto).
