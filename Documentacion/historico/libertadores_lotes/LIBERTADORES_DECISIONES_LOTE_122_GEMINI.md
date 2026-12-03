# Decisiones de Reglas — Libertadores Lote 122 FINAL (Gemini)

**Fecha:** 2026-11-28  
**Rama:** `edicion-libertadores-Gemini`  
**Cartas del lote (6 — cierre 256/256):** `2018 Camahueto`, `2188 El Huáscar [FAQ]`, `2212 Kwányip`, `2223 Ta Kona [FAQ]`, `2225 Aho`, `2165 Peral Encantado`.  
**Fuentes:** texto literal del DAR + `Documentacion/jugabilidad/LIBERTADORES_FAQ_ACLARACIONES.md` + dictamen del subagente `especialista-libertadores`.

---

## 1. `#2018 Camahueto` (Aliado, Bestia, C:1 F:3)

- **Exhumar:** palabra clave impresa (`texto_flags`).
- **Activada 1/turno (`CONSERVADORA`, escalada → `AMB-351`):** condición Castillo propio ≥ 1 carta (`>0%`). Muestra desde el tope del Castillo (omitiendo `jugandose=True`, CP-039) hasta hallar 3 Aliados de distinto coste impreso o agotar el mazo:
  - 3 hallados: elige 1 a Mano, elige 1 de los 2 restantes a Cementerio, baraja el resto (incluyendo el 3.º Aliado y las demás reveladas).
  - 2 hallados: elige 1 a Mano, el otro va a Cementerio y baraja el resto.
  - 1 hallado: va a tu Mano (orden literal de la oración) y baraja el resto.
  - 0 hallados: solo baraja el Castillo.
- **Disparador `salida` (`CUBIERTA`, CP-056):** al salir del juego a cualquier zona, el oponente muestra toda su Mano (`jugandose=True` excluida) y el controlador elige 1 Talismán de ahí para Descartarlo al Cementerio oponente (si no hay Talismán, solo muestra).

## 2. `#2188 El Huáscar [FAQ]` (Arma, C:2)

- **Exhumar:** palabra clave impresa.
- **Continua portador (`FAQ normativo`):** *"El portador duplica su Fuerza"*. Según `LIBERTADORES_FAQ_ACLARACIONES.md`, los modificadores y la duplicación se aplican en orden cronológico (`orden` de `EfectoTemporal`, `orden_entrada` y `orden_anexion` de `CardInst`): bonos previos a El Huáscar se suman y se duplican; bonos posteriores NO se duplican. Cesa inmediatamente al salir El Huáscar, silenciarse o cambiar de portador.
- **Continua demás Aliados (`CUBIERTA`, CP-044):** `ambito: "aliados_propios"`, `requiere_tipo: "arma"`, `excluye_portador: true`, bono `+coste_en_juego` (`CONTADORES2["coste_propio_objetivo"]`).
- **ETB (`CUBIERTA`, CP-053):** ranura Paso A sobre cualquier Oro en juego → `no_agrupable(ventana="proximo_turno")` (turno ordinal `T+1`).
- **Activada 1/turno (`CUBIERTA`):** ranura `0..1` Arma o Tótem en juego (`de: "cualquiera"`) → `desterrar` + `robar(2)` (válida también eligiendo 0).

## 3. `#2212 Kwányip` (Aliado, Caballero/Guerrero/Héroe, C:2 F:4)

- **Inmunidades (`CUBIERTA`):** `["anular", "cancelar"]` (inmune a Anular al jugarse y a Cancelar sus habilidades).
- **Activada 1/Vigilia propia (`CONSERVADORA`, escalada → `AMB-352`):** `momentos: ["vigilia_propia"]`, `una_vez_por_turno: true`, condición `kwanyip_viable` (`≥1` portador propio libre y `≥1` objetivo Aliado o Tótem de coste ≤ 3 distinto del único portador). Convierte hasta 1 Aliado y hasta 1 Tótem de coste ≤ 3 (CP-044, propios o rivales) en Armas sin habilidad permanentes (`EXP_PERMANENTE`), gana su control y las porta en portadores propios libres distintos de la carta convertida (respetando límite de Armas por portador).
- **Activada de respuesta Paso D 1/turno (`CUBIERTA`, CP-079, D16/D27):** coste estricto `botar(2)` (no es daño) para prevenir que cualquier carta en juego (`de: "cualquiera"`) salga del juego (`salir_del_juego`).

## 4. `#2223 Ta Kona [FAQ]` (Talismán, C:0)

- **Momento (`FAQ normativo`):** jugable **solo** al comienzo del ataque de cualquiera de los dos jugadores (`momentos: ["ataque_inicio", "ataque_inicio_oponente"]`), no en Vigilia, Guerra, Bloqueo ni Fase Final.
- **Coste adicional B2 (`CUBIERTA`):** `coste_propio` con `efecto: "adicional"`, `+1` por cada Aliado controlado con tope `maximo: 3` (no descontable por reducciones B1).
- **Resolución diferida al final de la Batalla Mitológica (`FAQ normativo`):** al cerrarse la Batalla Mitológica actual (`_finalizar_batalla_y_continuar`), agrupa los Aliados propios en `LINEA_ATAQUE` (respetando `no_agrupable`) y, **solo si `jugador == st.turno_de`**, concede `+1` Batalla Mitológica adicional en el mismo turno (re-entra a `TP.INICIO_BATALLA` limpiando las ventanas de fase de batalla y expirando reglas de batalla). Si se jugó en la batalla oponente, agrupa tus Aliados sin conceder batalla adicional.

## 5. `#2225 Aho` (Arma, C:2)

- **Exhumar:** palabra clave impresa.
- **Continua + restricción de portador (`CUBIERTA`):** `+3` Fuerza y `prohibe: "ser_afectado"` con `fuentes_bloqueadas: "aliado_oponente"` (`requiere_tipo: "arma"`).
- **Activada 1/turno (`CUBIERTA`, D17):** objetivo obligatorio Paso A Aliado o Tótem en juego → `desterrar` objetivo + `desterrar_tope_castillo_elegido(n=5)` (elige Castillo propio o rival; no es daño; D17 si se vacía).
- **Reemplazo cuando el portador fuera a salir del juego (`CONSERVADORA`, escalada → `AMB-353`):** gancho en línea en `GameState._arrastrar_armas` (solo en salidas reales `portador_a_cementerio`/`portador_sale_de_juego`, NO cuando el portador es convertido en mesa): si existe otro Aliado propio legal con capacidad, el controlador elige entre (0) subir Aho a la Mano de su dueño o (1) `cambiar_portador`; si no hay otro portador legal, Aho sube automáticamente a la Mano de su dueño.

## 6. `#2165 Peral Encantado` (Oro)

- **Origen desde Cementerio (`CUBIERTA`, AMB-132):** `jugable_desde: ["cementerio"]` (usa el cupo normal de 1 Oro de Vigilia a Reserva de Oro).
- **ETB (`CUBIERTA`, CP-039):** `mostrar` desde el tope del Castillo con `requisitos: [{"filtro": "oro_con_habilidad", "n": 1}, {"filtro": "oro_sin_habilidad", "n": 1}]`, `destino: "mano"`, `barajar_resto: true`. Resuelve en la medida de lo posible en pool puro Libertadores (donde los 29 Oros tienen texto impreso) y completo cuando coexiste un Oro sin habilidad (cross-edition / sin texto).
