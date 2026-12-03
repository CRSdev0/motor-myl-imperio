# Especificación: máquina de fases y puntos de temporización

Fuente: **DAR (Documento Actualizado de Reglas) oficial, abril 2026** — Sección 5 "Fases del turno".
Copia local: `docs/dar/DAR_General_2026-04.pdf` (texto extraído en `DAR_General_2026-04.txt`).

## Principio de diseño

La fase **NO** es una lista plana de 4 fases. Es una lista ordenada de
`TimingPoint` (puntos de temporización). Cada carta declara **en qué puntos**
puede disparar su habilidad. Así los textos "Al comienzo de la Asignación de
Daño", "una vez en tu turno" o "hasta el final del turno" se resuelven sin
ningún `if/elif` por carta.

## Estructura del turno

```
TURN
├── A. AGRUPACIÓN
│   ├── A1 INICIO_DE_TURNO
│   │     · punto de comienzo del turno
│   │     · expiran efectos "hasta el próximo turno" / "hasta la próxima Agrupación"
│   │     · dispara "Al comienzo del turno", "Al comienzo de la Agrupación", "En la agrupación"
│   └── A2 JUGAR_EN_AGRUPACION
│         · se pueden jugar cartas "Al comienzo de la Agrupación" / "En la Agrupación"
│
├── B. VIGILIA
│   ├── B1 INICIO_DE_VIGILIA
│   │     · expiran efectos "hasta tu próxima Vigilia"
│   │     · dispara "Al comienzo de la Vigilia"
│   ├── B2 JUGAR_ORO_OBLIGATORIO
│   │     · el ACTIVO puede poner 1 Oro de su mano en la Reserva
│   │     · si no lo hace, NO podrá poner otro Oro de mano este turno
│   │       (salvo por efecto de carta o habilidad)
│   └── B3 VIGILIA_LIBRE
│         · jugar cartas y activar habilidades
│         · por regla base solo aquí se juegan Aliados, Armas, Tótems y Talismanes
│
├── C. BATALLA MITOLÓGICA   [OPCIONAL: solo si el activo declara atacantes]
│   ├── C0 INICIO_BATALLA
│   ├── C1 ATAQUE            a-d: triggers de inicio, jugar cartas, declarar,
│   │                              reacts a declararse atacante
│   ├── C2 BLOQUEO           a-d: triggers de inicio, jugar cartas, declarar,
│   │                              reacts a declararse bloqueador
│   ├── C3 GUERRA_DE_TALISMANES
│   │     · el DEFENSOR tiene la prioridad inicial
│   │     · la prioridad alterna hasta que ambos cedan de forma consecutiva
│   │     · un jugador que cedió puede volver a actuar si recupera la prioridad
│   │       (regla anti-loop: terminar requiere 2 cesiones consecutivas)
│   └── C4 ASIGNACION_DE_DANO
│         a. triggers "Al comienzo de la Asignación de Daño" / "En la asignación de daño"
│         b. jugar cartas en ese momento
│         c. REGLAS DE ASIGNACIÓN DE DAÑO DE COMBATE
│         d. triggers que reaccionan al daño de combate o a Aliados destruidos
│
└── D. FASE FINAL
    ├── D1 INICIO_FASE_FINAL  · "Al comienzo de la Fase Final" / "En la Fase Final"
    ├── D2 FIN_DE_TURNO       · expiran "hasta la Fase Final", "durante el resto del
    │                           turno", "este turno", "hasta el final del turno"
    │                         · se resetean contadores por turno
    │                           (ej. "Sólo se puede Robar hasta dos cartas por turno")
    ├── D3 ROBAR_Y_LIMITE     · el activo roba 1 carta
    │                           (en el PRIMER turno del juego NO se roba)
    │                         · se compara la mano contra el límite de 8 cartas
    └── D4 DESCARTE_POR_LIMITE
                              · se resuelve el descarte y sus reacts hasta el final
```

## Reglas de Asignación de Daño de Combate (C4.1)

| Situación | Resultado |
|---|---|
| Atacante FUERZA > bloqueador FUERZA | bloqueador **Destruido**; el daño al Castillo = diferencia de fuerzas |
| Ambos igual FUERZA | ambos **Destruidos**; el defensor **no** recibe daño |
| Bloqueador FUERZA > atacante FUERZA | atacante **Destruido**; ningún Castillo recibe daño |

- El daño de todos los atacantes **se suma** y pasa al Castillo como **un solo daño total**.
- La comparación de fuerzas de todos los atacantes es **simultánea**.
- **Re-evaluación de bloqueo**: si un bloqueador sale del juego antes de la
  asignación de daño, el daño del Aliado que bloqueaba pasa **completo**, como si
  nunca hubiera sido bloqueado.
- Cada punto de daño recibido por el Castillo = la primera carta del Castillo va
  al Cementerio de su dueño.

## Múltiples atacantes

Un Aliado bloquea a **un** Aliado, y no es obligación bloquear a todos. El
mismo bloqueador no puede bloquear a dos atacantes.

## Zonas de juego

| Zona | Función |
|---|---|
| Castillo | Mazo del jugador. Representa sus **puntos de vida** y sus recursos. Recibe el daño. Si queda vacío, pierde la partida. |
| Cementerio | Zona fuera de juego. Origen habitual de habilidades. |
| Mano | 8 cartas iniciales; **tope de 8** (exceso se descarta en D3). Zona fuera de juego. |
| Línea de Ataque | Aliados declarados atacantes en C1. |
| Línea de Defensa | Aliados listos para atacar. Origen de C1. |
| Línea de Apoyo | Tótems en juego. |
| Zona de Oro Pagado | Oros usados este turno. |
| Reserva de Oro | Oros acumulados del jugador. |

## Terminología (para evitar confusiones)

- **Talismán** = conjuro / hechizo / evento. No entra en juego: se resuelve y va
  al Cementerio.
- **Guerra de Talismanes** = el nombre oficial del paso de prioridad C3.
- No existe una "Fase de Robar": robar es el paso **d** de la Fase Final.
- "Anular" impide que una carta entre en juego; la carta va al Cementerio de su
  dueño sin efecto, pero **se considera jugada** para los efectos del juego.
- Las cartas de Oro **no se juegan**: no pueden ser Anuladas.
