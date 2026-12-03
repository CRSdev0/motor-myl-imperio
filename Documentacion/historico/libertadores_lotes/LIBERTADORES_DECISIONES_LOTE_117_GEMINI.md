# Libertadores — Decisiones, Dictamen del Especialista e Incertidumbres (Lote 117 — Gemini)

**Fecha:** 2026-11-27  
**Rama:** `edicion-libertadores-Gemini`  
**Cartas cerradas (5 Talismanes):** 2075 Cruzar la Cordillera, 2218 Creación de Temaukel, 2229 Haka Pei *(FAQ)*, 2233 Aringa Ora, 2253 Pie de Cueca  
**Consultado:** subagente `especialista-libertadores` (*Especialista Imperio/Decisiones (Gemini)* — interpretación de IA, no ruling oficial)  
**Suite:** `tests/test_lote_libertadores_117.py` (**19/19**)

---

## 1. Consultas al especialista y decisiones adoptadas

### 2075 Cruzar la Cordillera
- **Q1a («al comienzo de la Vigilia» sin posesivo):**
  - *Dictamen:* **NO DETERMINADO POR EL DAR** de forma expresa; certeza `media`, clase `CONSERVADORA (DEFAULT)` (coherente con D15 y AMB-025).
  - *Opción adoptada (reversible):* cubre **ambas Vigilias** (propia y oponente) mediante `momentos: ["vigilia_propia", "guerra", "vigilia_inicio", "vigilia_oponente"]`, sin consumir la puesta de Oro de 5.B.3 (AMB-028).
  - *Escalado al usuario:* confirmar si cubre ambas Vigilias o solo la propia (reversible en `datos/programas_libertadores/libertadores.json` → `2075.resolucion_talisman.momentos`).
- **Q1b («Hasta el final de tu próximo turno»):**
  - *Dictamen:* certeza `alta` (`CUBIERTA`). Vence en Fase Final paso D.c de tu próximo turno: `T+2` si se juega en tu turno, `T+1` si se juega en turno rival.
  - *Opción adoptada:* `peaje_jugar_mismo_tipo` con `duracion: "fin_proximo_turno_propio"` y poda en `GameState.expirar_reglas_turno` (paso D.c).
- **Q1c (peaje B2 de Desterrar de Mano y 1.er Talismán):**
  - *Dictamen:* certeza `alta` en que `jugandose=True` no paga su propio peaje (`AGENTS.md §2.4`) y en que Cruzar cuenta como 1.er Talismán del turno; certeza `media` en reutilizar la selección determinista de peajes (AMB-296/306).
  - *Opción adoptada:* se integra en `continuas.peajes_jugar_por_tipo` y `Game._pagar_peaje_jugar`, excluyendo `inst` (la carta que se juega).

### 2218 Creación de Temaukel
- **Q2a (quién busca en el Castillo rival y barajado):**
  - *Dictamen:* certeza `alta` (`CUBIERTA`). Busca y destierra el controlador de Temaukel en el Castillo oponente; el Castillo oponente siempre se baraja (D9).
  - *Opción adoptada:* `nombrar` (`excluir_tipo: "oro"`) → `mostrar` Mano rival → `desterrar` todas las copias de Mano rival con `registro_pasos` → `si` 0 desterradas: `buscar` (`origen: "castillo_rival"`, `destino: "destierro"`, `nombre_nombrado: 0`, `todas: true`).
- **Q2b («Hasta tu próximo turno, tu oponente no puede buscar cartas ni Robar cartas por efectos»):**
  - *Dictamen:* certeza `alta` (`CUBIERTA`). No bloquea el robo natural de Fase Final (D18); bloquea solo Robar por efectos y Buscar en cualquier zona hasta Agrupación paso A.1 de tu próximo turno.
  - *Opción adoptada:* `restringir_jugador_temporal` sobre `rival` con `prohibe_buscar: true`, `prohibe_robar_efectos: true`, `duracion: "proximo_turno_propio"`, consultado en `efectos.robar` y `efectos.buscar_castillo` (nunca en `GameState.robar`).

### 2229 Haka Pei *(FAQ)*
- **Q3a (sin objetivo oponente de coste ≤ 1 — FAQ normativo):**
  - *Dictamen:* certeza `alta` (`CUBIERTA`, FAQ Libertadores). Sin objetivo oponente legal en juego de coste ≤ 1 (excluidos Oros), no se puede jugar desde Mano ni utilizarse al dispararse desde Cementerio.
  - *Opción adoptada:* ranura obligatoria `minimo: 1`, `de: "rival"`, `zonas: ["en_juego"]`, `filtro: "coste_1_o_menos"`; cubierta por test FAQ obligatorio.
- **Q3b (alcance de «y Destiérralo»):**
  - *Dictamen:* certeza `alta` (`CUBIERTA`, CP-082). Aplica solo en la jugada disparada desde Cementerio (incluso si es Anulada, CP-042); desde Mano va al Cementerio.
  - *Opción adoptada:* `destino_final: "cementerio"` por defecto y `destino_final: "destierro"` en el paso `jugar` del disparador (`MarcoJugada.destino_final_override`).
