# Decisiones Reglamentarias — Lote 118 Libertadores (Gemini)

> **Fecha:** 2026-11-28
> **Rama:** `edicion-libertadores-Gemini`
> **Ciclo:** Programador → Especialista (`especialista-libertadores`) → Registro → Código + Tests
> **Cartas cubiertas (5):** `2024` José Miguel Carrera · `2146` Huaso Bueras · `2242` Gurzil · `2249` Terremoto · `2085` Gigantes de la Frontera.
> **Naturaleza:** Las interpretaciones del especialista son criterios de IA para el motor (no rulings oficiales). Toda duda no determinada literalmente por el DAR queda registrada en `AMBIGUEDADES_Y_DEFAULTS.md` (`AMB-340`, `AMB-341`).

---

## 1. 2024 — José Miguel Carrera (Aliado, Héroe, C:2 F:4)
- **Texto:** *"Furia. Cuando ataques con un sólo Aliado, nombra un coste. Hasta tu próximo turno a tu oponente le cuesta un Oro adicional utilizar habilidades de Aliados de ese coste. Cuanto este u otro Aliado que controles salga del juego, una vez por turno, Roba una carta."*
- **Decisiones aplicadas:**
  - `ataque_declarado` con `cuando: {"jugador": "propio", "n_atacantes": 1}` (dispara cuando atacas con cualquier único Aliado, no solo Carrera).
  - `nombrar_coste` ofrece `0..max(6, max_catalogo, max_en_juego)` (**AMB-340**, `CONSERVADORA`, escalada).
  - «utilizar habilidades» cubre **activadas y disparadas** (`aplica="habilidades_y_disparar"`, excluye continuas/Exhumar/costes alternativos) de Aliados oponentes de ese coste (evaluado vía **CP-044**) hasta Agrupación A.1 de tu próximo turno (`hasta_turno = turno + 2`). Se ajustó `_expirar_fin_turno` y `recargo_disparar` para respetar `hasta_turno` entre turnos.
  - `salida_aliado` propio (`excluir_fuente` ausente = incluye a Carrera y a otros Aliados propios), `una_vez_por_turno: true` → `robar(1)`.

## 2. 2146 — Huaso Bueras (Aliado, Héroe, C:3 F:5)
- **Texto:** *"Furia. No puede ser afectado por Talismanes. Cuando ataque solo, elige un coste. Baraja todas las cartas oponentes de ese coste y no se puede jugar cartas de ese coste hasta tu próximo turno."*
- **Decisiones aplicadas:**
  - Continua en juego `prohibe: "ser_afectado", fuentes_bloqueadas: "talisman"` (ambos jugadores, D15; anulable mientras se juega).
  - Disparador `ataque` con `condiciones: [{"tipo": "ataca_solo"}]` → `nombrar_coste(barajar_oponentes=True, prohibir_jugar=True, duracion="proximo_turno_propio")`.
  - Baraja todas las cartas **en juego** controladas por el oponente (no Oro) cuyo coste en juego (**CP-044**) == coste elegido; si baraja 0, no baraja el Castillo.
  - Prohibición de jugar cartas de ese coste hasta tu próximo turno (`st.prohibiciones_jugar_coste`): aplica a **ambos jugadores** (D15) evaluando estrictamente el **COSTE IMPRESO** (DAR literal `08_glosario.md:473-474`, excluye Oros).

