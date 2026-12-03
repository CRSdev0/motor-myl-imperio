# F4 lotes A1 (Buscar), A2 (Barajar) y A3 (Destruir/Desterrar): registro

Alcance: cláusulas (a) de `F4_inventario_catalogo.md` §4.3. Sin commits. No se tocó `myl/`, `run_all.py`, `test_programas.py` ni fragmentos ajenos (solo `extensiones`/`reemplaza` habrían sido necesarios, y no se usaron). Criterios aplicados: ECL-010/011/012 de `F4_adopciones.md` («un Cementerio», sin zona = en juego de ambos, un solo origen elegido en búsquedas con varios, orígenes públicos sin candidatas se podan, límite por defecto).

Fragmentos: `datos/programas/A1_buscar.json`, `A2_barajar.json`, `A3_destruir.json` (más 2 reimpresiones generadas: #049 y #054). Tests nuevos (no registrados en `run_all.py`): `tests/test_cartas_A1.py` (26), `test_cartas_A2.py` (4), `test_cartas_A3.py` (21).

**Ninguna carta pasa a `completo_carta: true`**: todas tienen otras cláusulas fuera de (a).

## Cartas conectadas (un test por cláusula, `test_cNNN_*`)

| Lote | Carta | Cláusula conectada |
|---|---|---|
| A1 | #236 Dulce Canasta | ETB buscar Oro en Castillo o Cementerio (un origen) |
| A1 | #239 Don de Belial | ETB buscar Oro en Castillo |
| A1 | #186 Carro Egipcio | ETB buscar no Talismán |
| A1 | #296 La Serpiente del Edén | ETB buscar no Talismán |
| A1 | #120 Raguel | ETB opcional buscar Aliado en Castillo o Cementerio |
| A1 | #204 Túnel de Madriguera | activada buscar Arma o Tótem |
| A1 | #142 Cadenas del Abismo | activada buscar Arma |
| A1 | #219 Directorium Inquisitorum | ETB opcional: buscar Oro (si no entró del Cementerio) / Robar 2 (si entró del Cementerio, por `fuente_entro_desde`) |
| A1 | #134 Azrael | 2.ª frase del ETB: buscar un Aliado en cada Castillo y ponerlo en el Cementerio |
| A2 | #032 Cain | ETB «Baraja hasta una carta de coste 2 o menos o Roba dos» |
| A3 | #237 Belial | ETB desterrar hasta una de coste ≤2 y Robar 1 |
| A3 | #131 Lamec | ETB opcional: cada jugador Destierra 2 de su mano |
| A3 | #011/#049 Leviathan | ETB desterrar hasta 2 no Oro y Robar 2 |
| A3 | #004/#054 Uriel | activada Baraja y/o Destierra hasta 3 de los Cementerios, Roba 1, Destierra 1 de la mano |
| A3 | #118 Furfur | ETB desterrar hasta una carta de un Cementerio |
| A3 | #133 Azazel | ETB desterrar el fondo del Castillo oponente |
| A3 | #033 Enoc | ETB destruir todos los Aliados o todos los Tótem + continua «tus Héroes son Indestructibles» (sin ella Enoc se destruiría) |

Ya estaban conectadas y no se duplican: #225, #016/#031, #188, #233, #115, #226, #249, #012/#069, #064 (primera activada), #013/#093 (solo coste).

## Roja
Con los tres fragmentos retirados (y reimpresiones regeneradas): `A1` 24/26 en rojo (5 fallos + 19 errores), `A2` 11/11, `A3` 24/25 (6 fallos + 18 errores) en aquella versión de los tests; hoy A2 tiene 4 tests. Con los fragmentos: 51/51 OK.

## Resultados de la verificación final
`test_cartas_A1/A2/A3`: OK. `tests/test_programas.py`: 0 fallos. `generar_reimpresiones.py --check`: OK. `tests/run_all.py`: 105/105. `metricas_catalogo.py --estricto`: OK.

## Retiradas por romper fixtures ajenos (borradores listos)
Los borradores están en `Documentacion/jugabilidad/F4_lotes_A1_A2_A3_borradores/` (fragmento + test, 7 tests en verde; instrucciones en la cabecera del test):
- **#003/#034 Rafael** (ETB «hasta una de coste ≤3 o Roba dos»): `tests/test_triggers.py` T3 toma «el primer Aliado de la mano» (sale #034) y exige que no tenga programa.
- **#113 Corona de la Bestia** (activada Robar + Barajar una de la mano): `tests/test_ventanas_turno.py` toma «el primer Oro sin programa»; al conectarse #113 pasa a ser #114, del que el rival tiene copia, y el disparo sale duplicado.
- Arreglo propuesto para ambos: añadir `and c.def_id not in g.habilidades` (o excluir las cartas del mazo del rival) en la selección de esos fixtures.
- **#064 El Abismo** (2.ª activada «Desterrar del tope una carta por cada Tótem y Robar 2», `por_cada`): probada en verde, pero con dos activadas la acción deja de ser `objetivo=None` y `tests/auditoria_mirar_cartas.py` (`Action.habilidad`) falla. Retirada; fragmento: `extensiones` de `0064` con `activadas` = la existente + `{"op":"por_cada","de":{"contar":"totem"},"entonces":[desterrar n=1 a=rival zonas=[tope_castillo]]}` + `robar 2`.

## Huecos del motor (agrupados)
1. **`resolucion_talisman` solo admite verbos sueltos**: sin `hasta`, `elegir_entre`, etc. Bloquea #273 Pecado Original («Baraja hasta dos que no sean Oro. Busca dos…») y cualquier Talismán con «hasta».
2. **`hasta` anidado en `elegir_entre`**: el parámetro `elige` de ambos colisiona (el `hasta` recibe la opción como cantidad y falla en silencio). Se codificó «hasta una» como dos opciones (una/ninguna) en #032. Arreglo: parámetro distinto para `hasta`.
3. **`barajar` en juego no tiene alcance «oponente»**: bloquea #124 Castiel, #258 Ciudad de los Césares, #187 Hacha Danesa, #259, #193.
4. **`desterrar` sin «un Cementerio» (`de="elegir"`) ni destierro en masa**: bloquea #092 Samael (hasta 2 de un Cementerio) y #300 Lucifer (todos los Aliados oponentes).
5. **Filtros con nombre que no existen** (`filtro_por_nombre`; la gramática dict solo vale para `subir`): `aliado_o_arma_o_oro` (#248 David), `aliado` + coste ≤3 (#144 Magog), `mismo_tipo_entre_ellas` + no Talismán (#102), «un Aliado y un Oro» (#205), nombre «Adán» (#271).
6. **`repartir` con cantidad dinámica** («tantas como Fuerza del portador»: #142 Fase Final, #161).
7. **Cantidad = cartas puestas por el efecto** («por cada Aliado puesto en tu Cementerio de esta forma»: #119).
8. **Disparadores sin soporte**: «Cuando sea Destruido» (`salida` no distingue la causa, #296) y «Si hace daño de combate» (#118).
9. **Sellos y Talismanes con resolución larga** (#061, #107, #169, #062, #140, #106, #037, #019/#038, #259, #193, #196, #199): sus otras frases no son (a); no se conectó ninguna a medias.
10. **Fixtures que dependen del conjunto de cartas sin programa** (`test_triggers` T3, `test_ventanas_turno`): cada carta conectada puede romperlos (ver arriba).
11. **`oro_de_prueba` (def_id −1)** hace fallar en silencio los verbos que recorren la mesa con filtro (desterrar/destruir/barajar en juego, `KeyError: -1`). En los tests de A3/A2 se paga con Oros reales en la Reserva.

## Dudas para el director
1. **#134 Azrael**: «Busca un Aliado en cada Castillo y ponlo en el Cementerio» se conectó como dos búsquedas (propio, luego rival), cada carta al Cementerio de su dueño. Es una lectura; la primera frase del ETB no está conectada.
2. **#159 Jafet** no se conectó: «puedes Barajar y/o Desterrar hasta cinco… y Robar tres» no aclara si el «puedes» cubre también el Robar.
3. **#118 Furfur**: «hasta una carta de un Cementerio» se conectó con `a="ambos"` (candidatas de ambos Cementerios); con n=1 la regla de ECL-011 P1 es trivial.
4. **#237 Belial / #011 Leviathan**: «cartas de coste 2 o menos» sin zona incluye Oros en juego (coste 0, E.COSTE0) y las propias cartas del controlador, incluida la fuente (ECL-012 Q1).
5. **#033 Enoc**: se conectó su continua de Héroes indestructibles para que su propio ETB no lo destruya; sus otras cláusulas (reducción de coste, robar o doble daño) siguen sin conectar.
6. **Asmodeus #013/#093**: la activada «Destierra hasta dos del fondo de un Castillo» no se intentó (Q9 pendiente y «Una vez en tu turno» vs Vigilia propia por defecto).
7. **#219**: la rama «desde el Cementerio» se prueba con un Aliado de prueba que pone el Oro en el Oro Pagado; la cláusula «puedes ponerlo en juego desde tu Cementerio» no está conectada.
