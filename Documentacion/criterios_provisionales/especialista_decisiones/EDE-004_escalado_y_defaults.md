# EDE-004 — Política de escalado y decisiones conservadoras

Especialista: Especialista de Decisiones (DeepSeek, sub agente de IA). Fecha: 2026-11-02.
Formato: Imperio — edición *Ángeles y Demonios: Vigilantes*.
Interpretación de IA; **no** ruling oficial.
Consulta origen: instrucción del usuario de trabajar sin parar hasta que las cartas estén
funcionales, tomando la decisión conservadora y registrándola cuando un especialista no
pueda responder, y escalando al usuario solo lo que no le corresponde decidir.

## 1. Pregunta

¿Qué decide el Especialista de Decisiones (EDE) por sí mismo, qué debe escalar al usuario, y
cómo queda registrada cada cosa?

## 2. Fuentes

- Autorización del usuario (2026-11-02): avanzar sin bloquear; default conservador
  registrado; escalar lo estructural.
- `AGENTS.md` §1 y §3 (no inventar reglas; preservar; fuentes de verdad).
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md` (estados `CUBIERTA`, `DEFAULT`,
  `ESCALADA`, `RESUELTA`).
- EDE-001, EDE-002 y EDE-003.

## 3. Criterio de competencia

| Clase | Quién decide | Qué se registra |
|---|---|---|
| Fuente adoptada (DAR, CP, D, adopción, ECL/EIM previo) | EDE aplica y cita | Fila `CUBIERTA` |
| El DAR calla y el proyecto autorizó avanzar | EDE fija el **default conservador** | Fila `DEFAULT` con alcance y reversión |
| **Estructural** (modelo de regla ausente o contradictorio) | **Usuario** | Fila `ESCALADA` + default provisional aplicado |
| Conflicto entre dos criterios adoptados | **Usuario** | Fila `ESCALADA` + default provisional aplicado |
| Regla nueva que el texto no permite deducir | **Usuario** | Fila `ESCALADA` + default provisional aplicado |

Regla de oro: **el motor nunca se detiene por una fila `ESCALADA`**. Se aplica el default
más conservador (el que menos reglas inventa), se aísla en un punto de paso y se deja
reversible. El usuario puede cambiarlo sin tocar nada más.

## 4. Decisiones conservadoras vigentes (no estructurales)

Estas no se escalan: ya tienen default aplicado y están registradas.

1. **AMB-002** — «los Aliados bloqueados no hacen daño» suprime solo el daño de combate; el
   Botar de una habilidad sigue.
2. **AMB-003** — dos dobles no se acumulan: un solo factor doble; `anula` prevalece.
3. **AMB-005** — «todo el Daño» incluye daño de cualquier fuente.
4. **AMB-011** — «no puedes recibir daño» cubre combate y directo; no los costes.
5. **AMB-012** — el modificador viaja con la copia y se purga al salir del juego.
6. **AMB-014** — con varios destinos de daño, se aplica el orden de declaración de
   atacantes y se corta al vaciar el Castillo.
7. **AMB-017** — dos supresiones del mismo tipo no se acumulan.
8. **AMB-018** — un ataque cancelado vuelve a la Línea de Defensa y se deshacen sus bloqueos.
9. **AMB-020** — «por el turno, tus Aliados ganan…» alcanza solo a los que están en juego al
   resolver.
10. **AMB-021** — suma de costes: efectivo en juego, impreso fuera; un Oro vale 0.
11. **AMB-023** — una selección que excede el máximo se rechaza; no se recorta en silencio.

## 5. Cola de escaladas al usuario

| Fila | Asunto | Default aplicado mientras tanto | Reversión |
|---|---|---|---|
| AMB-001 | ¿Existe daño al bloqueador? (#086) | **No existe**; solo se duplica el daño al Castillo. #086 queda sin conectar. | `Game.dano_de_combate` |
| AMB-004 | Orden entre `fijar` y `multiplicar` el daño | **No aplica** hasta conectar #130; entonces se preguntará antes de elegir | punto de modificadores |
| AMB-015 | Reparto de una reducción de daño «por N» entre destinos | **No aplica** hasta que exista una carta que reduzca por N | `_asignar_dano` |
| AMB-016 | ¿Se consume el Escudo de Daño si una supresión ya dejó 0? | **No se consume**: no hay daño que prevenir | `dano_recibido` |
| AMB-019 | Orden entre salidas de C4.c y disparadas de `dano_combate` | **Dos lotes APNAP consecutivos**: primero salidas, después daño | `_asignar_dano` |

Ninguna de estas bloquea el avance: todas tienen comportamiento declarado y probado.

## 6. Procedimiento al encontrar una duda nueva

1. Buscar fuente adoptada → si existe, `CUBIERTA` y citar.
2. Si no existe y no es estructural → `DEFAULT` conservador + fila en el registro.
3. Si es estructural o hay conflicto → `ESCALADA` + default conservador + entrada en la cola
   del §5 y en la consulta agrupada al usuario.
4. Si el criterio cambia una resolución efectiva → canonizar como CP y pasar la fila a
   `RESUELTA`.

## 7. Dictamen

- El EDE **puede** decidir todo lo que esté cubierto o sea un default conservador reversible.
- El EDE **no puede** decidir lo estructural, los conflictos ni las reglas nuevas.
- Toda decisión, de cualquier clase, **queda registrada** con su alcance y su reversión.
- La cola de escaladas es única (este §5 + `AMBIGUEDADES_Y_DEFAULTS.md`); el usuario la
  revisa cuando quiera y su respuesta cierra la fila sin detener el trabajo.
