# CP-062 — Límite por defecto de DAR 7.5 en habilidades disparadas (F4 / ECL-011 P2 y P4)

Versión documental: **2026-10-07**. Procedencia: Especialista Claude ([ECL-011](../especialista_claude/ECL-011_limite_75_y_cementerios.md), P2 y P4); adopción provisional del director por delegación del usuario (2026-10-07, [F4_adopciones.md](../../jugabilidad/F4_adopciones.md)). Interpretación de IA, no ruling oficial.

## Escenario

Un observador de entradas («cuando una carta entre en juego bajo tu control», sin marcador) ve entrar dos Aliados en el mismo turno: se usa con el primero y la segunda captura no es utilizable. Igual para ataque, descarte y la segunda y tercera jugada sin pagar coste de #116.

## DAR literal citado

- 7.5 («Todas las habilidades por regla general se pueden utilizar una vez por turno, a menos que se especifique lo contrario», `07_habilidades.md:78-88`) y 7.2 (las continuas no se «utilizan»).
- Citas completas y razonamiento: ECL-011, secciones «DAR literal» e «Interpretación y razonamiento».

## Decisión adoptada

Toda disparada sin `una_vez_por_turno` ni `veces_por_turno` queda limitada a una vez por turno y por copia; solo `una_vez_por_turno: false` explícito (texto impreso «Puedes utilizar esta habilidad más de una vez por turno»: #145, #179) la deja ilimitada, y `veces_por_turno: N` fija otro tope (#091, #300, #114 dos; #273 tres). No se aplica a continuas, palabras clave, costes alternativos ni condiciones de juego (no son disparadas). «Una vez en tu turno» sigue limitada además al turno del controlador (ECL-004 Q4). La disparada `salida` no lleva contador (la copia que sale solo sale una vez).

## Contrato técnico

`Game._limite_disparador` (defecto 1; `None` solo con `una_vez_por_turno is False`), `Game._limite_disparador_es_defecto`; el registro de disparadores conserva `una_vez_por_turno=None` cuando el programa no lo declara. Contador `(identidad_copia, clave, turno)` ya existente (CP-001).

## Emisor y audiencia

Emisor: Game._registrar_cp062 (desde Game._disparar para ataque y ventanas, el descarte, la jugada sin coste y el coordinador de entradas). Escenario `LIMITE-DEFECTO-DISPARADA`. Una vez por aplicación efectiva: cuando el límite POR DEFECTO descarta o bloquea una disparada capturada (declaración del bloque, revalidación individual, ataque, descarte o jugada sin coste). Nunca desde consultas ni cuando el límite era explícito. `solo_auditoria=True`, `jugador_aplicacion` = controlador de la disparada.

## Pruebas

`tests/test_limite_defecto_disparadas.py`: ataque, descarte, observador de entrada y jugada sin coste; `false` explícito; `veces_por_turno`; CP-062 solo cuando manda el defecto.

## Fuera de alcance (no decidido)

Disparadas `salida` (sin contador), ventanas de turno con mismo turno repetido (ya limitadas por el coordinador) y la declaración de las excepciones impresas de cartas aún no conectadas (#145, #179, #091, #300, #114, #273): se declararán con `una_vez_por_turno: false` o `veces_por_turno: N` al conectarlas.
