# Decisiones de Implementación — Libertadores Lote 120 (Gemini)

- **Fecha:** 2026-11-28
- **Agente programador:** Antigravity (Gemini)
- **Agente especialista:** `especialista-libertadores`
- **Cartas del lote (5):** `2082 Monitor Araucano`, `2166 Campana Hundida`, `2201 Morro de Arica`, `2049 Casimiro Marco del Pont`, `2210 Arpón Sagrado`.

---

## 1. `2082 Monitor Araucano` (Oro)
- **Cláusula 1 (`CUBIERTA`, CP-099):** Continua `oro_como_dos` en Reserva con contexto `accion: "jugar_carta"`, `tipo_carta: "Armas"`, `coste_min: 2` (evaluado sobre el coste B1). Cuenta como 2 unidades físicas de Oro al pagar Armas de coste B1 ≥ 2 (incluye recargos B2), no deja sobrante virtual ni aplica a activadas.
- **Cláusula 2 (`CUBIERTA`):** Activada 1/turno desde Reserva u Oro Pagado, coste `mostrar` 1 Arma de Mano (`costes.py` acción `mostrar`, validación atómica previa), condición Castillo propio con ≥ 1 carta (>0%), efecto `poner_en_juego(desde="tope_castillo_propio", n=1, conversion={"a": "aliado", "fuerza": 0, "sin_habilidad": true, "duracion": "permanente"})`.

## 2. `2166 Campana Hundida` (Oro)
- **Cláusula 1 (`CUBIERTA`):** ETB `mover_fondo_castillo_a_mano`: mueve la última carta interactuable (fondo) del Castillo propio a la Mano (no es Robar ni Buscar, no baraja Castillo; D17 si era la última).
- **Cláusula 2 (`CONSERVADORA`, `AMB-346`):** Activada de respuesta en Paso D (`en_respuesta`, `evento: "jugar_carta"`, `jugada: "no_anulable"`, `filtro: "aliado_o_totem"`, `de: "rival"`), coste `desterrar` `fuente: true`, efecto `suprimir_etb_jugada` que marca `MarcoJugada.suprimir_etb = True` y suprime únicamente el ETB propio al entrar en Paso E.

## 3. `2201 Morro de Arica` (Tótem, C:1)
- **Cláusula 1 (`CUBIERTA`):** ETB opcional `buscar(origen="castillo_propio", filtro="arma_coste_2", n=1, destino="mano", hasta=true)`.
- **Cláusula 2 (`CONSERVADORA`, `AMB-347`):** Activada 1/turno `generar_oro` para jugar Armas con `efecto_al_usar` ligado al `CreditoOroVirtual`: al consumirse en `_pagar_coste` de un Arma con coste B1 ≥ 2 (`arma_coste_2_o_mas`), `_fijar_efectos_de_oro_pagado` añade `"anular"` a `marco.inmunidades_fijadas` y ejecuta `robar(1)`. Con Arma de coste 1 el crédito se gasta normalmente sin otorgar inmunidad ni Robo.

## 4. `2049 Casimiro Marco del Pont` (Aliado, Caballero, C:2 F:3)
- **Cláusula 1 (`CUBIERTA`, CP-064):** ETB `poner_convertidos_cementerio_o_tope`: permite combinar 2 cartas de un Cementerio (propio o rival) y/o tope de un Castillo (propio o rival), en medida de lo posible si solo existe 1 carta, poniéndolas en juego bajo tu control como Aliados F:2 sin habilidad permanentes (sin ETB impreso, sin barajar Castillos).
- **Cláusula 2 (`CONSERVADORA`, `AMB-348`):** Activada 1/turno `generar_oro` para jugar Armas con `efecto_al_usar` ligado al crédito virtual (sobrevive si Casimiro sale del juego ese turno): al gastarse en un Arma, ofrece opcionalmente Barajar 1 carta en juego no Oro de coste en juego ≤ 3 (`no_oro_coste_3_o_menos`, CP-044).

## 5. `2210 Arpón Sagrado` (Oro)
- **Cláusula 1 (`CUBIERTA`):** ETB `buscar(origen="castillo_propio", filtro="oro_o_arma", n=1, destino="mano")`.
- **Cláusula 2 (`CUBIERTA`, CP-071 / CP-074):** Activada 1/turno con ranura obligatoria Paso A `aliado_portador` (`aliado_portador_libre`, propio; sin portador legal no se ofrece). `convertir_en_arma_y_portar` convierte a la fuente hasta el próximo turno propio en Arma con habilidad concedida (`+2 Fuerza`, `Indestructible`, daño de combate al Destierro) y la anexa al portador. Al expirar en Agrupación A.1, `_reubicar_tras_expirar_conversion` la desadjunta y la devuelve a `Zone.RESERVA_ORO`.
