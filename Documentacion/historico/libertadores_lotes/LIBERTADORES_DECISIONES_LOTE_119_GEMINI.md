# Decisiones Reglamentarias — Lote 119 Libertadores (Gemini)

> **Fecha:** 2026-11-28
> **Rama:** `edicion-libertadores-Gemini`
> **Ciclo:** Programador → Especialista (`especialista-libertadores`) → Registro → Código + Tests
> **Cartas cubiertas (5):** `2032` Fusil Patriota · `2040` Guerrillero Rodríguez · `2052` Pihuchén · `2209` Hain · `2237` Behemot.
> **Naturaleza:** Criterios de IA para el motor (no rulings oficiales). Dudas registradas en `AMBIGUEDADES_Y_DEFAULTS.md` (`AMB-342`..`AMB-345`).

---

## 1. 2032 — Fusil Patriota (Arma, C:1)
- **Texto:** *"Exhumar. El portador gana 2 de Fuerza e Indesterrable. Una vez por turno, puedes buscar en tu Castillo o Cementerio un Aliado y ponerlo en tu mano. Los siguientes dos Aliados de coste 2 o más que juegues en este turno reduzcan su coste en un Oro y no pueden ser Anulados."*
- **Decisiones aplicadas:**
  - Continua de portador: `+2 Fuerza`, `Indesterrable`.
  - Activada 1/turno: `buscar(origenes=["castillo_propio", "cementerio_propio"], filtro="aliado", n=1, destino="mano", hasta=True)` (elige 1 zona por ECL-011 P5/CP-045; Castillo siempre baraja; Cementerio no baraja Castillo) seguida de `bonificar_proximo_talisman(tipo="aliado", coste_min=2, usos=2, reduccion=1, minimo=1, no_anulable=True)`.
  - El bono se aplica aunque la búsqueda falle (sin «Luego»), reduce B1 en 1 hasta mínimo 1 (DAR 6.B1), fija «no puede ser Anulado» en Paso B, y evalúa **coste impreso ≥ 2** (**AMB-342**, default conservador).

## 2. 2040 — Guerrillero Rodríguez (Aliado, Héroe, C:1 F:2)
- **Texto:** *"Indestructible. Puedes jugarlo al comienzo de la Vigilia. No puede ser afectado por Oros oponentes. Cuando entra en juego, Roba una carta. Las cartas sólo pueden ser puestas en juego desde la mano de su dueño."*
- **Decisiones aplicadas:**
  - Ventana adicional `momentos_jugar: ["vigilia_inicio", "vigilia_oponente"]` (**AMB-343**, alineado con #2075).
  - ETB `robar(1)`. Inmunidad propia `fuentes_bloqueadas: "oro_oponente"`.
  - Continua global `prohibe: "jugar_desde_zona", alcance: "ambos"`: además de jugar desde fuera de la mano del dueño (precedente `#282`), se refuerza `_mover_y_procesar_entradas_poner_en_juego` para bloquear también `poner_en_juego` por efectos desde zonas distintas a la Mano física de su dueño.

## 3. 2052 — Pihuchén (Aliado, Dragón, C:4 F:4)
- **Texto:** *"No puede perder la habilidad. Reduce su coste en un Oro por cada Oro que controles, hasta un mínimo de 2. Para poner Aliados de coste 2 o menos en juego, los jugadores deben Desterrar dos cartas del tope de su Castillo."*
- **Decisiones aplicadas:**
  - `restr:pihuchen_no_pierde_habilidad` + `coste_propio` por `oros_controlados` (mínimo 2).
  - Restricción global `prohibe: "poner_aliado_coste_2_o_menos"` con `escape: {"accion": "desterrar", "desde": "castillo", "n": 2}`, acumulable con múltiples copias en juego (4 cartas con 2 Pihuchén), evaluando **coste impreso ≤ 2** (o coste explícito de conversión; Oros excluidos, **AMB-344**).
  - Aplicada en `continuas.puede_jugar_carta`, cobrada en `_jugar_carta` (Paso B2) y validada/cobrada por el controlador del efecto en `_mover_y_procesar_entradas_poner_en_juego` (Paso E). Con `< 2*k` cartas interactuables en Castillo queda impedido (no es daño; vaciar el Castillo causa derrota inmediata).

## 4. 2209 — Hain (Talismán, C:2)
- **Texto:** *"Desterrarlo de tu Cementerio cuesta un Oro adicional. Mientras esté en tu Cementerio, no se pueden buscar cartas en los Castillos. Baraja todos los Aliados o todos los Tótem en juego y hasta cuatro cartas de tu Cementerio."*
- **Decisiones aplicadas:**
  - En Cementerio: `prohibe: "ser_desterrado"` con `escape: {"accion": "pagar_oro", "n": 1}` (ambos jugadores, costes en `costes.py` y efectos dirigidos/masivos en `game.py`; en efectos masivos si el actor no puede pagar 1 Oro se omite a Hain y se destierra el resto, **AMB-345**).
  - En Cementerio: `prohibe: "buscar_en_castillos", alcance: "ambos"` consultada en `buscar_castillo` (bloquea Castillos de ambos jugadores, permite Cementerios y Destierros).
  - Resolución modal (`elige: 1`): `barajar_todas(filtro="aliado")` o `barajar_todas(filtro="totem")` seguido de `barajar` hasta 4 cartas de tu Cementerio (excluyendo al propio Hain por `jugandose=True`).

## 5. 2237 — Behemot (Aliado, Bestia, C:1 F:2)
- **Texto:** *"Una vez en tu turno, puedes Barajar una carta de tu mano para jugar un Aliado Bestia de tu mano reduciendo su coste en un Oro, hasta un mínimo de 0. Ese Aliado entra en juego con Furia y en la Fase Final, Barájalo. Sólo se puede jugar un Talismán en la Vigilia."*
- **Decisiones aplicadas:**
  - Activada 1/en tu turno (`condiciones`: `turno_propio`, `cartas_en_mano >= 2`, `carta_en_zona(mano, aliado, raza=bestia)`): coste `barajar` 1 carta de tu Mano → `buscar(origen="mano", destino="jugar", filtro="aliado_bestia", autorizar_jugar_desde_origen=True, reduccion_coste={"cantidad": 1, "minimo": 0}, con_keywords=["Furia"], barajar_fase_final=True)`.
  - Furia es permanente en la copia (DAR 7.5, CP-098). El diferido de Fase Final (`barajar_ff_al_entrar`) solo se programa si la carta entra en juego (no si es Anulada) y verifica `identidad_copia` (AMB-032).
  - Continua global `prohibe: "limite_talismanes_vigilia", n: 1, alcance: "ambos"`: 1 Talismán **por jugador** durante la Fase de Vigilia (DAR literal `08_glosario.md:230-232, 468-470`), contando Talismanes previos de esa Vigilia y Anulados, sin limitar Guerra de Talismanes ni otras fases.
