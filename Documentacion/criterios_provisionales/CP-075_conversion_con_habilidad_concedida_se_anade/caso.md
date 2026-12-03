# CP-075 — Una conversión que concede una habilidad la AÑADE a la caja de texto y dura lo que la conversión, F3 etapa 7B (ECL-008 D4)

Versión documental: **2026-10-18**. Procedencia: Especialista Claude (sub agente de IA; ECL-008 D4, «habilidades propias tras convertir», confianza media), adoptado provisionalmente por el director por delegación del usuario (2026-10-07, `F3_adopciones.md`). Interpretación de IA; no ruling oficial.

## Escenario

Azi Demoniaco (#151) se convierte «hasta tu próximo turno en un Oro con la habilidad “No puede salir del juego. En tu Fase Final, Baraja o Destierra una carta de un Cementerio.”»; Lucha Celestial (#288) y Los Olvidados (#289) convierten cartas en Tótem que «ganan la habilidad» de un texto propio; Puerta del Firmamento (#143) convierte un Tótem en un Aliado «con la habilidad “Furia”, por el turno». ¿Qué ocurre con la caja de texto original y cuánto dura la habilidad concedida?

## DAR literal citado

- `docs/dar/secciones/08_glosario.md:135-142`: Convertir transforma el tipo u otra característica; «una carta que se convierte en otro tipo de carta no pierde su habilidad, pero no podrá utilizar sus habilidades que requieran que sea de un tipo diferente».
- `docs/dar/secciones/07_habilidades.md:3-17` (7.1): perder la habilidad es perder la caja completa; las habilidades concedidas se pierden con ella.
- El DAR no dice si la habilidad concedida por una conversión reemplaza a la impresa ni cuánto dura.

## Interpretación adoptada

ECL-008 D4 («Habilidades propias tras convertir», confianza media): si el texto concede una habilidad, **la añade**; no hay regla que diga que la concesión reemplace la caja original (Copia, el reemplazo total, es otra mecánica). Además, ECL-008 D1: mientras la carta no tenga habilidad (silencio) deja de tener las habilidades concedidas.

- La habilidad concedida (activadas, disparadas, continuas, restricciones y palabras clave) se suma a la impresa y funciona por las rutas comunes: ofrecida y activada como cualquier activada, registrada y despachada como cualquier disparada, leída por las auras y restricciones, y vista como palabra clave.
- Vive en la propia conversión: dura lo que ella (permanente, «por el turno», «hasta tu próximo turno»), se purga al salir del juego (ECL-008 P1) y no se purga al moverse dentro de él.
- Si la carta pierde su habilidad (silencio por efecto, continuo o por nombre) no la tiene, salvo «no puede perder su habilidad» (CP-048), igual que la impresa.
- Una clave repetida con la impresa cuenta una vez (gana la impresa).

## Contrato técnico

`efectos.convertir(habilidad=...)`: nombre de una entrada de `concedidas` de la carta que convierte (lo normal: el texto concedido es suyo) o declaración directa. Se valida entera antes de convertir (`_validar_habilidad_concedida`): sin `etb` (convertir no es entrar), sin `respuesta`, sin continuas que silencian o protegen y sin `costes_adicionales`; no se combina con `sin_habilidad`. `GameState.convertir` la guarda en el efecto; `Game.entrada_concedida`, `Game._activadas_de`, `Game.registrar_habilidades_de` (resincronizado al conceder y al expirar), `continuas.declaraciones_concedidas` y `keywords_efectivas` la leen. Emite `criterio_provisional_aplicado` CP-075 (`destinatarios=()`, `solo_auditoria=True`) una vez por aplicación efectiva y nunca desde consultas.

## Ruta y pruebas

`efectos.convertir` → `_convertir_cartas` → `GameState.convertir` (efecto `conversion` con `concedida`) → lectura por las rutas comunes. Cobertura: `tests/test_convertir_concedida.py` y `tests/test_cartas_F3_convertir_concedida.py` (#143).

## Decisión pendiente

Ninguna adoptada nueva. Dudas abiertas para el Especialista en `Documentacion/jugabilidad/F3_etapa_7B.md` (una conversión posterior y la concesión de la anterior, concesión sobre una carta ya silenciada, tipo requerido por la habilidad concedida, «no puede salir del juego» concedido).
