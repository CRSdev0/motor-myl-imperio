# F4 oleada 3 / D.FUERZA: ganar y perder Fuerza por efecto (2026-10-31)

## 1. Alcance

- Verbo `modificar_fuerza` (y `marca_justos`) con duraciones `turno`, `proximo_turno` y `permanente`, objetivo del Paso A (`{"ref": clave}`) o UID, cantidad fija o D.CANT.
- Tope y bloqueo de E.MARCAJUSTOS (ECL-010, adoptado en [F4_adopciones](F4_adopciones.md)) canonizado como **CP-089**.
- Fragmento `datos/programas/oleada3_fuerza.json`: 6 diseños (#043, #057, #087, #173, #222, #236). Cinco completos y uno parcial (#087).
- Sin cambios en `CardDb` ni en los textos impresos ni en los `F*_adopciones.md`.

## 2. Contrato

| Tema | Regla |
|---|---|
| Parámetros | `modificar_fuerza`: `carta` (`{ref}` o UID), `n` (entero >= 0 o cantidad `{tipo: ...}`), `signo` (`gana` / `pierde`, defecto `gana`), `duracion` (`turno` defecto / `proximo_turno` / `permanente`). `n <= 0` no hace nada. |
| Duración por defecto | «Por el turno» (DAR 7.5: los efectos que modifican la Fuerza de los Aliados sin duración son siempre por el turno). |
| Dónde vive | Un `EfectoTemporal` de la copia (`cards.EFECTO_FUERZA`, `datos["delta"]` con signo). `Game.fuerza_efectiva` suma `fuerza_de_efectos(inst)` a base + `fuerza_mod` + auras. |
| Expiración | La infraestructura existente: `turno` en la Fase Final (`expirar_efectos_fin_turno`), `proximo_turno` al comienzo del turno de quien controla el efecto, `permanente` nunca. Se conserva al moverse dentro del juego y se purga al salir (`_renovar_identidad_copia`), igual que `fuerza_mod` se reinicia al subir a la Mano. Una conversión a no-Aliado deja los permanentes latentes (ECL-008 D5). |
| Quién puede ser objetivo | Aliado EN JUEGO (tipo efectivo), `puede_interactuar` y sin inmunidad (`puede_ser_afectado`: Mar de Azufre); cambiar la Fuerza es afectar e interactuar (Glosario). Cada carta se comprueba por separado (Anexo 2). Pasa por `prevenir` (`_VERBOS_AFECTAN_CARTA`). |
| Paso A | `modificar_fuerza` entra en `VERBOS_CON_REF_OBJETIVO`, en `Game._VERBOS_REF_HABILIDAD` (activadas, opciones y disparadas, incluidos `modos_declaracion`) y en la validación de Talismanes; `signo`, `duracion` y `n` se validan al cargar. El objetivo se revalida al resolver (CP-041). |
| Fuerza nunca negativa | `Game.fuerza_efectiva` devuelve `max(0, suma)`. Los modificadores se acumulan literalmente (Glosario «Fuerza»: base más modificadores positivos y negativos); solo la lectura se acota. El DAR no fija suelo: DUDA 1. |
| Consulta pura | `fuerza_efectiva` y `_inmunidad_ante_verbo(..., "modificar_fuerza")` no tocan estado, log ni RNG. |
| Marca de los Justos | `marca_justos` fija `GameState.marca_justos_turno = turno`. `modificar_fuerza` pasa por `_delta_con_marca`: ganancia → `min(2X, 4)`; cualquier otra modificación → bloqueada (`fuerza_bloqueada_marca_justos`). Las auras no cambian. Dos Marcas no se acumulan. **CP-089** (solo auditoría) cuando el resultado cambia. |
| Subir al azar | Complemento para #173: `subir(..., al_azar=True)` saca `n` cartas con `game.rng` de las candidatas (evento `subir_al_azar`); no se combina con `hasta` ni `seleccion`/`uids` (la cantidad de un «hasta» la elige antes `op: hasta`). |

## 3. Cartas

| Carta | Estado | Cláusulas (un test por cláusula) |
|---|---|---|
| #043 Espada del Juicio | completa | portador +2 de Fuerza; portador Imbloqueable; ETB: Desterrar tres del tope de un Castillo (propio u oponente) y Robar; «en tu Agrupación» (comienzo del turno propio) lo mismo; desde el Cementerio, Desterrarla: un Aliado gana o pierde 2 permanentemente |
| #057 Marca de los Justos | completa | Talismán que fija la Marca; ganancias duplicadas hasta 4; no puede modificar de otra forma; continuas intactas; dura el turno; desde el Cementerio, un Aliado gana 1 por el turno |
| #087 Abel | **parcial** | Indestructible (impresa); activada de Vigilia, una vez por turno, con dos modos (Héroes propios / Aliados del oponente). Falta «Convertir o Barajar Aliados Héroe que controles cuesta un Oro adicional» (residuo D.REST2 + D.COSTE: un coste adicional a esas acciones impuesto por una habilidad no tiene mecanismo) |
| #173 Altar del Juramento | completa | ETB: hasta dos Aliados ganan o pierden 2 permanentemente (modo); Desterrarlo: Subir del Cementerio hasta dos cartas al azar |
| #222 Udjat | completa | una vez por turno: dos Aliados ganan / pierden / uno gana y otro pierde 1 por el turno, o Barajar una carta de la Mano para Robar; Fase Final propia: Desterrar una carta del Cementerio para Desterrar hasta dos del Cementerio oponente |
| #236 Dulce Canasta | completa (extiende A1_buscar) | ETB buscar un Oro; una vez por turno, un Aliado gana o pierde 2 permanentemente; en la Reserva, los Aliados de coste 1 o menos no pueden ser Desterrados |

`#236` figuraba como parcial en `A1_buscar.json`; se completa con una `extension` en este fragmento (no se duplica el número) y el test `test_cartas_A1.py::DulceCanasta236::test_c236_entrada_del_catalogo` pasa a esperar `completo_carta: true` (cambio de contrato justificado: la carta se completó).

## 4. Criterios

- **CP-089** (nuevo): E.MARCAJUSTOS (ECL-010, adoptado provisionalmente por el director; confianza baja en la exclusión de las continuas). Ficha, matriz, plan de trazabilidad, registro de eventos, README, constantes del validador (146 filas, 128 enlaces) y columna CP del índice del Especialista actualizados. Aviso `solo_auditoria=True`, una vez por modificación cuyo resultado cambia, nunca desde consultas.
- Sin otro criterio nuevo canonizado: las demás lecturas dudosas se modelan de forma conservadora (§6).

## 5. Pruebas

- Motor: `tests/test_modificar_fuerza.py` (33): verbo, duraciones, expiración, salida del juego, Fuerza no negativa, consulta pura y Marca.
- Cartas: `tests/test_cartas_oleada3_fuerza.py` (57): un test por cláusula (`test_cNNN_*`) más el contrato de prevenir y de la referencia de un Talismán.
- Registradas en `tests/run_all.py`; `tests/test_programas.py::CARTAS_COMPLETAS` recoge #043, #057, #173, #222 y #236.
- **Roja** (escritas antes que el código): contra el código previo, 23 de las 33 pruebas del motor fallaban (`modificar_fuerza` y `marca_justos` no existían; 10 pasaban por ser comprobaciones negativas triviales); con el fragmento ausente, 47 de las 55 pruebas de cartas de ese momento fallaban (35 fallos + 12 errores).
- Cambio de contrato de un test existente: ver §3 (#236, `test_cartas_A1.py`).
- Fixtures que tomaban «la primera carta sin programa» y se rompieron al conectar el lote (riesgo ya anotado en `F4_oleada3_cant.md` §5), corregidos sin cambiar lo que prueban: `test_buscar_jugar_armas.definicion` (elegia #043 como primera Arma de coste >= 1; ahora salta las cartas con entrada de catalogo) y `test_ecl022._preparar_combate` (pedia 8 Totems de relleno y con #173 conectada solo quedan 7; usa Aliados de relleno).
- Verificacion final: `python tests/run_all.py` **161/161 suites en 1208.4 s** (la primera pasada dio 159/161 por esos dos fixtures; tras corregirlos se repitio completa); `test_costes.py` OK (235 aserciones); `test_criterios_provisionales_eventos` + `test_trazabilidad_criterios` 68 pruebas OK; `validar_matriz_integracion_avisos.py` y `--self-test` OK (146 filas, 128 enlaces); `py_compile` OK; `auditar_partidas.py` sin hallazgos; `generar_reimpresiones.py --check` OK; `metricas_catalogo.py --estricto` OK (159 con entrada, 66 completas).

## 6. DUDAS

1. **Suelo de la Fuerza.** El DAR (Glosario «Fuerza») dice que es la suma de base y modificadores, positivos o negativos, sin fijar un suelo. Se lee `max(0, suma)` y los modificadores se acumulan sin recortar (+X tras −X vuelve a la base). Alternativa: devolver el valor negativo, como hacían las auras antes (un Aliado de Fuerza 0 bajo Sariel valía −1). Cambia la lectura en ese caso límite (p. ej. un bloqueador con −1 frente a un atacante de Fuerza 0: con el suelo empatan; sin él, gana el atacante).
2. **Marca de los Justos y los «permanentes» ya aplicados.** La Marca solo actúa sobre cambios que se producen durante el turno en que se resuelve; no reescribe los anteriores. Y no toca las continuas (confianza baja de ECL-010).
3. **#043 «en tu Agrupación»** se modela como el comienzo del turno propio (`comienzo_turno`, tras agrupar, DAR 5.A.2), que no se dispara en el primer turno (ECL-012 Q5). «De un Castillo» se elige al resolver (propio u oponente), no en el Paso A.
4. **#087 «Héroes que controles o Aliados que controle tu oponente».** Se lee «o» como un modo elegido en el Paso A (no la suma de ambos). «Héroes» = Aliados de Raza Héroe (incluida Abel). Sin duración expresa, por el turno (DAR 7.5).
5. **#173 «ganan o pierden»**: un solo signo para todos los elegidos (contraste con el «y/o» de #222). «Hasta dos Aliados» se eligen en el Paso A (0 a 2). Segunda cláusula: «del Cementerio» = el propio (el texto dice «a tu mano»); «hasta dos cartas al azar» = se elige antes cuántas (0 a 2, Glosario «Hasta») y esas se sacan al azar.
6. **#222 «y/o»**: cada Aliado con su propio signo (ambos ganan, ambos pierden o uno y uno), siempre dos Aliados distintos: con un solo Aliado en juego no se ofrece la opción de Fuerza. «Hasta dos cartas» de la Fase Final se elige al resolver (`op: hasta`).
7. **#236 «Si está en tu Reserva»**: Reserva de Oro del controlador (no el Oro Pagado); la protección alcanza a los Aliados de ambos jugadores.
8. **Prevenir y Fuerza.** Cambiar la Fuerza se trata como «afectar» (Glosario) y por tanto lo cubre `prevenir` (`afectar_carta`) y la inmunidad (Mar de Azufre). No lo dice un dictamen; es la consecuencia directa del Glosario.