- **Q3c (efecto oponente vs. daño de combate / Anular):**
  - *Dictamen:* certeza `alta` en excluir daño de combate, costes, límite de mano y efectos propios; certeza `media` (`CONSERVADORA`) en que ser Anulada por efecto oponente **no** dispara la habilidad de Cementerio.
  - *Opción adoptada:* disparador `carta_a_cementerio` con `cuando: {"propia": true, "causante": "rival", "solo_efecto": true}`, excluyendo `_en_dano_combate`, `coste_*`, `anulada`, `limite_mano` y `talisman_resuelto*`.
  - *Escalado al usuario:* confirmar que ser Anulada no dispara su propia habilidad de Cementerio (reversible en `Game._anotar_movimiento_en_registros`).

### 2233 Aringa Ora
- **Q4a («hasta el comienzo del próximo turno oponente»):**
  - *Dictamen:* certeza `alta` (`CUBIERTA`). `T+2` si se juega en turno rival (p. ej. al comienzo de la Vigilia oponente), `T+1` si se juega en tu turno; caduca en Agrupación paso A.1.
- **Q4b (recargo +1 Oro B2 y alcance):**
  - *Dictamen:* certeza `alta` (`CUBIERTA`, D15, AMB-305). Aplica a **ambos jugadores** sobre los 4 tipos no-Aliado (`Oro`, `Tótem`, `Arma`, `Talismán`); poner Oros no paga el recargo (D1).
  - *Opción adoptada:* `momentos: ["vigilia_propia", "guerra", "vigilia_oponente"]`, `destino_final: "destierro"`, `robar(3)` y `nombrar_tipo(recargo_oro=1, duracion="proximo_turno_oponente")`.

### 2253 Pie de Cueca
- **Q5a (7 cartas restantes):**
  - *Dictamen:* certeza `alta` (`CUBIERTA`, Glosario Mostrar). Permanecen en su Castillo y ambos Castillos intervenidos se barajan (respetando CP-039).
- **Q5b (menos de 8 cartas / sub-borde ambos Castillos con $K=1$):**
  - *Dictamen:* certeza `alta` en resolución parcial `min(8, K)` y derrota inmediata si un Castillo queda vacío (D17); certeza `media` (`CONSERVADORA`) en el orden de desempate si ambos tienen $K=1$: primero el rival Destierra 1 al azar (orden literal de la oración), cortando por D17 si pierde.
  - *Escalado al usuario:* confirmar el orden literal de la oración frente a orden de jugador activo en el caso extremo de ambos Castillos con 1 carta (reversible en `efectos.mostrar_azar_castillos`).

---

## 2. Cambios de motor del Lote 117

1. `myl/engine/marcos.py`: campo `MarcoJugada.destino_final_override` para destierro condicional solo en jugada disparada (`#2229`).
2. `myl/engine/state.py`: listas `prohibiciones_buscar` y `prohibiciones_robar_efectos`; poda de peajes `expira_fin_turno` en `expirar_reglas_turno` (paso D.c); bandera transitoria `_en_dano_combate` en `danar_castillo`.
3. `myl/engine/movimientos.py`: soporte de `propia`, `causante` y `solo_efecto` en `CLAVES_CUANDO["carta_a_cementerio"]`.
4. `myl/engine/continuas.py`: `peajes_jugar_por_tipo` admite `tipo="cualquiera"`, `mismo_tipo_n` y `expira_fin_turno`.
5. `myl/engine/filtros.py`: filtros `nombre_pie_de_cueca` y `nombre_fonda`.
6. `myl/engine/game.py`:
   - `vigilia_oponente` en `MOMENTOS_JUGADA` y `MOMENTOS_DE_VENTANA_RIVAL["vigilia_inicio"]`.
   - `recargo_por_tipo_nombrado` soporta entradas temporales (`hasta_turno`) además de `mientras_en_juego` (`#2184`), con poda al cambiar de turno.
   - `prohibicion_robar_por_efecto` y `prohibicion_buscar`.
   - `carta_a_cementerio` propio con detección limpia de `causante_efecto` y exclusión de daño de combate / costes / anulación.
   - `destino_final_override` propagado por `_jugar_carta`, `reentrada_a`, `paso_creditos`, `_abrir_marco_jugada` y `_finalizar_talisman_jugado`, y habilitación de `objetivos_declaracion` en jugada autorizada por efecto desde Cementerio/Destierro.
7. `myl/engine/efectos.py`:
   - Nuevos verbos `peaje_jugar_mismo_tipo`, `restringir_jugador_temporal` y `mostrar_azar_castillos`.
   - `nombrar_tipo` admite `duracion="proximo_turno_oponente"` y `recargo_oro` temporal.
   - `robar` y `buscar_castillo` consultan las prohibiciones temporales.
   - `jugar` admite `destino_final` opcional.

---

## 3. Incertidumbres y escalados registrados

| Punto | Certeza | Default aplicado | Dónde vive | Estado |
|---|---:|---|---|---|
| 2075: «al comienzo de la Vigilia» sin posesivo | media | Ambas Vigilias (propia y oponente) | `libertadores.json` (`2075.resolucion_talisman.momentos`) | ESCALADA (default aplicado) |
| 2229: ser Anulada por efecto oponente | media | No dispara su habilidad de Cementerio | `Game._anotar_movimiento_en_registros` (`es_regla`) | ESCALADA (default aplicado) |
| 2253: ambos Castillos con exactamente 1 carta | media | Orden literal (rival destierra primero → D17) | `efectos.mostrar_azar_castillos` | ESCALADA (default aplicado) |
