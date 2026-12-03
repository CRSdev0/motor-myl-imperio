# F3 etapa 8B — ventana de evento para prevenir

Fecha: 2026-10-18. Criterio: ECL-009 D8, D8.1, D9.4 y su adopción (`F3_adopciones.md`, ECL-009 punto 1), ECL-016 (daño de combate en C4.c, disparadas en C4.d); CP-079 y CP-080. Continúa [F3_etapa_8](F3_etapa_8.md) (8A: prevenir efectos sobre cartas en el Paso D).

## Alcance implementado

### Ventana de evento de C4 (CP-079)

- `MarcoEvento{evento, controlador=atacante}` (`marcos.py`) en `Game.en_curso`. `TP.ASIGNACION_DANO` ya no aplica el daño directamente: `Game._abrir_ventana_dano_combate` abre, **entre C4.b y C4.c y antes de aplicar el daño**, una ventana con las reglas del Paso D (una respuesta por jugador, cada una con su propio Paso D). **Empieza el defensor** y sigue el atacante (orden `(rival(causante), causante)`).
- **Solo si alguien puede responder.** Se evalúa con consultas puras (`_previstas_evento`, `respuestas_legales`); si no hay nada que prevenir o nadie puede, el marco se cierra y la numeración `_marco_seq` se restituye: no hay elección, ni log, ni RNG, ni marco consumido. Vale también con `modo_ventana_respuesta="siempre"` (`_abrir_paso_d` trata `MarcoEvento` como `solo_si_hay_respuesta`). Huellas de referencia sin cambio.
- La continuación (`dano_combate_resolver`, op interno) aplica el daño con las prevenciones recogidas: `Game._asignar_dano(marco)`. Se respeta ECL-016: la destrucción de todos los combatientes y el daño al Castillo siguen siendo un único bloque en C4.c; el marco se cierra justo antes de despachar las disparadas de C4.d.
- Refactor sin cambio de comportamiento: la fase 1 de C4.1 (`_plan_dano_combate`) es ahora una función separada, reutilizable en modo puro (`registrar=False`). Con prevención, la fila del `plan_dano` añade `"prevenido": true` solo en los atacantes prevenidos.
- Eventos con objeto carta (ranura `accion_prevenible`, campo `evento`):
  - `dano_combate`: objetos = atacantes con daño > 0 al Castillo. Prevenir su daño elimina su aportación al daño total; **no** impide su destrucción por comparación de Fuerzas (ECL-009 D9.4, confianza media).
  - `salir_del_juego`: objetos = Aliados que la comparación de Fuerzas destruiría y podrían salir del juego (no Indestructibles). La destrucción de ese Aliado no ocurre (#268). El mismo evento se previene también frente a efectos con marco (destruir, desterrar o barajar que sacaría a la carta del juego), por `puede_ser_afectado(..., salida=True)` y `_prevencion_vigente_de(..., salida=True)`.
- `acciones_previstas` lista ahora, además de `afectar_carta`, una entrada `salir_del_juego` para esos pasos; el test de 8A que contaba una sola entrada se adaptó.

### Eventos sin objeto carta dentro de un marco (CP-080)

ECL-009 D8.1 sitúa estas acciones en el Paso D del marco del efecto que las contiene (no necesitan ventana propia; una acción de regla, como bajar el Oro de turno, no abre ventana):

- `oro_puesto_en_juego` (pasos `poner_en_oro_pagado`, y `buscar` con destino Oro Pagado), `mirar_mano` (`mirar` con `zona: mano, de: rival`) y `buscar`. `Game._eventos_de_paso` (pura).
- La respuesta declara `respuesta.evento` y el paso `{"v": "prevenir", "params": {"evento": ...}}` (sin `ref`). Solo se ofrece contra el efecto de un oponente con un paso previsto (nada tras un `Luego`; `puede_prevenir_marco`). `Prevencion(objeto_uid=None, evento)` en el marco respondido; el verbo revalida y, si falla, emite `prevencion_sin_efecto`.
- Al ejecutarse el Paso E del marco, `efectos._evento_prevenido` (en `_aplicar_paso`) omite el paso cubierto (el resto del efecto se resuelve, sin anulación ni devolución de costes) y gasta la prevención. Evento público `accion_prevenida` sin objeto y aviso `CP-080`.

## Cartas (`datos/programas/F3_prevenir.json`)

| Carta | Estado |
|---|---|
| #131 Lamec | **completa**: extensión con la activada desde la Mano o el Cementerio (pagar un Oro y Desterrarlo, `oro_puesto_en_juego`) + el ETB que ya había |
| #268 Jinete del Hambre | **parcial**: modo «prevenir que un Jinete salga del juego» (Desterrar una carta de la Mano; ranura `salir_del_juego` con filtro `jinete`) + Exhumar/Indestructible por `texto_flags` |
| #088 Matusalén | sin conectar (ver DUDAS) |
| #276 / #291 Colapso Global | sin conectar (ver DUDAS); los eventos `mirar_mano` y `buscar` están probados con fixtures |

## Pruebas

- `tests/test_prevenir_evento.py` (35, motor): ventana de C4 (sin respuesta no hay ventana ni cambia la numeración de marcos en ambos modos; orden defensor/atacante; prevenir un Aliado, hasta dos, con bloqueo; sin daño no hay ventana; ECL-016; pureza), `salir_del_juego` (combate, efectos con marco, tres verbos, efecto global, Indestructible, no-Jinete) y eventos sin objeto (Oro, mirar la Mano, buscar; efecto propio; Oro de turno por regla; no cruza de marco).
- `tests/test_cartas_F3_prevenir.py` (+17): `test_c131_*` (10) y `test_c268_*` (7).
- Adaptados: `tests/test_cartas_A3.py` (#131 ahora `completo_carta=True`), `tests/test_programas.py` (#131 en la lista de completas), `tests/test_prevenir.py` (`acciones_previstas` ahora devuelve también `salir_del_juego`). Suite registrada en `tests/run_all.py`.
- Roja primero: `test_prevenir_evento.py` se escribió contra el código previo (ImportError de `MarcoEvento`; con la clase vacía: 9 fallos y 12 errores sobre 32 pruebas). Los tests de carta se comprobaron en rojo retirando el fragmento JSON (4 fallos y 3 errores).
- Verificación final: ver sección Resultados.

## Resultados

- `python tests/run_all.py`: **147/147 suites en 1231,5 s (~20,5 min)**. Un primer `run_all` dio 146/147: `jugar_sin_coste` fallaba porque su fixture (`sin_tablas` y `sin_cartas_de_gobierno`) no retiraba a Lamec #131, que ahora responde al efecto de Tablas con una ventana legítima; se arregló el fixture (no el motor) y se repitió el `run_all` completo.
- `tests/test_costes.py` 194/194; `unittest` de criterios y trazabilidad OK; validador de la matriz (también `--self-test`) OK con 137 filas; `py_compile` OK; `tools/auditar_partidas.py` sin hallazgos; `generar_reimpresiones.py --check` OK.
- Huellas de referencia (`paso_d_referencia.json`, etc.) sin regenerar: no cambiaron.

## Pendiente de la etapa 8

Anular/cancelar como evento (#228), Talismanes con modos (#041, #280), jugada gratuita condicionada a la respuesta (#023, #059), prevenciones diferidas (#192), #136, #278/#295, predicción de disparadas con modos y de pasos elegidos en E; hueco de costes: Barajar un Arma que controles (#245).

## DUDAS (no decididas; conservador)

1. **Daño por Aliado o por total.** Se aplica lo adoptado en ECL-009 D9.4 (aportación por Aliado, sin impedir la destrucción). Si el Especialista prefiere «daño total», `dano_combate` cambiaría a un solo objeto. Un atacante bloqueado cuya Fuerza no supera la del bloqueador no aporta daño y no es objeto.
2. **Prioridad en la ventana.** Empieza el defensor (adoptado) y después el atacante, una respuesta por jugador y ventana; la respuesta de uno abre su propio Paso D, que puede responder el otro.
3. **#088 Matusalén sin conectar.** (a) Coste «Desterrar esta y otra carta de tu mano»: el motor no expresa un coste compuesto «la fuente + otra carta» (hueco de costes; con `n: 2` en la Mano no se obliga a incluir la propia fuente). (b) ETB «elige Barajar todos los Aliados oponentes de coste 1 o menos o Barajarlos al comienzo del siguiente turno»: efecto diferido sin infraestructura.
4. **#268.** «Si controlas otro Jinete, además tu oponente Descarta una carta»: ¿se refiere solo al modo Robar o a ambos modos? No se conecta el modo Robar ni la parte condicional. Tampoco la continua de cuatro Jinetes (límite de habilidades del oponente). Alcance de «un Jinete»: cualquier Jinete, propio o rival, y cualquier causa con marco o la comparación de Fuerzas; los costes no son prevenibles (D8.5).
5. **#276/#291 Colapso Global.** La primera cláusula («en respuesta a que tu oponente fuera a mirar tu mano o buscar cartas en un Castillo, puedes Desterrar una carta de tu mano para jugarlo sin pagar su coste») es un coste alternativo condicionado a la respuesta (ya anotado en ECL-009 punto 6); no está en `costes_alternativos.json`. Además, «busque cartas» sin zona en la segunda cláusula: se modela `buscar` en cualquier Castillo o zona (conservador por simplicidad).
6. **«Un Oro» con varios Oros** en un mismo paso (#131): la prevención omite el paso entero y se gasta con la primera acción cubierta. Con un solo Oro por paso, que es lo habitual, no hay diferencia.
7. **Modo `siempre`.** El contrato sugerido de ECL-009 proponía abrir siempre la ventana en C4 en ese modo; se siguió el encargo (si nadie puede prevenir, no se pide decisión y las huellas no cambian). Cambiarlo solo alteraría el número de decisiones vacías.

## ECL-024

Las DUDAS 4-7 quedan resueltas por [F3_ecl024](F3_ecl024.md) (#268 en ambos modos, Colapso Global, "un Oro", modo `siempre`).