## 3. 2242 — Gurzil (Aliado, Guerrero, C:3 F:5)
- **Texto:** *"Furia. Si atacaste en tu anterior turno puedes pagar dos Oros para jugarlo sin pagar su coste. Cuando ataques, tu oponente muestra tantas cartas del tope de su Castillo como Fuerza tengan hasta dos Aliados que controles, ponlas en su Destierro y Roba una carta."*
- **Decisiones aplicadas:**
  - Coste alternativo declarativo `coste_alternativo: {"oro": 2, "condicion": {"tipo": "ataco_turno_anterior"}}`: cuenta como «jugar sin pagar su coste» (CP-066), paga B2, no aplica reducciones B1 ni Exhumar; validación previa atómica de `oro_alt + adicional` en `_jugar_carta`.
  - Disparador `ataque_declarado` (`cuando: {"jugador": "propio"}`), ranura Paso A `0..2` Aliados propios en juego → `mostrar_por_fuerza(sumar=True, objetivo="castillo", de="rival", destino="destierro")` + `robar(1)`.
  - Si elige 0 Aliados (o suma de Fuerza = 0): muestra 0, destierra 0, no baraja el Castillo rival y **Roba 1 igualmente**. Si suma $N > 0$: muestra `min(N, K)` cartas interactuables del tope rival, las pone en su Destierro (no es daño), baraja el Castillo rival si queda ≥1 carta (regla DAR de Mostrar), y si el Castillo rival llega a 0 el oponente pierde de inmediato (D17).

## 4. 2249 — Terremoto (Talismán, C:1)
- **Texto:** *"Sólo puedes jugar un Terremoto en tu Vigilia. Hasta tu próximo turno, un Aliado duplica su Fuerza y para atacar con él debes Botar cinco cartas de tu Castillo. Si ese Aliado porta Anticucho, puedes buscar un Pie de Cueca en tu Castillo y ponerlo en tu mano."*
- **Decisiones aplicadas:**
  - `momentos: ["vigilia_propia"]` + `limites: [{"tipo": "jugar_por_turno", "n": 1}]` (**AMB-341**, `CONSERVADORA`, escalada; anulados cuentan).
  - Objetivo Paso A: cualquier Aliado en juego (`1..1`).
  - `duplicar_fuerza(duracion="proximo_turno")` suma `+fuerza_efectiva_actual` hasta Agrupación A.1 de tu próximo turno (no multiplicador continuo).
  - `peaje_atacar(accion="botar", n=5, duracion="proximo_turno_propio")` registra peaje sobre `(uid, identidad_copia)`: consultado en `continuas.puede_atacar_con` (y `atacantes_posibles`) y validado/cobrado atómicamente en `_declarar_ataque` mediante `costes.pagar_accion(Coste(accion="botar", n=total))` (coste estricto, no daño; con `< 5` interactuables no puede atacar).
  - Filtro `porta_anticucho` + `si` `carta_cumple`: si ese Aliado porta un Arma de nombre «Anticucho», búsqueda opcional (`hasta: true`) de «Pie de Cueca» (`nombre_pie_de_cueca`) en tu Castillo a tu Mano.

## 5. 2085 — Gigantes de la Frontera (Aliado, Eterno, C:4 F:4)
- **Texto:** *"Reduce su coste en dos Oros si muestras dos Armas y/o Tótem de tu mano y/o Cementerio. Cuando entra en juego, Baraja hasta una carta oponente que no sea Oro y Roba tres cartas. Tus Aliados de coste 3 o más ganan 1 de Fuerza, Indestructible e Indesterrable."*
- **Decisiones aplicadas:**
  - `reduccion_por_mostrar` extendido con `zonas: ["mano", "cementerio"], contar_en_juego: false, n_exacto: 2, descuento: 2, filtro: "arma_o_totem"`: unión de Mano + Cementerio propios (2+0, 1+1 o 0+2; 2 cartas distintas interactuables), opcional 0 ó 2 (nunca 1), descuento B1 de 4 a 2 (suelo 1). Integrado también en `_coste_para_ofrecer` para que `acciones_legales()` lo ofrezca con 2 Oros disponibles.
  - ETB con ranura `0..1` carta oponente en juego `no_oro` → `barajar` + `robar(3)`.
  - Continua `ambito: "aliados_propios"`, `filtro: {"coste_min": 3}` (CP-044, incluye al propio Gigantes de coste 4), `+1 Fuerza`, `Indestructible`, `Indesterrable`.
