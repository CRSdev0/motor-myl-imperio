# F3 etapa 8C-3 — huecos de cobertura de prevenir (#245, #102, Subir con objetivo, modos)

Fecha: 2026-10-23. Aplica reglas YA adoptadas (ECL-009 D8/D9 y Q16, ECL-019b, ECL-024, CP-041, CP-078/CP-079); **no crea CP** (rango CP-088/CP-089 sin usar). Continúa [F3_etapa_8C2](F3_etapa_8C2.md). Cierra los puntos 6, 7 y 8 de «Pendiente, con diseño» de [F3_etapa_8](F3_etapa_8.md).

## Alcance implementado

1. **Coste Barajar «de tu mano o que controles»** (`Coste.o_en_juego`, declarable como `"o_en_juego": true` en el coste de una activada/disparada). Solo con `accion == "barajar"`, sin `fuente` ni `zona`, booleano estricto. Candidatas = Mano + cartas del pagador en las cinco zonas en juego que pueden salir del juego, con el mismo filtro; consulta pura = pago; validación antes de cobrar; mismo normalizador de `seleccion` (UID `int`, sin duplicados, sin azar); las cartas `jugandose` quedan fuera; un Arma equipada se desanexa y el Castillo de su dueño se baraja (ruta ya existente del autocoste). La revelación pública por filtro solo se aplica a cartas que salen de la Mano.
2. **Subir con objetivo del Paso A**: `{"v": "subir", "params": {"carta": {"ref": clave}}}` en `resolucion_talisman` y en activadas/disparadas. Ranura con zonas en juego y/o `cementerio` (otras se rechazan al declarar). Revalidación en E (CP-041: misma copia/zona, filtro, interactuable, `Game._estado_subir`), prevención vigente (`afectar_carta` y `salir_del_juego`) y `acciones_previstas` prevé ambos eventos para cartas en juego (no para las del Cementerio).
3. **Predicción de disparadas con `modos_declaracion`** (#032 Cain): `Game._pasos_previstos` sustituye el `modo_declarado` por los pasos del modo elegido en el Paso A (sus objetivos ya están en `marco.objetivos`). Los pasos con elección en el Paso E (Q16.2) siguen sin preverse.
4. **Cartas**: #245 Custodios pasa a **completa**; #102 Dos de cada uno queda **conectada y completa** (fragmento nuevo `datos/programas/F3_prevenir_8c3.json`; filtro nuevo `no_talisman_mismo_tipo_entre_ellas`, sin ruta rápida `_relacion_buscar` porque la exclusión del Talismán exige la exploración genérica).

## Cartas

| Carta | Estado |
|---|---|
| #245 Custodios | **completa**: ETB (ya probado), Furia e Imbloqueable (palabras clave) y activada «Barajar un Arma que controles o de tu mano» (una opción con `o_en_juego`; el límite de una vez por turno es el de toda activada) |
| #102 Dos de cada uno | **completa**: busca dos cartas del mismo tipo que no sea Talismán en tu Castillo; activada desde la Mano (pagar 1 Oro y Desterrarla) que previene «hasta dos» (mínimo 1, ECL-009 Q16.4) cartas de coste 1 o menos |

## Pruebas

`tests/test_prevenir_8c3.py` (38: costes `o_en_juego`, Subir con objetivo, predicción de modos) y `tests/test_cartas_F3_prevenir_8c3.py` (22: `test_c245_*`, `test_c102_*`). Añadidos a `tests/test_costes.py` los casos `o_en_juego` (consulta pura, rechazos sin mutación con UID inválidos/duplicados/ajena/no Arma/`jugandose`, N=0 con selección). Adaptados: `tests/test_programas.py` (#245 y #102 completas), `tests/test_cartas_F3_jugar.py` (entrada de #245) y el docstring de `tests/test_cartas_F3_prevenir.py`. Registradas en `tests/run_all.py`.

**Roja primero** (medida contra un `git archive HEAD` con las pruebas y los fragmentos nuevos): `test_prevenir_8c3` 29 de 38 en rojo (1 fallo, 28 errores) y `test_cartas_F3_prevenir_8c3` 7 de 22 en rojo (2 fallos, 5 errores); el resto comprueba pureza, ausencia de oferta o comportamiento ya existente.

## Resultados

Ver el reporte final de la sesión (run_all, test_costes, unittest de criterios, validador y `--self-test`, py_compile, auditor, reimpresiones y métricas). Huellas de referencia sin regenerar.

## DUDAS (conservador aplicado)

1. **#245 «que controles»**: se toman las cinco zonas en juego del pagador (como Subir/Destruir) y se excluyen las cartas con «no puede salir del juego». Como coste no se consulta inmunidad (igual que el autocoste de la fuente). DAR: Glosario, Barajar (08:36-42) y 7.1.
2. **#245 Arma controlada pero de otro dueño**: se baraja en el Castillo de su dueño (regla general de Barajar), no en el del pagador.
3. **#102 estado antiguo del código**: el docstring de `filtros.mismo_tipo_entre_ellas` describe una lectura previa («de un mismo tipo» calificando a las cartas protegidas). El texto impreso del catálogo no lo dice; la parte de prevención se conectó sin ese filtro («hasta dos cartas de coste 1 o menos»). Si el Especialista confirma otra cosa, bastaría añadir `mismo_tipo_entre_ellas` a la ranura.
4. **#102 «Busca dos cartas»**: la búsqueda en el Castillo (zona privada) permite fallar y, con el protocolo acumulativo de `elegir_cartas`, confirmar con una sola carta; no se fuerza «exactamente dos» más allá de las reglas de búsqueda ya vigentes (ECL-007).
5. **#102 ranura `de: cualquiera`**: protege cartas de cualquier controlador (como #128), con `origen: oponente` respecto de quien previene.
6. **Subir con objetivo en el Cementerio**: legal como verbo (Subir admite Cementerio), pero no ofrece prevención (la carta no está en juego).
7. **Modos**: solo se prevén disparadas; los pasos dentro de `elegir_entre` o con elección en E siguen sin preverse (Q16.2). Los Talismanes con modos (8C-1) no cambian.
