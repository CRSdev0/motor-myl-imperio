# CP-065 — Barajar desde un Cementerio ajeno: cada carta al Castillo de su dueño (F4 / ECL-011 P1 (alta, texto literal))

Versión documental: **2026-10-07**. Procedencia: Especialista Claude ([ECL-011](../especialista_claude/ECL-011_limite_75_y_cementerios.md), P1 (alta, texto literal)); adopción provisional del director por delegación del usuario (2026-10-07, [F4_adopciones.md](../../jugabilidad/F4_adopciones.md)). Interpretación de IA, no ruling oficial.

## Escenario

#233 Miguel Grau elige dos cartas propias y una rival: se barajan los dos Castillos; si solo eligió rivales, solo el rival.

## DAR literal citado

- Glosario «Barajar» (`08_glosario.md:36-49`: «siempre ... en los Mazos Castillos de sus respectivos dueños») y «Dueño».
- Citas completas y razonamiento: ECL-011, secciones «DAR literal» e «Interpretación y razonamiento».

## Decisión adoptada

Cada carta barajada desde un Cementerio se muestra y va al Castillo de su dueño (no al de quien juega el efecto); solo se baraja cada Castillo que recibe cartas. Elegir 0 no baraja nada.

## Contrato técnico

`efectos._barajar_zona_elegidas`, `efectos._repartir_ejecutar` y las rutas directas de `barajar`.

## Emisor y audiencia

Emisor: efectos._cp065_si_ajena (rutas de barajar desde Cementerio y reparto). Escenario `BARAJAR-CEMENTERIO-AJENO-A-SU-DUENO`. Una vez por aplicación efectiva: cuando entre las cartas barajadas desde un Cementerio hay alguna cuyo dueño no es el controlador del efecto. `solo_auditoria=True`, `jugador_aplicacion` = controlador. No se emite desde consultas.

## Pruebas

`tests/test_cartas_ecl011.py`: #226, #233 y #115 con cartas rivales.

## Fuera de alcance (no decidido)

Desterrar desde Cementerio (el Destierro del dueño ya lo cubría `repartir`).
