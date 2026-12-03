# Decisiones de Implementación — Libertadores Lote 121 (Gemini)

- **Fecha:** 2026-11-28
- **Agente programador:** Antigravity (Gemini)
- **Agente especialista:** `especialista-libertadores`
- **Cartas del lote (6):** `2045 Carcancho`, `2053 Amaru`, `2067 Brujo de Salamanca`, `2109 Isabel Riquelme`, `2161 Mina Maldita`, `2195 ¡Al Abordaje Muchachos!`.

---

## 1. `2045 Carcancho` (Aliado, Bestia, C:2 F:6)
- **Cláusula 1 (`CUBIERTA`):** Activada 1/turno con condición Aliado en Cementerio propio → `poner_en_juego` convertido en Aliado permanente sin habilidad (sin ETB, conserva nombre/coste/Fuerza/Raza impresos).
- **Cláusula 2 (`CUBIERTA`, CP-090):** Activada modal 1/turno (2 opciones compartiendo `clave`): Descartar 1 Aliado de Mano (Fuerza impresa) o Destruir 1 Aliado propio en juego (Fuerza efectiva capturada antes de salir, puede ser el propio Carcancho) → Destruir cualquier Aliado en juego de Fuerza efectiva ≤ Fuerza del coste (`@referencia_coste.fuerza`).
- **Cláusula 3 (`CUBIERTA`):** Continua `solo_fuente`: `-1` Fuerza por cada Aliado propio en juego (`aliados_en_juego`, cuenta al propio Carcancho, suelo 0).

## 2. `2053 Amaru` (Aliado, Dragón, C:5 F:5)
- **Cláusulas 1-2 (`CUBIERTA`):** Indestructible impresa; `modificadores_coste` `coste_propio` `-1` por `oros_controlados` (mínimo 2).
- **Cláusula 3 (`CUBIERTA`, CP-044):** Continua `ambito: "aliados_propios"`, `filtro: {"coste_min": 3}` que concede activada (`conceder_activada`) en Vigilia propia, 1/turno por copia de Aliado (incluye al propio Amaru), condición ≥ 1 carta en Cementerio propio (>0%), efecto `barajar` hasta 3 cartas de tu Cementerio. Cesa al salir o silenciarse Amaru.

## 3. `2067 Brujo de Salamanca` (Aliado, Sacerdote, C:1 F:2)
- **Cláusula 1 (`CUBIERTA`, CP-059):** Disparadores `salida` y `movida` al entrar al Destierro desde cualquier zona por efecto o coste de un Aliado Sacerdote (`fuente_tipo: "aliado"`, `fuente_raza: "sacerdote"`) → `nombrar(prohibe_jugar=true, prohibe_jugar_ambos=true, permitir_destierro=true)` ligado a la copia en Destierro.
- **Cláusula 2 (`CUBIERTA`):** Mientras esa copia permanezca en el Destierro de su dueño sin silencio, `jugada_prohibida_por_nombre` prohíbe a ambos jugadores jugar cartas con ese nombre; cesa automáticamente al salir del Destierro.
- **Cláusula 3 (`CONSERVADORA`, `AMB-349`):** Activada `operador: "oponente"` desde `zona: "destierro"`, coste 1 Oro, 1/turno por copia en ventanas CP-055 del oponente → `barajar(carta="fuente")` al Castillo del dueño.

## 4. `2109 Isabel Riquelme` (Aliado, Sacerdote, C:4 F:2)
- **Cláusula 1 (`CUBIERTA`, CP-048 act. 2026-11-07):** ETB `convertir(todas=true, de="rival", a="mismo_tipo", sin_habilidad=true)` sobre todas las cartas en juego del oponente (incluidos Oros); respeta inmunes a `ser_afectado`/`ser_convertido` pero NO omite cartas con solo «no puede perder su habilidad».
- **Cláusula 2 (`CUBIERTA`):** Activada de respuesta Paso D (`prevenir`, `afectar_carta`) desde `zona: ["mano", "cementerio"]`, coste `1 Oro + Desterrar esta carta`, protege a cualquier Aliado en juego frente al efecto oponente en curso.

## 5. `2161 Mina Maldita` (Tótem, C:4)
- **Cláusula 1 (`CUBIERTA`, CP-044):** ETB `desterrar(todas=true, a="rival", filtro="no_oro_coste_2_o_menos")`.
- **Cláusula 2 (`CUBIERTA`, CP-092):** Activada modal 1/turno: (1) `robar(2)`; (2) condición Mano rival ≥ 1 → `robar_carta_mano_rival_como_oro_pagado` (carta al azar de Mano rival → Oro permanente sin habilidad en tu Oro Pagado, respetando vetos de entrada de Oro).

## 6. `2195 ¡Al Abordaje Muchachos!` (Talismán, C:2, Errata Julio 2026 item 28)
- **Cláusulas 1-2 (`CONSERVADORA`, `AMB-350`, AMB-068 / AMB-032):** `al_abordaje_muchachos` cuenta Oros reales (`def_id >= 0`) en juego de ambos jugadores; permite elegir `0..min(N, disp)` cartas del Cementerio propio (excluyendo al propio Talismán `jugandose=True`, jugable incluso con 0 en Cementerio por el Robo diferido) y ponerlas en Defensa como Aliados F:3 sin caja original con `Furia` y `no pueden salir del juego en Guerra de Talismanes`. Programa un único diferido de Fase Final (`al_abordaje_fase_final`) que baraja las copias supervivientes (misma `identidad_copia`) en el Castillo y Roba 3 una sola vez.
