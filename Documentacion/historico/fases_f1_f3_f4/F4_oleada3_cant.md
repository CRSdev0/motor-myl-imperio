# F4 oleada 3 / D.CANT: cantidades dinamicas (encargo F4-3.1, 2026-10-24)

## 1. Alcance

- **Parte A (solo documentacion):** estado real de las 14 piezas de la oleada 3 y orden recomendado en [`F4_oleada3_estado.md`](F4_oleada3_estado.md); aviso al principio del inventario historico.
- **Parte B:** contrato generico de cantidades dinamicas (`efectos._resolver_cantidad_dinamica`) y un lote de **8 disenos** completos (9 numeros) en `datos/programas/oleada3_cant.json`.
- Sin cambios en `CardDb`, en los textos impresos ni en los `F*_adopciones.md`. Sin criterios provisionales nuevos (CP-088 a CP-090 sin usar): las lecturas no cubiertas por el DAR o por un dictamen se aplicaron de forma conservadora y estan en §7 como DUDAS.

## 2. Contrato

El `n` de cualquier verbo (y el de `op: hasta` y `op: repartir`) admite un dict `{"tipo": ...}`; se calcula **al resolver**, sin mutar estado (solo anota eventos `<verbo>_calculo`, `<verbo>_cantidad_no_resuelta`, `<verbo>_cantidad_cero`). Un valor negativo vale 0 y una formula incompleta o desconocida vale 0 con evento auditable.

| Formula | Parametros | Notas |
|---|---|---|
| `fuerza_carta` | `carta` | `fuerza_efectiva` de un Aliado EN JUEGO; fuera de juego, o si no es Aliado, no se resuelve (0). |
| `coste_carta` | `carta` | Carta en juego: `coste_en_juego` (impreso + modificadores continuos); fuera de juego: coste impreso. Un Oro, o una carta no Oro convertida en Oro, no tiene coste (ECL-025 U6). Sin `carta` conserva el formato antiguo (`carta_objetivo`, `objetivo_uid`...). |
| `conteo_distintos` | `por`: `tipo` o `coste`; `zona`: `en_juego` (defecto), `mano`, `cementerio`, `destierro`; `a`: `propio`, `rival`, `ambos`; `filtro` opcional | Cuenta valores DISTINTOS entre las cartas que pasan el filtro. Un Oro no aporta coste (E.COSTE0). |
| `resultado_paso` | `clave`; `medida`: `cartas` (defecto) o `coste`; `a_zona`, `de_zona`, `filtro` opcionales | Mide los movimientos de zona registrados por `op: registro_pasos` (ultimo movimiento de cada carta). `coste` suma el coste impreso (un Oro vale 0). Sin registro: 0 con evento. |

Referencia `carta` de `fuerza_carta` / `coste_carta`:

- `{"ref": clave}`: objetivo del Paso A de una activada o disparada (`objetivos_declaracion`). Se **revalida al resolver** como cualquier objetivo (CP-041): si ya no es vigente esa parte vale 0 y se anota `objetivo_no_vigente`. Una ranura usada solo por una cantidad cuenta como usada. Solo se admite como `n: {"tipo": ..., "carta": {"ref": ...}}` en `params` de un verbo de nivel superior (`Game._ref_en_cantidad`); en Talismanes y dentro de constructores se rechaza como antes.
- `"portador"`: el Aliado que porta la fuente (Armas). `"fuente"`: la propia carta. `{"paso": clave, ...}`: la primera carta que movio un paso previo. Un UID entero.

Resultado de un paso previo: `{"op": "registro_pasos", "accion": "abrir" | "cerrar", "clave": k}` rodea el paso. El registro vive en `Game._registros_pasos`, por (UID de la fuente, clave), asi que **sobrevive a las elecciones** que suspenden el programa entre dos pasos. Lo alimentan `GameState.mover` y las rutas que cambian de zona sin pasar por el (robar, botar y danar Castillo, agrupar) mediante `GameState._anotar_movimiento`.

`op: hasta` con cantidad calculada pregunta de 0 hasta el maximo (con maximo 0 no pregunta); `op: repartir` acepta cualquier formula como presupuesto (la de `diferencia_de_oro` de Tanin conserva su evento).

## 3. Cambios en el motor

