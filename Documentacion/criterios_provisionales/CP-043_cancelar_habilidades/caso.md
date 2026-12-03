# CP-043 — Cancelar: solo activadas y disparadas; fuentes en juego salvo indicación; coste pagado y uso consumido; Paso D propio por disparada (F1 etapas 6 y 6b / ECL-006 Q11 y Q12)

Versión documental: **2026-10-06**. Procedencia: Especialista Claude ([ECL-006](../especialista_claude/ECL-006_objetivos_cancelar_disparadas.md), Q11 y Q12); adopción provisional del director por delegación del usuario (2026-10-06, [F1_adopciones.md](../../jugabilidad/F1_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: media-alta (alta en qué es cancelable, en coste pagado y uso consumido y en que cada disparada tiene su Paso D; media-alta en que un Talismán se anula y no se cancela y en la ventana por habilidad; baja en el alcance de «cancela una habilidad» sin mención de zona).

## Escenario

Un jugador utiliza una habilidad activada (por ejemplo la de #202 Xanadú o la de #265 Incensario Seráfico) o se dispara una habilidad (ETB, «cuando ataca»...). En el Paso D de esa habilidad su rival (o el propio controlador) responde con un Talismán o una habilidad de modo `respuesta` con categoría `cancelar` (por ejemplo #195 Invocar Anfibios, «Cancela la habilidad de una carta dentro o fuera del juego»). Pruebas con fixtures inyectados en `game.habilidades` sobre definiciones reales, sin ampliar el catálogo.

## DAR literal citado

- Glosario, «Cancelar» (`08_glosario.md:73-84`): las habilidades Disparadas o Activadas pueden ser canceladas; la habilidad no se resuelve; los costes pagados no se recuperan y la habilidad se considera utilizada; la cancelación no afecta a la carta fuente sino al efecto.
- 7.3 (`07_habilidades.md:45-65`), pasos A–E, incluido el Paso D, aplicado a «la habilidad de una carta» sin distinguir activadas de disparadas; 7.4 (`:66-77`), declaración y orden de las disparadas simultáneas; 7.2: las continuas no admiten respuesta (`:33-34`).
- Glosario, «Afectar» (`:14-15`): sin zonas expresas, el alcance es solo cartas en juego. `03_tipos_de_carta.md:18-19`: los Talismanes no son habilidades sino efectos de un instante (se anulan, no se cancelan).
- Anexo 2 «Secuencia de habilidades disparadas» (`:572-586`). Citas completas y razonamiento: ECL-006, Q11 y Q12. El DAR no define el alcance de «cancela una habilidad» sin mención de zona ni una ventana común para un bloque de 7.4; son interpretaciones.

## Decisión adoptada

1. **Qué se cancela (Q11).** Solo habilidades activadas y disparadas, sea cual sea la zona de su fuente cuando el texto que cancela la cubre. El efecto de resolución de un Talismán no se cancela (se anula): `cancelar` nunca toma un `MarcoJugada` como candidato.
2. **Alcance de zonas.** Sin indicación, `cancelar` solo alcanza habilidades cuya fuente está en juego (`zonas_fuente: "en_juego"`, por defecto); #195 declara `zonas_fuente: "cualquiera"` (incluye Mano, Castillo, Cementerio, Destierro y un ETB cuya fuente ya salió del juego).
3. **Consecuencias.** En el Paso E de la habilidad cancelada no se ejecuta su programa; el coste queda pagado y no se devuelve; el uso por turno queda consumido (CP-001: el uso se compromete al iniciar el Paso A y no se devuelve por una cancelación); la fuente no se toca; si la habilidad admite más usos ese turno, puede volver a usarse. Evento público `habilidad_cancelada`.
4. **Inmunidad (ECL-005 Q13).** «No puede ser cancelada» impresa o dada por la instrucción que utiliza la habilidad queda fijada desde el Paso A (`inmunidades_fijadas`); la continua de otra fuente (`restricciones[{prohibe: "ser_cancelado"}]`) se evalúa en cada momento. Se comprueba al declarar (la respuesta no se ofrece) y al resolver (si falla, `cancelacion_fallida`; la respuesta se resuelve sin efecto, sus costes se pierden y su uso queda consumido).
5. **Ámbito (ECL-004 Q1).** Solo la habilidad del marco más interior, el que abrió la ventana. La categoría `cancelar` solo se ofrece en el Paso D de un `MarcoHabilidad` cancelable; nunca en Vigilia, en Guerra fuera del Paso D ni frente a un Talismán.
6. **Paso D propio por disparada (Q12).** Cada disparada utilizada recorre su propio A–E: revalidación CP-001 → Paso A (marca de uso) → Paso B (`pagar_coste_disparador`) → Paso C → Paso D (ventana) → Paso E. Una ventana por habilidad, en el orden de resolución de la declaración colectiva (CP-001/CP-026: bloque del activo, luego el del oponente). La declaración del bloque APNAP no abre ninguna ventana, las tareas descartadas antes de su Paso A no tienen ventana ni consumen uso y las continuas no tienen ventana.
7. **B5.** `_disparar` no avanza al siguiente disparador de una carta mientras el anterior deja una elección o ventana pendiente; el resto viaja en la continuación.

## Contrato técnico

- Ranura `habilidad_en_curso` en `resolucion_talisman.objetivos_declaracion` (`clave`, `clase`, `de`, `filtro`, `zonas_fuente`; `n=1`, `minimo=1`; exige `respuesta.categoria == "cancelar"`); la usa solo el verbo `cancelar` con `{"ref": clave}`. `Game._candidatas_habilidad_en_curso` y `Game.puede_cancelar_marco` (puras), `Game._inmunidad_continua("ser_cancelado")`, `Game.objetivo_vigente` (revalida marco en curso, no cancelado y ranura).
- Verbo `efectos.cancelar(carta=UID | implícito)`; sin `carta` cancela la habilidad a la que responde la fuente (activadas con `respuesta: {"categoria": "cancelar"}`).
- `MarcoHabilidad`: `cancelada`, `cancelada_por`, `tipo` (`activada` | `disparada`), `inmunidades_fijadas`, `responde_a`.
- Paso D de disparadas: `Game._programa_de_disparada` inyecta `paso_d_disparada` (tras `pagar_coste_disparador` o, sin coste, tras el Paso A) y `disparada_fin` con `efectos.programa_con_paso_d`; `disparada_paso_e` omite el programa si la disparada fue cancelada. Solo se inyecta si puede abrirse alguna ventana (modo `siempre` o alguna carta con modo de respuesta en la partida): en el resto de partidas el programa no cambia.
- `categorias_respuesta_aplicables` incluye `cancelar` por defecto.

## Emisor y audiencia

`efectos._marcar_habilidad_cancelada`, una vez por aplicación efectiva (cada cancelación que marca la habilidad). Escenario `CANCELAR-HABILIDAD-COSTE-PAGADO-USO-CONSUMIDO-PASO-D-PROPIO`; `destinatarios=()`, `solo_auditoria=True`, `jugador_aplicacion` = controlador de la respuesta. Nada oculto se infiere (la habilidad en curso es pública); el aviso solo documenta la interpretación. No se emite en consultas, en rechazos previos al pago ni cuando la revalidación falla (`cancelacion_fallida`). El Paso D de las disparadas sin cancelación no emite aviso propio: es un contrato de ventana, no una decisión con alternativa.

## Pruebas

`tests/test_cancelar.py` (41): ETB y activadas canceladas (coste, uso, fuente, programa), Talismán y habilidad no cancelable, inmunidad impresa, de la declaración y continua (ganada entre D y E, perdida antes de declarar, de la propia fuente), alcance de zonas (`en_juego` frente a `cualquiera`, fuente que sale tras declarar), filtros de ranura, activadas de respuesta, verbo directo, validación de fixtures, pureza, CP-043 una vez y solo auditoría, auditor sin hallazgos, P0/P1 y ambos modos de ventana. `tests/test_paso_d_disparadas.py` (16): secuencia A–E por disparada, coste ya pagado y uso marcado en la ventana, dos disparadas, bloque simultáneo, bloque de ambos jugadores, tarea descartada, B5 (elección y ventana), modo por defecto y pureza. `tests/test_robustez_f1.py`: 100 partidas completas por modo con Talismanes, anular, cancelar, activadas y disparadas con respuestas.

## Fuera de alcance (no decidido)

Alcance de «cancela una habilidad» sin mención de zona (Rafael, Huitzilin, Lanza Argenta, Abadón; confianza baja), `bloquear_reuso_turno` de #207 Huitzilin, «Si es cancelada» de cartas concretas, cancelaciones que cancelan una habilidad ya cancelada simultáneamente, y cualquier carta real de cancelación (F4).
