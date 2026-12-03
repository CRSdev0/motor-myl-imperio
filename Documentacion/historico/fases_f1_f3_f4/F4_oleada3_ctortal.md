# F4 oleada 3 / D.CTORTAL: constructores en la resolucion de un Talisman (2026-11-02)

## 1. Alcance

- Extiende `Game._validar_resolucion_talisman` para que `resolucion_talisman.programa` admita constructores con ranuras del Paso A, reutilizando los que ya existen para habilidades (`efectos._aplicar_paso`), y los cierres que faltaban alrededor: rama `si_no`, condicion `resultado_paso`, reparto en el Paso A, modos con rango y con condicion (E.RAZAS) y verbos masivos.
- Fragmento nuevo `datos/programas/oleada3_ctortal.json` (#194, #242, #100 y #099) y una carta completada donde ya tenia entrada (#232 en `F3_convertir.json`). #024/#060 sigue parcial (`oleada3_kwtemp.json`, extension de A10).
- **Entrega parcial y en verde**: 5 de las 16 cartas del diseno completas (#232, #194, #242, #100, #099). El resto depende de piezas que no existen o de dudas de reglas (§5). Sin cambios en CardDb ni en textos impresos; sin tocar `F*_adopciones.md`, `TRASPASO_ARQUITECTO.md` ni `especialista_claude/`. **Sin CP nuevo** (§6): CP-100 sigue reservado para Estirpe Maldita.

## 2. Contrato

| Pieza | Donde | Que hace |
|---|---|---|
| Constructores en el programa de un Talisman | `Game._validar_constructores_talisman`, `Game._hojas_programa` | Admite `secuencia`, `si` (+ `si_no`), `hasta` (`{op, n, v, params}`), `por_cada`, `repartir` y `registro_pasos`, anidados hasta 8 niveles. Valida la FORMA en carga y en el Paso A (antes de cobrar); los verbos hoja pasan por la misma validacion de siempre, y un `ref` en cualquier rama cuenta como uso de su ranura. Las consultas siguen puras. |
| `elegir_entre` | mismo sitio | **Se rechaza** con un mensaje que remite a `modos_declaracion`: en un Talisman la eleccion es del Paso A (CP-081) y el constructor elegiria en el Paso E. |
| `si_no` | `efectos._aplicar_paso` (op `si`) | Rama «si no / de lo contrario». Constructor comun: tambien en activadas y disparadas (#232). |
| Condicion `resultado_paso` | `condiciones.py` | `{clave, medida: cartas|coste, cmp, n}` sobre lo movido por un paso rodeado de `registro_pasos`. Falla cerrada sin carta movida (ECL-010 E.JUGAR2: «si no se desterro nada, ninguna rama»; se anida un `si` de existencia). |
| Condiciones `turno_propio` y `todas` | `condiciones.py` | «Si es tu turno y no has puesto Oros». |
| `por_cada` con cantidad | `efectos._aplicar_paso` | `de: {cantidad: {tipo: ...}}` acepta cualquier cantidad D.CANT (p. ej. `conteo_distintos`). |
| Reparto en el Paso A | ranura `presupuesto: {grupo, max}` + `{op: repartir, n, verbos}` | «Baraja y/o Destierra hasta N»: dos ranuras de Cementerio (`minimo` 0, `distinta_de`) que comparten un unico maximo; el Paso A pregunta la primera y limita la segunda a lo que queda; `_validar_capturas_declaradas` lo comprueba. En el Paso E `repartir` se ejecuta como `secuencia` de `barajar` y `desterrar` sobre lo ya elegido. Corrige el desvio O1 de ECL-027 para Talismanes. |
| `elige` como rango | `_rango_elige`, `_fusionar_modos`, `_combos_modos_talisman` | `elige: {min, max}` ofrece todos los subconjuntos de esos tamanos (ids `a+b`, orden impreso). El entero sigue siendo exacto. |
| `condicion` por modo | idem | E.RAZAS (ECL-010): un modo solo se ofrece si su condicion se cumple en el Paso A (`controlas_al_menos` con `raza`, la raza va en slug: `bestia`, `dragon`...). Sin ningun modo aplicable la carta no se puede jugar. |
| Masivos | `efectos.modificar_fuerza`, `conceder_keyword`, `quitar_keyword` | `todas: true` (+ `de`, `filtro`): el conjunto (Aliados en juego) se fija al resolver el paso, sin elegir. Filtro nuevo `aliado_coste_1_o_menos`. |
| `perder_habilidad` con ref | validador | Admite `duracion` / `copias` / `y_no_sale_del_juego` tambien en Talismanes. |
| Refs anidadas | `Game._resolver_talisman_jugado` | Usa `enriquecer_refs_objetivo` (recursivo) en vez de anotar solo el nivel superior. |

## 3. Cartas

| Carta | Estado | Clausulas |
|---|---|---|
| #232 Mano de Destruccion | **completa** | dos modos en el Paso A (convertir un Oro oponente; o una carta de coste 4 o menos pierde su habilidad y es Desterrada); activada del Cementerio (Desterrarlo, buscar un Oro; Oro Pagado si es tu turno y no pusiste Oros, si no a la mano: `si` + `si_no`) |
| #194 Fantasma del Puente | **completa** | reparto hasta 4 + Robar 2; activada de Vigilia desde el Cementerio (Barajarlo); Escudo de Dano del motor («dejas de Botar cartas») |
| #242 Hijo Mortal | **completa** | Exhumar (impresa); se eligen uno o dos de tres modos en el Paso A |
| #100 Legion Celestial | **completa** | E.RAZAS: Eterno (Oro para Totems), Faerie (hasta dos Aliados pierden 3 de Fuerza permanentemente), Sacerdote (reparto hasta 6 y Robar 1) |
| #099 Legion Demoniaca | **completa** | E.RAZAS: Bestia (Furia e Indestructible por el turno a tus Aliados de coste 1 o menos), Dragon (Oro para Aliados de coste 3+), Sombra (buscar tres de distinto nombre en el Castillo oponente y Desterrarlas) |
| #024 / #060 Estirpe Maldita | parcial | ver §5 |

## 4. Pruebas

- Motor: `tests/test_ctortal.py` (40): validacion de constructores (forma, ref en ramas, profundidad, `elegir_entre` rechazado, rechazo previo al cobro), ejecucion (`si`/`si_no`, `resultado_paso` con existencia anidada, `hasta` anidado, `por_cada` con cantidad, pureza de la consulta), reparto en el Paso A y modos con rango y condicion.
- Cartas: `tests/test_cartas_oleada3_ctortal.py` (32): un test por clausula.
- **Roja** (antes de implementar): 27 de las 40 pruebas de motor fallaban (constructores, `si_no`, `resultado_paso`, presupuesto, rango); de las 32 de cartas, 26 fallaban (sin entrada de catalogo) y el resto tras anadir los fragmentos solo por fixtures.
- Cambios de contrato en tests existentes: `test_cartas_F3_convertir.py` (#232 pasa a completa; los tests de su primer modo usan Oro virtual porque el Oro de prueba, `def_id` -1, no tiene definicion para el filtro de coste del segundo modo), `test_programas.py::CARTAS_COMPLETAS` (+5).
- Registro en `tests/run_all.py`: `ctortal` y `cartas_oleada3_ctortal`.
- Regresion hallada y corregida: `Game._hojas_programa` descartaba los pasos `op` desconocidos (`destruir_en`, de Mammon #069) y el umbral del 0 % los daba por sin efecto; ahora cuentan como parte con efecto, como antes.

## 5. Cartas que NO se completan

| Carta | Motivo |
|---|---|
| #019 / #038 El Gran Descenso | El filtro de coste de la carta jugada depende del resultado del Destierro (Paso E) pero la rama Cementerio es objetivo del Paso A (CP-068/069): hace falta declarar dos ranuras `jugable` (coste 1 y coste 2) mas la rama Mano, con la eleccion de origen en el Paso A. Diseno pendiente. |
| #042 Septimo Sello | «en cartas del mismo tipo» (DUDA 4), contar «otro Sello jugado este turno» (D.HIST por nombre) y «Roba dos o el oponente Bota dos por cada...». |
| #096 Expulsar el Mal | «ponerlo en la mano o Destierro de su dueno» por cada Castillo: `buscar` con destino elegido por carta (DUDA 5). |
| #098 Clamor de los Justos | «Los Talismanes cuestan un Oro adicional por el turno» a ambos jugadores (D.REST2 + D.COSTE); Caballero y Guerrero estan hechos con lo nuevo (Oro para Armas/Caballeros de coste 2+; `modificar_fuerza todas`). |
| #101 Juicio de Metatron | «tantas cartas como coste o Fuerza tenga esa carta» (DUDA 6). |
| #105 Conocimiento Prohibido | Jugar un Talisman dentro de la resolucion de otro (jugada anidada de un Talisman encontrado, uno gratis y el otro Desterrado). |
| #135 Despertar de Behemot | «No puedes jugar cartas ni utilizar habilidades por el resto del turno» (restriccion del jugador, D.REST2). Los dos modos son expresables. |
| #166 Canto de los Serafin | Anular + «si es un Aliado, ponerlo en juego bajo tu control como Aliado sin habilidad» (entrada convertida) y «no recibir dano este turno» (D.DANO). |
| #198 Ragnarok | «Cada jugador muestra... hasta mostrar dos Aliados de coste 2 o menos, pone uno al azar en su mano, juega el otro» por jugador: Mostrar para los dos jugadores con destinos distintos y azar. |
| #199 Voces de Hielo | Un modo es respuesta (Anula un Totem) y otro no (Destruye): `modos_declaracion` exige modos todos de respuesta o todos «elige N». Mas la activada con Subir pagando un Oro. |
| #269 Jinete de la Muerte | Aliado con `si` en una activada con `ref` en la rama «si no» (`_ranuras_de_habilidad` lo rechaza) y «las cartas que no sean Jinete ni Oro pierden su habilidad y son Destruidas» (silencio masivo). |
| #024 / #060 Estirpe Maldita | Falta entrar en juego desde el tope de un Castillo convirtiendo la carta en un Aliado de Fuerza 2 sin habilidad (cualquier tipo, conservando el coste impreso). El resto de piezas existe (§2). CP-100 sin abrir. |

## 6. Criterios

Ninguna lectura exige un CP nuevo: el reparto en el Paso A es ECL-011 P1 / ECL-027 O1; los modos y su eleccion en A, CP-081; E.RAZAS, ECL-010; «si no se desterro nada, ninguna rama», E.JUGAR2; «oro virtual» y demas, sin cambios. Siguiente CP libre: CP-100 (reservado para Estirpe Maldita), luego CP-102.

## 7. DUDAS

1. **#242 «elige hasta dos efectos»**: se toma el minimo en 1 (con el umbral del 0 % de ECL-007 un Talisman sin efecto elegido no se puede declarar de todos modos).
2. **#099 Bestia, «Tus Aliados de coste 1 o menos»**: el conjunto se fija al resolver el modo (como E.MATUSALEN), con el coste en juego (`pasa_filtro_coste`).
3. **#232 activada**: «Si es tu turno y no has puesto Oros» se evalua al resolver la busqueda, tras pagar el coste (el Talisman ya esta en el Destierro). «No has puesto Oros» = ninguna entrada de un Oro este turno (ECL-012 Q9(e)).
4. **#042**: «en cartas del mismo tipo» ¿el mismo tipo que el Oro, o un tipo elegido?
5. **#096**: ¿«en la mano o Destierro de su dueno» se elige por carta al declarar o al encontrarla?
6. **#101**: «como coste o Fuerza tenga esa carta»: ¿coste para no Aliados y Fuerza para Aliados, o el mayor?
7. **`elegir_entre` en Talismanes** se resuelve con `modos_declaracion`; si el director prefiere un constructor que elija en el Paso E hay que decidirlo (CP-081 dice A).
8. **Reparto elegido carta a carta**: `barajar` se ejecuta una carta cada vez (cada una se revela y baraja su Castillo), no en bloque como el `repartir` del Paso E; el resultado de reglas es el mismo, el RNG distinto.

## 8. Verificacion final

### 8.1 Suites

- `tests/test_ctortal.py`: **40** pruebas de motor.
- `tests/test_cartas_oleada3_ctortal.py`: **32** pruebas de carta (una por clausula).
- `python tests/run_all.py`: **173/173 suites** en 1831,1 s, incluidas 640.000 operaciones de fuzz y 2.500 partidas de regresion.
- `tests/test_costes.py`: **235 aserciones, 0 fallos**.
- `tests/test_criterios_provisionales_eventos.py` + `tests/test_trazabilidad_criterios.py`: **68 pruebas OK**.
- Validador documental **y `--self-test`**: OK (33 escenarios TR, 150 enlaces locales, resumenes concordantes).
- `tests/test_paso_d.py`: **73/73** (huellas `paso_d_referencia.json` sin cambios).
- `tests/test_robustez_f1.py`: **4/4** (incluida la regresion nueva del §8.2).
- `python tools/auditar_partidas.py`: **sin hallazgos** (600 partidas, 218 s).
- `python tools/generar_reimpresiones.py --check`: OK (19 reimpresiones al dia).
- `py_compile` de los modulos tocados: OK.

### 8.2 Hallazgo de la verificacion, corregido: R19 y la jugada reducida anulada

La primera pasada completa del §8.1 dio **172/173**: rojo en `robustez_f1`
(semilla 10, modo `solo_si_hay_respuesta`).

- **Sintoma.** `[R19] el coste pagado debe ser el coste impreso | turno 13 tick 1115 | pagado=2 impreso=3`.
- **Secuencia real** (indices del `EventLog`): 1096-1100 P0 declara y paga #048 Angel Gabriel con la reduccion de Miguel (coste B1 = 2); 1101 aviso `CP-088`; 1102-1111 P1 responde con Vision de Enoc y la Anula, y su propio `carta_jugada` (1111) consume el permiso de un solo uso que R19 usaba para aceptar el coste reducido; 1113 `jugada_anulada`; 1114 cierre de la jugada anulada, ya sin permiso.
- **El motor hacia lo correcto:** cobro 2 (reducido), conto la jugada y no devolvio el coste. El defecto era de la herramienta: la heuristica posicional de R19 no sobrevive a que haya otra jugada en medio. El aviso `CP-088` no identifica la carta, asi que el auditor no podia correlacionarlos.
- **Arreglo (no cambia ninguna regla; solo traza y herramienta):**
  - `MarcoJugada.reduccion_efecto` (`myl/engine/marcos.py`), fijado en `_abrir_marco_jugada` desde `reduccion_coste is not None`;
  - `carta_jugada` declara `reduccion_efecto: True` tanto en la jugada que se resuelve como en la anulada (`myl/engine/game.py`);
  - R19 acepta el coste menor cuando el propio evento lo declara (`tools/auditar_partidas.py`); el aviso `CP-088` se sigue emitiendo igual y no se debilita ningun otro control: una jugada sin reduccion declarada sigue disparando R19;
  - prueba de regresion `test_reduccion_anulada_no_es_bug_de_cobro` en `tests/test_robustez_f1.py`, **roja antes** del arreglo (0,75 s) y verde despues.
- **Evidencia del evento corregido:** `{'carta': 48, 'nombre': 'Angel Gabriel', 'coste': 2, 'anulada': True, 'reduccion_efecto': True}`.
- **Huellas:** `test_paso_d` 73/73 sin regenerar `paso_d_referencia.json`; ninguna partida de las 100 huellas juega una carta con reduccion de efecto.

### 8.3 Alcance

5 de las 16 cartas del diseno quedan completas (#232, #194, #242, #100, #099). Las otras 11 siguen abiertas por piezas que no existen o por dudas declaradas en §5; #024/#060 conserva CP-100 reservado. No se tocaron `CardDb`, textos impresos, `F*_adopciones.md`, `TRASPASO_ARQUITECTO.md` ni `especialista_claude/`. Sin CP nuevo.
