# CP-076 — «Fuerza igual a su coste» se fija al resolver con el coste vigente y dura la conversión, F3 etapa 7B (ECL-008 D5, P3)

Versión documental: **2026-10-18**. Revisada por ECL-023 U3 (usuario, 2026-10-18): «su coste» es el coste en juego de CP-044. Procedencia: Especialista Claude (sub agente de IA; ECL-008 D5, confianza media-baja en lo de fijar al resolver), adoptado provisionalmente por el director por delegación del usuario (2026-10-07, `F3_adopciones.md`, «P3: se adopta»). Interpretación de IA; no ruling oficial.

## Escenario

Puerta del Firmamento (#143): «Una vez por turno, puedes convertir un Tótem en un Aliado de Fuerza igual a su coste y con la habilidad “Furia”, por el turno.» ¿Qué coste se toma y se recalcula si cambia después?

## DAR literal citado

- `docs/dar/secciones/08_glosario.md:143-144`: si una carta sin Fuerza se convierte en Aliado y no se especifica su Fuerza, tiene Fuerza 0; aquí el texto la especifica.
- `docs/dar/secciones/08_glosario.md:151-153`: el coste de una carta es su coste de Oro; las cartas mantienen su coste impreso en toda zona.
- El DAR no dice si «igual a su coste» se recalcula mientras dura la conversión.

## Interpretación adoptada

ECL-008 D5/P3: el texto fija la Fuerza base (Regla de Oro). «Su coste» es el **coste en juego de CP-044** del Tótem convertido (coste de Oro impreso más los modificadores continuos vigentes **al resolver**; sin las reducciones o aumentos de B1, que solo existen al jugar la carta, ni recargos de B2; una carta sin coste impreso, como un Oro convertido en Tótem, no tiene coste y da Fuerza 0), y no se recalcula (Convertir asigna una característica en un instante; el texto no dice «mientras»). Sobre ella se suman los modificadores de Fuerza ordinarios. Dura lo que la conversión («por el turno»).

## Contrato técnico

`convertir(fuerza="coste")` (`efectos._fuerza_de_conversion`): `Game.coste_en_juego(carta)` (`None` se toma como 0), mínimo 0, calculado por carta al aplicar la conversión y guardado como Fuerza expresa del efecto (CP-072). Emite `criterio_provisional_aplicado` CP-076 (`destinatarios=()`, `solo_auditoria=True`) una vez por aplicación efectiva y nunca desde consultas.

## Ruta y pruebas

`efectos._convertir_cartas` → `GameState.convertir(fuerza=<int>)`. Cobertura: `tests/test_cartas_F3_convertir_concedida.py` (`test_c143_*`) y `tests/test_ecl023.py` (`U3CosteEnJuego`).

## Decisión pendiente

Ninguna. La duda de 7B sobre qué cuenta como «su coste» quedó resuelta por ECL-023 U3.
