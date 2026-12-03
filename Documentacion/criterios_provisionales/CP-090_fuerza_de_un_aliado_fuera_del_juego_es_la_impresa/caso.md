# CP-090 — Fuerza de un Aliado fuera del juego: es su Fuerza impresa (Satanás #009/#027), F4 / ECL-027 P3

Versión documental: **2026-10-31**. Procedencia: Especialista Claude (sub agente de IA; [ECL-027](../especialista_claude/ECL-027_oleada3_f4.md), P3) adoptado por el director el 2026-10-31 por delegación del usuario ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-027»). Confianza del Especialista: **media-alta** (no hay frase literal del DAR para la Fuerza fuera del juego). Interpretación de IA; no ruling oficial.

## Escenario

P0 controla a Satanás (#009/#027) y usa «Una vez en tu turno, sube un Aliado de tu Cementerio a tu mano y tu oponente Bota tantas cartas como su Fuerza». El Aliado elegido (Fuerza impresa 4) ya está en la Mano cuando se calcula la cantidad. Antes de este criterio, una cantidad `fuerza_carta` sobre una carta fuera del juego «no se resolvía» (0) y la cláusula de Satanás, que siempre mide un Aliado fuera del juego, nunca tenía efecto.

## DAR literal citado

- `08_glosario.md:257-259`: Fuerza es el «número impreso en la esquina superior izquierda en las cartas de Aliado»; `01:12`: solo los Aliados tienen Fuerza.
- `08_glosario.md:268-272`: para efectos de cartas y habilidades, la Fuerza de un Aliado **en juego** es la suma de su Fuerza base y los modificadores. La regla de suma se limita al Aliado en juego.
- `08_glosario.md:149-151`: para el coste hay regla expresa («en cualquier Zona de juego y fuera de él, las cartas mantienen su coste impreso»); no hay frase gemela para la Fuerza (de ahí la confianza media-alta).
- `08_glosario.md:101-102`: al salir del juego la carta es una copia nueva (sin modificadores).

## Interpretación adoptada (criterio aportado por el Especialista y adoptado por el director; no es literal del DAR)

1. Fuera del juego (Mano, Cementerio, Destierro, Castillo), una carta cuyo **tipo impreso** es Aliado tiene como Fuerza su **Fuerza impresa**: no hay modificadores, que no sobreviven a la salida.
2. Una carta que no es Aliado (Arma, Tótem, Oro, Talismán) no tiene Fuerza: la cantidad no se resuelve (0).
3. En juego rige la Fuerza efectiva (base + modificadores, con suelo 0), como siempre.
4. Si el Aliado referido ya no está donde debía en el Paso E (objetivo no vigente, CP-041), la parte que lo usa falla y la cantidad es 0; con `{"paso": clave}` (la primera carta que movió un paso previo) se mide donde esté la carta tras ese paso.

## Contrato técnico

`efectos._valor_de_carta("fuerza_carta", inst)` devuelve `CardDef.fuerza` si `inst` está fuera del juego y su tipo impreso es Aliado. `efectos._resolver_cantidad_dinamica` emite el aviso `CP-090` (`registrar_criterio_provisional_aplicado`, `solo_auditoria=True`, `destinatarios=()`) **una vez por cálculo en que el criterio cambia el resultado** (valor distinto de 0 fuera del juego); no se emite cuando el resultado coincide con el anterior (carta en juego, no Aliado) ni desde consultas (`_resolver_cantidad_dinamica` solo se llama al resolver). Cartas que lo usan: #009/#027 (`fuerza_carta` con `carta: {"paso": "subida"}` tras `subir`). Cualquier otra cantidad `fuerza_carta` sobre una carta fuera del juego se beneficia del mismo criterio.

## Ruta y pruebas

`tests/test_ecl027.py::P3FuerzaFueraDelJuego` (Cementerio, Mano, modificadores que no sobreviven, no Aliado, aviso de solo auditoría una vez, sin aviso en juego, las consultas no emiten) y `Satanas009`/`Satanas027` (activada completa, ambos modos, objetivo no vigente). `tests/test_cantidades_dinamicas.py` (antes «fuera de juego no se resuelve», ahora la impresa). Registro: [F4_ecl027](../../jugabilidad/F4_ecl027.md).

## Dudas abiertas

- Confianza media-alta: si el usuario o el Especialista dictaminan que la Fuerza fuera del juego es 0 (lectura literal de `08:268-272`), basta devolver `None` en `_valor_de_carta` para cartas fuera del juego; Satanás volvería a no tener efecto.
- Lectura de «Roba dos cartas o genera un Oro para Aliados por el turno» como parte de la misma habilidad (elección de modo en el Paso A): criterio del implementador, ver [F4_ecl027](../../jugabilidad/F4_ecl027.md) DUDAS.
