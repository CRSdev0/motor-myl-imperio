# Subagente especialista de decisiones (registro)

> **Qué es.** Registro del subagente especialista en reglas/decisiones que asiste al
> arquitecto. No sustituye al usuario: propone, cita fuentes y marca lo que debe
> escalarse. El arquitecto adopta el default y actualiza `AMBIGUEDADES_Y_DEFAULTS.md`.
>
> **Autorización.** El usuario pidió (2026-11-02) trabajar sin parar, tomar la
> decisión conservadora cuando el especialista no pueda responder y registrarla.

## Registro del agente

| Campo | Valor |
|---|---|
| Nombre | `subagente-especialista-reglas` |
| Tipo | subagente `general` (sesión hija de OpenCode) |
| Sesión | `ses_e5e25f920ffeGKJFFWZQQ1xEBm` |
| Alta | 2026-11-03 |
| Ámbito | Ambigüedades del DAR, defaults conservadores, coherencia del registro AMB |
| Modo | Solo analiza y devuelve informe; **no edita archivos** |
| Salida | Informe en Markdown; el arquitecto lo convierte en filas AMB y notas de traspaso |

## Dictamen recibido (2026-11-03) — #037 «Juicio de Vigilantes»

Cláusula: «Hasta tu próximo turno, a tu oponente le cuesta un Oro adicional afectar a
tus Aliados».

- **«Afectar»** no es solo «objetivo declarado»: el Glosario incluye el cambio de
  zona y los barridos globales, y excluye cartas fuera del juego, daño de combate,
  costes y continuas. El motor ya tiene `_VERBOS_AFECTAN_CARTA` y
  `Game.acciones_previstas` (puro) para prever el alcance en el Paso A.
- **Cantidad:** +1 Oro **una vez por jugada/activación**, no por Aliado (el texto
  dice «un Oro adicional»).
- **Alcance:** solo los Aliados del controlador de #037, medido por control; lo paga
  solo su oponente; dura hasta el comienzo del próximo turno del controlador.
- **Default adoptado:** registrar **AMB-078** y aplicarlo al implementar #037.
- **Escalado al usuario:** (a) si el recargo alcanza también **disparadas** (no
  tienen Paso B donde cobrar) y objetos elegidos en el Paso E; (b) si se cobra
  cuando el efecto **beneficia** a un Aliado (lectura literal simétrica).

## Revisión de coherencia de AMB-001..077

Señalado por el subagente para limpieza futura (no bloquea el trabajo):

1. La columna `Clase` repite `Estado` en casi todas las filas.
2. AMB-004 está desactualizada: #130 ya está conectada y AMB-065 fijó el orden
   `fijar` → `doble`; puede cerrarse como cubierta.
3. AMB-025 declara un default distinto de lo implementado (APNAP pendiente).
4. Mojibake (`?`) en los acentos de AMB-037..052 y AMB-066..078.
5. AMB-055/058 y AMB-002/052 son preguntas distintas, no duplicados.

## Cómo se usa

- Cada nueva duda estructural se consulta al subagente y se registra aquí (fecha,
  sesión, resumen) y en la fila AMB correspondiente.
- Una fila `ESCALADA` no detiene el motor: el default sigue activo y reversible.
