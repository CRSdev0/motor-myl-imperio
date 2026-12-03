# CP-079 — Ventana de evento para prevenir el daño de combate y la salida del juego, F3 etapa 8B (ECL-009 D8, D9.4)

Versión documental: **2026-10-19** (revisada por [ECL-024](../especialista_claude/ECL-024_prevenir.md) y [ECL-025](../especialista_claude/ECL-025_prevenir_8c.md); original 2026-10-18). Procedencia: Especialista Claude (sub agente de IA; [ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D8 y D9.4, confianza baja-media), adoptado provisionalmente por el director el 2026-10-07 (la regla amplía ECL-004 Q3 y es revisable; se informará al usuario). Interpretación de IA; no ruling oficial.

## Escenario

P0 ataca con dos Aliados y P1 no bloquea (o bloquea con un Jinete que la comparación de Fuerzas destruiría). P1 o P0 tienen una respuesta «para prevenir el daño de hasta dos Aliados» (Matusalén #088) o «para prevenir que un Jinete salga del juego» (Jinete del Hambre #268). El daño de combate no es una jugada ni una habilidad: no tiene marco ni Paso D. ¿Cuándo se puede responder?

## DAR literal citado

- `docs/dar/secciones/05_fases.md:92-110`: la Asignación de Daño tiene el orden a-d; en C4.c se aplican las reglas de C4.1 y el daño de todos los atacantes pasa como un solo daño; las habilidades que interactúan con el daño se resuelven en C4.d.
- `docs/dar/secciones/08_glosario.md:413-415`: prevenir es impedir que se realice una acción de juego en particular.
- `08_glosario.md:449-450`: el DAR admite responder a acciones de juego que no son jugadas.

## Interpretación adoptada

- **Ventana de evento** (ECL-009 D8, adoptada): entre C4.b y C4.c, justo antes de aplicar el daño, se abre una ventana con las reglas del Paso D (una respuesta por jugador, cada una con su propio Paso D). **Empieza el defensor** (el atacante es quien causa la acción) y después el atacante.
- Modo `solo_si_hay_respuesta`: solo se pide decisión a quien tiene una respuesta aplicable; si nadie puede prevenir, no se abre ventana, sin evento sintético y sin consumir RNG ni numeración de marcos. **Revisión ECL-024 (director, 2026-10-19):** en el modo `siempre` la ventana de daño de combate se abre **siempre** (con atacantes), como todo Paso D en ese modo, para no revelar si alguien tiene una respuesta; ambos jugadores deciden (defensor primero).
- **Prevenir el daño de un Aliado** (D9.4, confianza media): elimina su aportación al daño total al Castillo (`dano_combate`); **no** impide su destrucción por comparación de Fuerzas. Un Aliado sin daño que aportar no es objeto prevenible.
- **Prevenir que un Aliado salga del juego** (`salir_del_juego`, #268): la destrucción de combate de ese Aliado no ocurre. Solo es objeto un Aliado que la comparación destruiría y que podría salir del juego (no Indestructible).
- ECL-016 se respeta: el daño y las destrucciones siguen siendo un solo bloque en C4.c y las disparadas que nazcan se declaran en C4.d, tras cerrarse la ventana.
- El mismo evento `salir_del_juego` se previene también frente a un efecto con marco (destruir, desterrar, barajar o, por ECL-024, **subir a la Mano** — «sale del juego» también al ser Subida, `08_glosario.md:492-494` — que sacaría a la carta del juego). Subir se prevé cuando el paso nombra cartas explícitas (`uids`) o un objetivo del Paso A; un Subir cuyo objeto se elige en el Paso E no es certero (ECL-009 Q16).
- **`poner_en_castillo` de una carta en juego es salir del juego** (ECL-025, hueco de ECL-024): la carta pasa de una zona dentro del juego a una fuera del juego (el Castillo, `02:12`, `08:129-131`), aunque el Glosario solo enuncie Destruir, Desterrar y Subir. `Game.acciones_previstas` prevé `salir_del_juego` (y `afectar_carta`) para un paso `poner_en_castillo` con carta explícita (`uid`, `carta` o `uids`) y `puede_ser_afectado(..., salida=True)` lo cubre en `Game._validar_objetivo_poner_en_castillo`. Sin cambio: un Subir (o `poner_en_castillo`) cuyo objeto se elige en el Paso E no se prevé, ni se prevé mirar/buscar tras un «Luego» (`08:347-348`).
- **Bloqueador protegido** (ECL-024): prevenir que el bloqueador salga del juego no quita el daño; la diferencia de Fuerzas sigue siendo daño al Castillo oponente (`05_fases.md:103-106`). Con Fuerzas iguales, prevenir la salida de uno no salva al otro.

## Contrato técnico

`MarcoEvento{evento, controlador=atacante}` en `Game.en_curso`; `Game._abrir_ventana_dano_combate` (desde `_resolver_no_decision(ASIGNACION_DANO)`), `Game._previstas_evento` (pura), `Game._plan_dano_combate` (fase 1 de C4.1, pura con `registrar=False`), ranura `accion_prevenible` con `evento` `dano_combate` o `salir_del_juego`, continuación `dano_combate_resolver` que aplica el daño con las prevenciones. Evento público `accion_prevenida` y aviso `CP-079` (solo auditoría) una vez por objeto prevenido.

## Ruta y pruebas

`TP.ASIGNACION_DANO` → `_abrir_ventana_dano_combate` → `_abrir_paso_d` → respuesta (`prevenir`) → `dano_combate_resolver` → `_asignar_dano(marco)`. Pruebas: `tests/test_prevenir_evento.py` (motor; `SalirDelJuegoEnCombate`, `VentanaDeDano`) y `tests/test_cartas_F3_prevenir.py` (#268).

## Dudas abiertas

Si el daño de combate se previene por Aliado (adoptado, D9.4) o por el total; quién tiene prioridad en la ventana (adoptado: defensor primero); el modo `siempre` (resuelto por ECL-024). Ver [F3_etapa_8B](../../jugabilidad/F3_etapa_8B.md) y [F3_ecl024](../../jugabilidad/F3_ecl024.md).
