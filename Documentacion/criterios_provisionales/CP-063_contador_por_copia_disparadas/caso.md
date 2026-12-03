# CP-063 — Contador de uso por habilidad y por copia física (F4 / ECL-011 P3)

Versión documental: **2026-10-07**. Procedencia: Especialista Claude ([ECL-011](../especialista_claude/ECL-011_limite_75_y_cementerios.md), P3); adopción provisional del director por delegación del usuario (2026-10-07, [F4_adopciones.md](../../jugabilidad/F4_adopciones.md)). Interpretación de IA, no ruling oficial.

## Escenario

Dos copias de una misma carta con una disparada de ataque en juego: cada una se usa una vez en el mismo turno; con un contador por nombre la segunda habría quedado bloqueada.

## DAR literal citado

- Glosario «Copia» (`08_glosario.md:85-105`, la copia nueva reinicia) y 7.5.
- Citas completas y razonamiento: ECL-011, secciones «DAR literal» e «Interpretación y razonamiento».

## Decisión adoptada

El contador de 7.5 va por habilidad y por copia física: dos copias simultáneas de la misma carta tienen contadores independientes, una copia nueva (otra `identidad_copia`) lo reinicia y los modos de una misma habilidad comparten el contador (una sola `clave`). Dos habilidades distintas de una carta son independientes.

## Contrato técnico

Clave `(identidad_copia, clave, turno)` y registro auxiliar `Game._copias_que_usaron[(def_id, clave, turno)]` (solo para el aviso).

## Emisor y audiencia

Emisor: Game._marcar_disparador_usado_en_copia. Escenario `CONTADOR-POR-COPIA-DISPARADA`. Una vez por aplicación efectiva: al comprometer el uso de una copia cuando otra copia de la misma carta ya usó esa habilidad en el turno. `solo_auditoria=True`, `jugador_aplicacion` = controlador de la copia. No se emite desde consultas.

## Pruebas

`tests/test_limite_defecto_disparadas.py`: dos copias simultáneas, habilidades distintas de una carta y copia nueva.

## Fuera de alcance (no decidido)

Habilidades concedidas por otra fuente («gana la habilidad»): confianza baja del dictamen y ninguna carta que lo exija hoy.
