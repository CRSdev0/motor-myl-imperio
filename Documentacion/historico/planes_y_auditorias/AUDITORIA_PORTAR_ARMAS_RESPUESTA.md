# Auditoría del motor: portar Armas e interacciones complejas

**Fecha:** 2026-11-07. **Alcance:** 60 casos del archivo `AUDITORIA_PORTAR_ARMAS_MYL.md`.
**Modo:** diagnóstico. **No se modificó código ni pruebas del repositorio.** Las sondas
viven fuera del repo (`%TEMP%/opencode/auditoria_armas_probes.py`) y solo inyectan
fixtures en memoria.

## A. Resumen ejecutivo

| Estado | Casos |
|---|---:|
| IMPLEMENTADO Y PROBADO | **34** |
| IMPLEMENTADO SIN PRUEBA | **7** |
| FALLA COMPROBADA | **4** |
| NO SOPORTADO | **12** |
| INDETERMINADO POR REGLAS | **3** |
| **Total** | **60** |

### Cinco riesgos más graves

1. **La jugada ordinaria no permite elegir un Aliado oponente como portador.**
   La regla confirmada por el usuario/jueces dice que A puede jugar un Arma en su
   Vigilia y hacer que la porte un Aliado de B. El motor, por defecto, solo ofrece
   Aliados controlados por A; la excepción existe únicamente para el texto de
   Zadquiel (#007/#048). Es la corrección prioritaria.
2. **El control del Arma se transfiere al controlador del portador.** Al entrar,
   `arma.controller = portador.controller` (`game.py:20071-20078`). Si A juega su
   Arma sobre un Aliado de B, el Arma pasa a estar controlada por B: B activa sus
   habilidades, B recibe sus auras y B resuelve sus disparadas. Falta confirmar si
   eso es lo que se pretende; el texto confirmado solo habla de *portar*, no de
   *controlar*.
3. **No hay condiciones genéricas de portador.** `_validar_portador_arma` solo
   comprueba tipo Aliado, control, línea, una Arma por Aliado y la prohibición
   `no_portar_arma`. No hay campo para «Fuerza X», «coste Y», «raza Z» ni
   revalidación si la característica cambia después.
4. **No hay soporte de dos Armas por Aliado ni de condiciones de protección de
   Armas.** `portador.armas` es una lista, pero la validación rechaza cualquier
   segunda Arma. Tampoco existe «no puede ser afectado por Armas» ni una aura que
   proteja a otra Arma.
5. **La simultaneidad se modela por la ruta elegida, no por la redacción.**
   `destruir_varias`/`desterrar_varias` evalúan la protección antes del lote
   (el portador Indestructible sobrevive y el Arma cae); dos pasos secuenciales
   destruyen primero el Arma y después al portador. El motor puede expresar ambas,
   pero la asignación depende de cómo se escriba el programa. Quedan sin prueba
   directa el orden ETB/continua, las disparadas de salida y las disparadas ya
   pendientes.

### Genérico vs particular

- **Genérico:** carga de Armas, validación de tipo/control/línea, anexión, arrastre
  por cambio de zona, dueño vs controlador, auras `portador`, disparadas de ataque,
  destrucción/desterrado simultáneo, protección contra pérdida de habilidad.
- **Particular:** el alcance de portador (`propios` por defecto; `fuente_y_oponentes`
  solo para Zadquiel), la regla de una Arma por Aliado, las condiciones de portador
  y la ausencia de «no puede ganar habilidades».

## B. Matriz de 60 casos

Convención de evidencia: **S** = sonda `auditoria_armas_probes.py` (temp);
**T1** = `tests/test_buscar_jugar_armas.py` 29/29; **T2** =
`tests/test_arrastre_armas.py` 35/0; **T3** = `tests/test_nombrar.py` 26/26;
**T4** = `tests/test_espada_divina.py` 8/8; **T5** =
`tests/test_control_ganar.py` 58/58; **T6** =
`tests/test_armadura_celestial.py` 12/12; **T7** =
`tests/test_auditoria_habilidades.py` 16/16; **T8** =
`tests/test_cartas_oleada1_continuas.py` 49/49.

| Nº | Estado | Resultado observado del motor | Evidencia (archivo, función y prueba) | Regla respaldada / duda | Acción recomendada |
|---:|---|---|---|---|---|
| 1 | FALLA COMPROBADA | La jugada ordinaria no ofrece al Aliado rival: 0 acciones `JUGAR_CARTA`; aplicarla lanza `GameError` «debe ser un Aliado que controle el jugador (o el rival, si el texto lo autoriza)». | S; `game.py:14335` `_validar_portador_arma`, `game.py:18824` (`portadores != "propios"` exige efecto), `game.py:19109`. | Regla confirmada: **sí** se puede. El motor la incumple salvo texto especial. | Corregir el alcance ordinario y añadir pruebas parametrizadas. |
| 2 | FALLA COMPROBADA | El texto «un Aliado» no relaja el alcance; el defecto sigue siendo solo Aliados propios. | S (mismo caso); `_validar_portador_arma` no lee el texto. | El texto sin «que controles» debería admitir rival; hoy no. | Igual que 1: alcance por texto o por regla general. |
| 3 | IMPLEMENTADO Y PROBADO | Un Aliado rival se rechaza aunque se juegue sin coste: la validación es independiente del pago. | T1 `test_aliado_atacante_rival_no_es_portador_controlado`; `_validar_portador_arma` no consulta el coste. | «Un Aliado que controles» = solo controlador. | Ninguna para el texto actual; añadir prueba con `sin_coste`. |
| 4 | FALLA COMPROBADA | Un «juega un Arma sin pagar su coste» genérico usa `portadores="propios"`; no puede elegir rival. Solo Zadquiel declara `fuente_y_oponentes`. | `efectos.py:11183` (`portadores` por defecto `"propios"`), `game.py:18824`; T3 `test_c007_activa_puede_poner_el_arma_sobre_un_aliado_oponente`. | El efecto genérico no debería cambiar el alcance salvo que el texto lo diga; el caso 1 ya falla. | Decidir si el alcance general debe ser «cualquier Aliado»; si sí, corregir en `_jugar_carta`/efectos. |
| 5 | FALLA COMPROBADA | Se puede autorizar jugar en el turno rival por `momentos_jugar`/respuesta, pero el portador rival sigue sin ofrecerse. | `game.py:18824`, `_validar_portador_arma`; S (caso 1). | La autorización temporal no amplía el portador. | Probar el permiso temporal y corregir el alcance. |
| 6 | NO SOPORTADO | No existe «no puede ser afectado por Armas». `_validar_portador_arma` solo conoce `no_portar_arma`; `alcanza_aura` no consulta `puede_ser_afectado`. | `game.py:14274-14303`; búsqueda sin resultados de inmunidad a Armas. | La legalidad de portar y la aplicación de efectos son hoy la misma puerta. | Añadir una inmunidad general por fuente/tipo y decidir si permite portar sin efectos. |
| 7 | IMPLEMENTADO Y PROBADO | El Arma se equipa; el silencio al portador se omite si hay protección; el Arma sigue portada. | T7 `test_arma_que_silencia_al_portador_es_bloqueada_y_sigue_portada`; T7 `test_prioridad_continua_no_depende_del_orden`. | Protección A > silencio A; Arma no se destruye por un efecto no aplicable. | Ninguna. |
| 8 | NO SOPORTADO | No hay campo de condición de portador por Fuerza/coste/raza/condición; no se revalida después de equipar. | `_validar_portador_arma` (solo tipo/control/línea/una Arma/`no_portar_arma`). | El texto de una futura Arma no tiene primitiva para expresarlo. | Añadir `requisitos_portador` declarativos y revalidación al cambiar características. |
| 9 | IMPLEMENTADO Y PROBADO | Al jugar A su Arma sobre un Aliado de B (vía Zadquiel), el Arma conserva `owner=A` y toma `controller=B` (controlador del portador). | T3 `test_c007_activa_puede_poner_el_arma_sobre_un_aliado_oponente`; S: `owner 0`, `controller 1`, portador `controller 1`. | Comportamiento observado; **duda**: ¿debe A conservar el control? El texto confirmado no lo fija. | Confirmar la semántica de control antes de expansiones. |
| 10 | IMPLEMENTADO Y PROBADO | Portar no dispara «ganar control»: 0 eventos `control_cambiado`; el controlador se fija al entrar. | S (0 eventos); `st.mover(... controlador=portador.controller)`; no pasa por `ganar_control`. | Portar ≠ ganar control. | Ninguna; conservar la distinción. |
| 11 | IMPLEMENTADO Y PROBADO | Con el Arma controlada por B, B recibe la activación y puede pagar; A (dueño) no la recibe. | S: 1 activación ofrecida a B, 0 a A; `puede_activar_habilidad` usa `inst.controller`. | El uso sigue al controlador, no al dueño. | Confirmar si es lo deseado; si A debe controlar, corregir 9. |
| 12 | IMPLEMENTADO Y PROBADO | «Tu oponente Bota» usa al rival del controlador del Arma: con Arma de A controlada por B, Bota A. | S: castillo A 5→2, castillo B 5→4; mano B +1. | El beneficiario es el controlador de la fuente. | Ninguna si el control del Arma es el del portador; si no, revisar. |
| 13 | IMPLEMENTADO Y PROBADO | «Tus Aliados ganan 1» beneficia a los Aliados del controlador del Arma (B), no a los del dueño A. | S: Aliado de A fuerza 2 (sin cambio); Aliado de B fuerza 3 (base 2). | Misma duda de control que 9. | Confirmar el alcance esperado. |
| 14 | IMPLEMENTADO Y PROBADO | La disparada «cuando el portador ataque» es controlada por B; B roba y A Bota. | S: elección `espada_divina_modo` jugador 1; mano B +1; castillo A −3. | La fuente de la disparada es el Arma y su controlador. | Ninguna si el control es el correcto. |
| 15 | IMPLEMENTADO Y PROBADO | «En tu Vigilia» se evalúa con el controlador del Arma: B puede activar en la Vigilia de B; A no. | S (caso 11: activación ofrecida a B en Vigilia de B; 0 a A). | «Tu» = controlador de la fuente. | Confirmar 9. |
| 16 | IMPLEMENTADO Y PROBADO | Al cambiar el controlador del Aliado, las Armas lo siguen y cambian de controlador. | T5 `test_las_armas_siguen_al_portador`; `game.py:3843-3891`. | El Arma acompaña al portador. | Ninguna. |
| 17 | IMPLEMENTADO Y PROBADO | Abu Simbel («no pueden ganar el control de cartas ajenas») no impide jugar el Arma sobre el Aliado rival: no es un evento de ganar control. | S: con Abu, el Arma entra en el portador rival; `controller=1`. | Portar ≠ ganar control. | Ninguna; conservar. |
| 18 | IMPLEMENTADO SIN PRUEBA | El ETB de Abu devuelve cada carta a su dueño; no hay prueba directa de qué pasa con un Arma de A sobre un Aliado de B. | `game.py:3769` `ganar_control`; T5 `test_c224_*`; no hay caso Arma+portador rival. | Debería devolver Aliado y Arma a sus dueños; falta fijarlo. | Añadir prueba específica. |
| 19 | IMPLEMENTADO Y PROBADO | Un Aliado con Arma no admite una segunda: `_validar_portador_arma` lanza «ya porta». | T1 `test_aliado_atacante_con_arma_ya_portada_no_es_legal`; `game.py:14396`. | Una Arma por Aliado. | Ninguna mientras no exista «portar dos». |
| 20 | NO SOPORTADO | No hay capacidad «puede portar dos Armas»; el validador rechaza la segunda. | `game.py:14396-14400`; `CardInst.armas` es lista, pero la regla es fija. | Futuro. | Añadir capacidad declarativa y revalidación. |
| 21 | NO SOPORTADO | No hay forma de tener dos Armas y perder la capacidad; no existe selección de cuál sale. | Misma evidencia que 20. | Futuro. | Diseñar junto con 20/22. |
| 22 | NO SOPORTADO | Arma 1 no puede conceder «portar dos Armas»; Arma 2 no se admite. | Misma evidencia. | Futuro. | Diseñar junto con 20/21. |
| 23 | IMPLEMENTADO SIN PRUEBA | «No puede portar Armas» se aplica en la jugada ordinaria (T1). La ruta `poner_en_juego` usa el mismo validador, pero no hay prueba específica. | T1 `test_aliado_atacante_con_prohibicion_de_portar_no_es_legal`; `efectos.py:13953/14076/14550`. | La prohibición debe valer para jugar y poner. | Añadir prueba por la ruta de efecto. |
| 24 | NO SOPORTADO | No hay revalidación por cambio de Fuerza/condición; el Arma permanece. El cambio de tipo sí se detecta (caso 45). | `_validar_portador_arma`; S caso 45 para conversión. | Futuro. | Añadir condiciones y revalidación. |
| 25 | IMPLEMENTADO Y PROBADO | Indestructible del portador impide «Destruye un Aliado». | S `puede_destruir(portador)=False`; T6/T8. | Indestructible es protección. | Ninguna. |
| 26 | IMPLEMENTADO Y PROBADO | «Destruye un Arma» puede destruir el Arma aunque el portador sea Indestructible; la protección no se propaga. | S: `puede_destruir(arma)=True`, `destruir(arma)=True`, portador sigue. | La protección es de la carta, no de la asociación. | Ninguna. |
| 27 | IMPLEMENTADO Y PROBADO | Al salir el Arma que otorgaba Indestructible, el portador deja de serlo inmediatamente. | S: tras `destruir(arma)`, `es_indestructible(portador)=False` y `puede_destruir=True`. | Auras derivadas. | Ninguna. |
| 28 | IMPLEMENTADO Y PROBADO | Indesterrable impide Desterrar; el portador sobrevive al destierro masivo y el Arma cae. | S caso 36; T6. | Indesterrable es protección. | Ninguna. |
| 29 | IMPLEMENTADO Y PROBADO | La protección contra perder habilidad bloquea el silencio del Arma y el Arma sigue portada. | T7 `test_arma_que_silencia_al_portador...`; T7 prioridad. | Protección > silencio. | Ninguna. |
| 30 | IMPLEMENTADO Y PROBADO | Si el silencio del Arma existe primero y luego aparece la protección, las habilidades vuelven mientras la protección esté activa. | T7 `test_prioridad_continua_no_depende_del_orden`. | Recálculo derivado. | Ninguna. |
| 31 | IMPLEMENTADO Y PROBADO | Si la protección cesa y el Arma sigue, el silencio vuelve sin recrear el efecto. | T7 mismo test. | Recálculo derivado. | Ninguna. |
| 32 | IMPLEMENTADO Y PROBADO | «No puede utilizar habilidades» no marca `silenciada`; la pérdida de habilidad sí. | T7 `test_restriccion_de_uso_no_es_perdida_de_habilidad`; T1/T5 #127. | B ≠ A. | Ninguna. |
| 33 | IMPLEMENTADO SIN PRUEBA | Si el Arma que otorga Indestructible pierde su habilidad, su aura deja de presentarse; no hay prueba directa con Arma. | `continuas.auras_de` omite fuentes silenciadas; T7. | La fuente silenciada no otorga. | Añadir prueba con Arma. |
| 34 | IMPLEMENTADO SIN PRUEBA | Si el Aliado pierde su habilidad por un Arma, sus keywords impresas (Indestructible) dejan de contar; no hay prueba directa con Arma. | `continuas.silenciada` + `keywords_efectivas`; T7. | Pérdida de habilidad = sin caja de texto. | Añadir prueba con Arma. |
| 35 | IMPLEMENTADO Y PROBADO | «Destruye todas las cartas no Oro»: el portador Indestructible sobrevive y el Arma va al Cementerio, en ambos órdenes del lote. | S: `destruir_varias([portador, arma])` y `[arma, portador]` → solo cae el Arma; portador en Línea. | La protección se evalúa antes del lote. | Confirmar que la simultaneidad oficial es esta. |
| 36 | IMPLEMENTADO Y PROBADO | «Destierra todas las cartas no Oro»: el portador Indesterrable sobrevive y el Arma va al Destierro, en ambos órdenes. | S: `desterrar_varias` → portador en Línea, Arma en Destierro. | Igual que 35. | Confirmar simultaneidad. |
| 37 | IMPLEMENTADO Y PROBADO | «Destruye el Arma y luego al portador»: al salir el Arma se pierde Indestructible y la segunda destrucción alcanza al portador. | S secuencial: ambos al Cementerio. | Pasos secuenciales. | Ninguna. |
| 38 | IMPLEMENTADO Y PROBADO | «Destruye Aliado y Arma» en un solo lote protege al portador y destruye el Arma; «y luego» usa dos pasos y destruye ambos. | S: `destruir_varias` vs dos `destruir`. | La redacción («y» vs «y luego») decide la ruta. | Documentar la elección de programa. |
| 39 | IMPLEMENTADO SIN PRUEBA | Si el Arma sale y su disparada de salida destruye al portador, el aura de Indestructible ya no está; falta prueba directa del orden. | `state.mover`/`disparar_salida`; no hay test específico. | La protección debe caer antes de la disparada. | Añadir prueba con Arma sintética. |
| 40 | NO SOPORTADO | No hay aura/protección de una Arma sobre otra; `alcanza_aura` no tiene ámbito de Armas. | `continuas.alcanza_aura`; no hay `ambito` de Armas. | Futuro. | Añadir ámbito de Armas si el texto lo exige. |
| 41 | IMPLEMENTADO Y PROBADO | Aliado destruido en combate: el Arma va a la misma zona que el portador, en el Cementerio de su dueño. | T2 A1 (35/0). | Regla de arrastre. | Ninguna. |
| 42 | IMPLEMENTADO Y PROBADO | Aliado Desterrado: el Arma va al Destierro de su dueño. | T2 A2. | Regla de arrastre. | Ninguna. |
| 43 | IMPLEMENTADO Y PROBADO | Aliado a la mano: el Arma va a la mano de su dueño. | T2 A4. | Regla de arrastre. | Ninguna. |
| 44 | IMPLEMENTADO Y PROBADO | Aliado barajado al Castillo: el Arma va al Castillo de su dueño. | T2 A3. | Regla de arrastre. | Ninguna. |
| 45 | IMPLEMENTADO Y PROBADO | Portador convertido en Oro: se desanexa el Arma y va al Cementerio; el portador queda como Oro sin habilidad. | S: `armas=[]`, Arma en Cementerio, `controller=None`. | El tipo deja de ser válido; falta confirmar si el Arma debe destruirse o quedarse. | Confirmar la regla de conversión. |
| 46 | IMPLEMENTADO SIN PRUEBA | Arma Indestructible y portador fuera: el arrastre normal la mueve; no hay prueba con Indestructible. | T2 (arrastre normal); no hay test con Arma indestructible. | Indestructible no impide el arrastre por regla. | Añadir prueba. |
| 47 | IMPLEMENTADO Y PROBADO | El destino usa el dueño del Arma, no el del portador. | T2 A5. | Dueño manda en el arrastre. | Ninguna. |
| 48 | INDETERMINADO POR REGLAS | Arma con ETB «destruye al portador» y continua «el portador gana Indestructible»: no hay prueba del orden continuo/ETB. | `_registrar_y_disparar_etb` vs `auras_de`; no hay test. | La regla de timestamps/continua puede variar. | Añadir prueba y fijar el orden. |
| 49 | IMPLEMENTADO Y PROBADO | Disparada «cuando el portador ataque» con portador rival: la controla el controlador del Arma; B roba y A Bota. | S caso 12/14; T4. | Igual que 12/14. | Confirmar control (9). |
| 50 | INDETERMINADO POR REGLAS | Si el Arma silencia al portador, no hay prueba de si se cancelan disparadas ya pendientes. | `triggers` captura al evento; `continuas` no documenta el caso. | La regla de disparadas pendientes vs silencio no está fijada. | Añadir prueba dirigida y decisión. |
| 51 | IMPLEMENTADO SIN PRUEBA | «Cuando esta Arma sea destruida, Roba dos»: no hay prueba directa de quién roba con portador rival. | `triggers`/`ganar_control`; no hay test específico. | Debería robar el controlador del Arma. | Añadir prueba. |
| 52 | IMPLEMENTADO Y PROBADO | Si el rival anula el Arma al jugarla, no entra, no se porta y no otorga efectos. | `test_anular` 65/65, `test_cancelar` 41/41; T1. | La anulación precede a la entrada. | Ninguna. |
| 53 | IMPLEMENTADO Y PROBADO | Jugar un Arma sin coste por efecto resuelve entrada, portador y disparadas; conserva requisitos. | T1 completo (29/29), incluidos `buscar_jugar_arma`. | La exención de coste no relaja el portador. | Ninguna, salvo el alcance rival (1/4). |
| 54 | INDETERMINADO POR REGLAS | Si el Arma perdió su habilidad antes de salir, no hay prueba de si su disparada de salida se resuelve. | `continuas.silenciada` + `triggers`; no hay test. | La regla de la disparada de una fuente silenciada no está fijada. | Añadir prueba y decisión. |
| 55 | NO SOPORTADO | No hay «no puede ser afectado por Armas»; una inmunidad general (`puede_ser_afectado`) no se consulta en `alcanza_aura`. | `alcanza_aura` no llama `puede_ser_afectado`; no hay primitiva de inmunidad a Armas. | La protección general de efectos no cubre auras de Armas. | Añadir inmunidad por fuente/tipo y aplicarla a auras. |
| 56 | IMPLEMENTADO Y PROBADO | Los efectos del Arma se clasifican por el controlador de la fuente: aura y disparada usan `inst.controller`, no el dueño. | S casos 12/13/14; `Aura.jugador` y `disparar`. | Mismo criterio que 9. | Confirmar 9. |
| 57 | NO SOPORTADO | No hay restricción separada «las Armas no cambian de controlador»; `ganar_control` cambia el Arma directamente. | `game.py:3884-3891`; `prohibe_ganar_control` se consulta para la carta, no para el Arma. | Futuro. | Añadir control separado si el texto lo exige. |
| 58 | NO SOPORTADO | «El portador no puede salir del juego» + retirada simultánea de Arma y portador no tiene tratamiento simultáneo específico. | `puede_salir_del_juego`/`mover`; no hay ruta simultánea. | La redacción puede exigir una regla especial. | Aclarar y probar. |
| 59 | NO SOPORTADO | No existe «el portador no puede ganar habilidades». | Búsqueda sin resultados. | Futuro. | Añadir primitiva general. |
| 60 | NO SOPORTADO | No hay evaluación conjunta «no puede perder» + «no puede ganar»; solo existe la pérdida A y la conversión C. | `continuas`/`efectos`; no hay «no puede ganar». | Futuro. | Diseñar con 59. |

## C. Diagnóstico técnico

1. **Seleccionar portador al jugar un Arma.** `_jugar_carta`
   (`game.py:18749`) valida el tipo y llama a `_portadores_legales_arma`
   (`game.py:14405`), que usa `_validar_portador_arma` (`game.py:14335`). El
   defecto es `portadores="propios"`; solo un efecto con
   `autorizado_por_efecto=True` puede pedir `fuente_y_oponentes`
   (`game.py:18824`). Zadquiel #007/#048 es el único texto que lo usa.
   La elección de portador ocurre antes del pago; si hay varias candidatas se
   abre `jugar_arma_portador:N`.
2. **Registrar dueño/controlador.** `CardInst.owner` se fija al crear la copia.
   Al entrar un Arma, `controlador_entrada = portador.controller`
   (`game.py:20071-20078`) y `st.mover(..., controlador=...)` fija
   `arma.controller`. El dueño no cambia. Portar no genera `control_cambiado`
   (sonda 10). El vínculo es `portador.armas.append(arma.uid)`.
3. **Resolver habilidades con portador oponente.** Las auras usan
   `Aura.jugador = inst.jugador_de_juego` (controlador de la fuente) y
   `alcanza_aura` decide el objetivo; las disparadas usan el controlador de la
   fuente. La sonda 13 confirma que el aura de un Arma controlada por B buffa a
   los Aliados de B; la sonda 12/14 confirma que B roba y A Bota. El dueño A no
   recibe ni activa.
4. **Recalcular protecciones.** `continuas._estado_silencio_calc` y
   `_protegidas` son derivados; `_paso_continuo` recalcula por fuente y
   `_protegidas` reúne continuas `no_pierde_habilidad` y restricciones
   `prohibe: perder_habilidad`. `silenciada` y `perder_habilidad` respetan la
   protección. T7 cubre protección en juego, fuera del juego, prioridad y
   fuente silenciada. Un Arma silenciada no otorga su aura (T7/probe).
5. **Resolver efectos simultáneos.** `destruir_varias`/`desterrar_varias`
   evalúan protección antes del lote: el portador Indestructible/Indesterrable
   sobrevive y el Arma cae (sonda 35/36). Dos pasos secuenciales (`destruir
   Arma` y luego `destruir portador`) destruyen ambos (sonda 37). El motor puede
   expresar las dos redacciones; la elección es del programa, no del texto.
6. **Limpiar vínculos al salir el portador.** `state.mover`
   (`state.py:1105+`) y `_renovar_identidad_copia` desanexan las Armas y las
   envían a la zona equivalente del **dueño** del Arma. `test_arrastre_armas`
   cubre Cementerio, Destierro, Mano y Castillo (35/0). La conversión del
   portador a Oro desanexa el Arma y la manda al Cementerio (sonda 45).

## D. Plan de pruebas y correcciones

### Prioridad 1 — regla confirmada (casos 1, 2, 4, 5, 9–15)

1. Decidir el alcance ordinario: ¿todo Arma puede elegir cualquier Aliado
   (propio o rival), o solo los textos que lo digan? La aclaración del usuario
   dice que **sí** para la jugada ordinaria. Si se confirma, cambiar el defecto
   de `portadores` a un alcance que incluya rivales y actualizar
   `_portadores_legales_arma`/`_validar_portador_arma`.
2. Añadir pruebas parametrizadas para:
   - jugar pagando coste sobre Aliado rival;
   - jugar sin coste por efecto sobre Aliado rival;
   - jugar en el turno rival con autorización temporal;
   - control del Arma, activación, aura y disparada con portador rival.
3. Confirmar la semántica de control (caso 9). Hoy `arma.controller =
   portador.controller`; si A debe conservar el control, cambiar
   `controlador_entrada` y revisar `puede_activar_habilidad`, auras y
   disparadas.

### Prioridad 2 — condiciones y límites (8, 19–24, 40)

- Añadir un campo declarativo `requisitos_portador` (Fuerza, coste, raza,
  condición) y revalidación al cambiar características.
- Añadir una capacidad `puede_portar_dos_armas` y resolver qué Arma sale al
  perderla.
- Añadir ámbito de Armas si una futura carta protege a otra Arma.

### Prioridad 3 — protección avanzada (6, 55, 57–60)

- Definir «no puede ser afectado por Armas» y aplicarlo tanto a la legalidad de
  portar como a las auras.
- Añadir «no puede ganar habilidades» y la evaluación separada de ganar/perder.
- Definir el control separado de Armas cuando el portador cambia de controlador.

### Prioridad 4 — timing (39, 48, 50, 51, 54)

- Probar el orden ETB vs continua (Indestructible).
- Probar disparadas de salida de un Arma silenciada.
- Probar disparadas ya pendientes cuando el Arma silencia al portador.
- Probar «cuando esta Arma sea destruida» con portador rival.

### Fixtures

Usar declaraciones sintéticas en pruebas (como ya hace la suite de auditoría),
nunca cartas nuevas en `datos/programas/`. Las pruebas deben ser parametrizadas
por dueño/controlador, zona, fuente de silencio y orden de resolución.

## E. Cierre

El motor tiene una base sólida y genérica para portar Armas, arrastre por zona,
dueño vs controlador, auras de portador, destrucción/desterrado simultáneo y
protección contra pérdida de habilidad. **No está listo para expansiones sin
tocar el alcance de portador**: la regla confirmada de jugar un Arma sobre un
Aliado oponente no se cumple en la jugada ordinaria, y el control del Arma se
transfiere al portador, lo que afecta a activaciones, auras y disparadas.

No se implementó ninguna corrección: este documento es el diagnóstico solicitado.
Quedo a la espera de autorización para corregir, empezando por los casos 1, 2, 4,
5 y 9–15.

## Apéndice: salida de sondas y suites

Sonda: `%TEMP%/opencode/auditoria_armas_probes.py` (fuera del repositorio).

```text
CASO 1/2: jugada ordinaria de un Arma sobre un Aliado oponente
acciones JUGAR_CARTA para el Arma: 0
objetivos ofrecidos: []
accion exacta con rival: False
aplicar sobre rival: ERROR GameError el portador 110 debe ser un Aliado que
controle el jugador (o el rival, si el texto lo autoriza) en una Línea de
Defensa o Ataque

CASO 9/10: Zadquiel juega un Arma sobre un Aliado oponente
candidatos de portador: [101, 103] zadquiel 101 enemigo 103
arma owner/controller/zona: 0 1 LINEA_APOYO
portador owner/controller: 1 1
arma en armas del portador: True
eventos control_cambiado: 0

CASO 11: activación del Arma cuando la porta un Aliado rival
Arma owner/controller: 0 1 portador controller: 1
activaciones ofrecidas a B (controlador): 1
activaciones ofrecidas a A (dueño): 0

CASO 13: aura 'Tus Aliados ganan 1' con Arma de A y portador B
Arma owner/controller: 0 1 portador controller: 1
fuerza Aliado de A: 2 (base 2)
fuerza Aliado de B: 3 (base 2)

CASO 12/14: disparada 'cuando el portador ataque' con Arma de A y portador B
antes mano A/B: 0 0 castillo A/B: 5 5
elección disparada: espada_divina_modo jugador 1 opciones ('carta', 'totems')
después mano A/B: 0 1 castillo A/B: 2 4
eventos robar/botar: [('robar', None, 1)]

CASO 17: Abu Simbel y jugar un Arma sobre Aliado oponente
candidatos con Abu: [101, 103]
resultado con Abu: arma en portador rival True controller 1

CASO 26/27: Indestructible del portador no protege al Arma
portador indestructible: True
puede destruir portador: False
puede destruir Arma: True
destruir Arma: True
tras salir Arma: indestructible portador False puede destruir portador True

CASO 35/37/38: destrucción simultánea o secuencial
simultaneo ('portador', 'arma'): resultado [110] | portador LINEA_DEFENSA arma CEMENTERIO
simultaneo ('arma', 'portador'): resultado [110] | portador LINEA_DEFENSA arma CEMENTERIO
secuencial ('arma', 'portador'): arma True portador True | portador CEMENTERIO arma CEMENTERIO

CASO 36: Indesterrable y 'Destierra todas las cartas no Oro'
desterrar simultaneo ('portador', 'arma'): [110] | portador LINEA_DEFENSA arma DESTIERRO
desterrar simultaneo ('arma', 'portador'): [110] | portador LINEA_DEFENSA arma DESTIERRO

CASO 45: el portador se convierte en Oro con un Arma anexada
convertir: [109] tipo CardType.ORO zona RESERVA_ORO
armas del portador: [] zona del Arma: CEMENTERIO controller None
definición efectiva del portador sin habilidad: ''
```

Suites dirigidas ejecutadas:

```text
test_buscar_jugar_armas      29/29 OK
test_arrastre_armas          35/0 OK
test_nombrar                 26/26 OK
test_espada_divina            8/8 OK
test_control_ganar           58/58 OK
test_armadura_celestial      12/12 OK
test_auditoria_habilidades   16/16 OK
test_cartas_oleada1_continuas 49/49 OK
```
