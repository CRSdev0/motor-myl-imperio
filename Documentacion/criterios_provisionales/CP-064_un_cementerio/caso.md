# CP-064 — «Un Cementerio»: todas las cartas del mismo Cementerio (F4 / ECL-011 P1 (confianza media en «mismo Cementerio»))

Versión documental: **2026-10-07**. Procedencia: Especialista Claude ([ECL-011](../especialista_claude/ECL-011_limite_75_y_cementerios.md), P1 (confianza media en «mismo Cementerio»)); adopción provisional del director por delegación del usuario (2026-10-07, [F4_adopciones.md](../../jugabilidad/F4_adopciones.md)). Interpretación de IA, no ruling oficial.

## Escenario

#226 Hidromiel con cartas en ambos Cementerios: elegir una propia y una rival se rechaza sin mutar; elegir dos rivales es legal.

## DAR literal citado

- Glosario «Barajar» (`08_glosario.md:36-49`) y «Cementerio»/«Dueño»; la distinción «un»/«los» es lingüística (ECL-011 P1).
- Citas completas y razonamiento: ECL-011, secciones «DAR literal» e «Interpretación y razonamiento».

## Decisión adoptada

«Un Cementerio» es el Cementerio de cualquier jugador y todas las cartas elegidas salen del mismo (lectura estricta; «los Cementerios» permite mezclar). Elige el controlador, puede elegir 0 («hasta») y la selección se valida por prefijo: ni las acciones ofrecidas ni una acción directa mezclan dos Cementerios.

## Contrato técnico

`efectos.barajar(objetivo="cementerio", de="elegir", hasta=True)`; `EleccionPendiente.validador_eleccion` por dueño.

## Emisor y audiencia

Emisor: efectos._barajar_cementerio_elegido (resolver de la elección). Escenario `UN-CEMENTERIO-MISMO-DUENO`. Una vez por aplicación efectiva: al resolver la elección con cartas barajadas cuando la regla del mismo Cementerio dejó fuera cartas elegibles del otro Cementerio. `solo_auditoria=True`, `jugador_aplicacion` = controlador. No se emite en consultas, al elegir 0 ni con un solo Cementerio con cartas.

## Pruebas

`tests/test_cartas_ecl011.py`: #226 (Cementerio rival, propio, selección mixta rechazada, 0, menos cartas, sin cartas).

## Fuera de alcance (no decidido)

Elegir el Cementerio antes de elegir las cartas como decisión separada (el Cementerio queda fijado por la primera carta); alternativa laxa (mezclar) descartada por el dictamen.