- `efectos.py`: `_resolver_cantidad_dinamica` (formulas nuevas), `_carta_de_referencia`, `_valor_de_carta`, `_calcular_distintos`, `_movimientos_de_registro`, `_registro_pasos` y la rama `registro_pasos` de `_aplicar_paso`; `hasta` y `repartir` con formulas.
- `state.py`: `GameState._anotar_movimiento` (llamado por `mover`, `robar`, `botar_castillo`, `danar_castillo` y `agrupar_carta`).
- `game.py`: `Game._registros_pasos`, `_anotar_movimiento_en_registros`, `Game._ref_en_cantidad` y la validacion de `ref` en `n` dentro de `_ranuras_de_habilidad`.
- `modcoste.py`: el contador `controladas_filtro` lee el coste EN JUEGO (`def_filtrable`) en vez del impreso (E.COSTE0); necesario para «cada carta de coste 3 o mas que controles» (#153).

## 4. Cartas

| Carta | Estado | Clausulas probadas |
|---|---|---|
| #189 Spada da Lato | completa | continua del portador; ETB opcional «Robar tantas cartas como Fuerza tenga el portador» (`fuerza_carta` + `portador`) |
| #119 Paladin de la Esperanza | completa | ETB opcional: buscar hasta dos Aliados y/o Armas al Cementerio; «si lo haces», robar hasta una por cada Aliado puesto (`registro_pasos` + `resultado_paso` + `hasta`) |
| #201 Karakorum | completa (extension de A5) | continua +1 Fuerza; activada: mirar tantas cartas como Aliados controles, dos a la mano, barajar el resto (`conteo`) |
| #184 Saltigue | completa | ETB opcional con «solo controlas Sacerdotes»; barajar y/o desterrar hasta dos de los Cementerios y robar esa misma cantidad (`repartir` + `resultado_paso`) |
| #142 Cadenas del Abismo | completa (extension de A1) | continua del portador; activada de Vigilia (buscar un Arma); Fase Final propia: barajar y/o desterrar hasta tantas como la Fuerza del portador (`repartir` con `fuerza_carta`) |
| #076 Metatron | completa (extension de A7) | Indestructible; coste `mano_otras` (min. 1); activada de Vigilia con sus dos opciones |
| #153 Sandalfon | completa | coste: 2 por cada carta de coste 3+ controlada (min. 1, coste en juego); activada: mostrar hasta coste 4+, a la mano, barajar y el oponente Bota igual a su coste (`resultado_paso`, `medida: coste`) |
| #005 / #078 Chamuel | completa (reimpresion generada) | activada de Vigilia (barajar hasta dos de coste 2-, o robar dos y Oro para Totem); activada «el oponente Bota tantas como el coste de una carta en juego» (`coste_carta` con `ref`); Fase Final propia: barajar y/o desterrar hasta cuatro |

Las reimpresiones se generaron con `python tools/generar_reimpresiones.py` (solo #078).

Tests de las tres cartas que ya existian como parciales actualizados: `test_cartas_A5.py` (#201), `test_cartas_A1.py` (#142) y `test_cartas_A7.py` (#076) esperaban `completo_carta: false`; `tests/test_programas.py::CARTAS_COMPLETAS` recoge las 9 nuevas.

## 5. Fixtures

Al conectar las cartas se rompieron tres fixtures que tomaban "la primera carta sin programa" (ver §7); se corrigieron. Hallazgo no corregido: el **Oro de prueba** (`oro_de_prueba`, `def_id` -1) en la Reserva rompe `condiciones.solo_controlas_aliados` (`GameState.tipo_efectivo` consulta `db.get(-1)`); #184 se prueba pagando con Oros reales. Solo afecta a pruebas que juegan con `jugar_desde_mano` una carta con esa condicion.

## 6. Cartas citadas por D.CANT que NO se conectan

| Carta | Motivo |
|---|---|
| #009/#027 Satanas | «tantas cartas como su Fuerza» tras Subir al Aliado a la mano: la Fuerza de una carta fuera de juego no esta decidida (DUDA 3); lleva ademas una duda previa del inventario. |
| #063 Trompeta del Apocalipsis | el oponente elige la carta del Cementerio (`D.ELIGERIVAL`) y falta «el portador pierde su Fuerza». |
| #068 Baphomet, #121 Tanin | reducir el coste descartando o por las cartas Botadas al jugarlas (residuo de `D.COSTE`). |
| #139 Rito del Bandido, #196 Manipular Destino | costes adicionales «este turno» / «hasta tu proximo turno» (residuo de `D.REST2` + `D.COSTE`). |
| #163 Nephilim Titanico | no evaluada a fondo: `desterrar` del fondo del Castillo oponente con cantidad calculada y las dos continuas de Titan. |
| #172 Garras de Demonio | coste de «mostrar un Arma de tu mano» con referencia a su coste. |
| #259 Golpe Solar | `jugar` con reduccion de coste. |
| #006/#050 Jofiel, #080 Armaros, #155 Yehadiel, #087 Abel, #101, #297, #261... | tienen ademas otra pieza de la oleada 3 (`D.TRIGMOV`, `D.HIST`, `D.FUERZA`, `D.CTORTAL`, `D.DANO`, `D.NOMBRAR`); ver `F4_oleada3_estado.md`. |

## 7. Pruebas

- Motor: `tests/test_cantidades_dinamicas.py` (32 pruebas). Cartas: `tests/test_cartas_oleada3_cant.py` (67 pruebas, `test_c<NNN>_<clausula>`). Ambas registradas en `tests/run_all.py`.
- **Roja** (contra una copia de HEAD sin los cambios): 20 de 27 pruebas del motor fallaban o daban error (formulas, `registro_pasos`, `ref` en cantidades, `hasta` / `repartir` dinamicos) y 45 de 54 de las cartas (parciales o sin programa). Despues se anadieron 5 pruebas de motor (descartar, rutas fuera de `mover`, `hasta` en barajar) y 13 de Chamuel.
- Fixtures corregidos por haber agotado cartas "sin programa": `test_modificadores_coste.carta` (Aliados de coste 5 en la Mano), `test_jugar_verbo.numero_de` (Arma de coste 2) y `test_programas.CARTAS_COMPLETAS`.
- `tools/auditar_partidas.py`: tope de acciones por partida de 1500 a 4000. Con las activadas nuevas 5 de 600 partidas (105, 125, 255, 535, 565) superaban 1500 acciones y se contaban como «no termino»; con tope 8000 acaban todas (turnos 46 a 103), sin bucles. La linea base (HEAD) tenia 0 hallazgos.
- Verificacion final: `python tests/run_all.py` **157/157 suites en 1768.9 s**; `test_costes.py` OK (219 aserciones); `test_criterios_provisionales_eventos` + `test_trazabilidad_criterios` 68 pruebas OK; `validar_matriz_integracion_avisos.py` y `--self-test` OK; `py_compile` OK; `auditar_partidas.py` sin hallazgos en 600 partidas; `generar_reimpresiones.py --check` OK (15); `metricas_catalogo.py --estricto` OK (150 con entrada, 57 completas).

## 8. DUDAS

1. **#119** «por cada Aliado puesto puedes Robar una carta»: se modela como `hasta` (de 0 al numero de Aliados); la lectura todo-o-nada tambien cumpliria «puedes». «Si lo haces» = se puso al menos una carta. DAR: Glosario «Hasta».
2. **#201** con 0 Aliados: se miran 0 cartas pero `barajar_resto` baraja igualmente el Castillo (comportamiento ya existente de «Baraja el resto»). Ademas, al no decir «En tu Vigilia», vale el momento por defecto (Vigilia propia y Guerra; ECL-004 Q4 / ECL-014).
3. **Fuerza de una carta fuera de juego** («tantas como su Fuerza» tras Subirla; #009/#027): `fuerza_carta` no se resuelve (0) en vez de usar la impresa; hace falta criterio (Glosario «Fuerza»: la Fuerza en juego es base mas modificadores).
4. **Objetivo no vigente en una cantidad** (#005): aporta 0 (CP-041 por analogia, «solo esa parte»); alternativa: usar el valor del Paso A. Ademas «una carta en juego» de #005 se trata como objetivo del Paso A (ECL-013 Q1 por analogia) y un Oro elegido vale coste 0 (E.COSTE0).
5. **#184**: «esa misma cantidad» = cartas realmente movidas, no el presupuesto elegido; la condicion «solo controlas Sacerdotes» (incluye al propio Saltigue) se comprueba al declarar el ETB y no se revalida al resolver.
6. **#142 / #189**: sin portador no hay cantidad (0); la Fuerza del portador incluye el +1 de la propia Arma (vista efectiva). «En tu Fase Final» = disparada `fase_final` propia opcional (patron #124).
7. **#153**: «cartas igual a su coste» usa el coste impreso de la carta ya en la Mano (fuera de juego no hay modificadores continuos).
8. El contador `controladas_filtro` pasa a leer el coste en juego (E.COSTE0); no cambia ninguna carta anterior (ninguna lo usaba) pero conviene revisarlo con el siguiente lote de D.COSTE.
9. Oro de prueba (`def_id` -1) rompe `solo_controlas_aliados` (ver §5): decidir si `tipo_efectivo` debe tolerarlo.
