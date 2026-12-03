# F4 oleada 3 / D.CONTCEM: cartas que actúan desde el Cementerio (2026-11-03)

Pieza `D.CONTCEM`. Estado: **C1 y C2 hechos (2026-11-03)**; #058, #103 y #117
completas. Orden en `F4_oleada3_estado.md` §4.

## 1. Qué pide el texto

Nueve diseños declaran una cláusula «Si está en tu Cementerio…»:

| Carta | Cláusula desde el Cementerio |
|---|---|
| #058 El Dragón Emerge | Tus Aliados de coste 3 o más ganan 1 de Fuerza. |
| #062 Quinto Sello | No se pueden poner en juego más de cinco Aliados por turno. |
| #070 Danel | Los Talismanes puestos en el Cementerio este turno no tienen habilidad (parte de una activada). |
| #103 Ascenso de Enoc | Tus Aliados en juego no pueden perder la habilidad. |
| #117 La Bestia | Tus Aliados no pueden perder su habilidad por Talismanes oponentes. |
| #140 Segundo Sello | Los Sello en tu Cementerio no pueden ser Desterrados. |
| #169 Primer Sello | El daño de tus Sello no puede ser reducido. |
| #273 Pecado Original | Cuando un Aliado entra bajo el control del oponente, Destierra del tope de su Castillo; hasta 3 veces por turno. |
| #045 Libro de Enoc | Ya implementada su parte de Oro Pagado; su pendiente es la Reserva, no el Cementerio. |

## 2. Contrato técnico

1. **Fuente en el Cementerio.** Una declaración (continua, restricción o
   disparada) puede llevar `zona: "cementerio"`; el motor la activa solo
   mientras la copia fuente esté en el Cementerio de su dueño.
2. **Consultas.** `continuas.auras_de` y `continuas.restricciones_activas`
   recorren hoy solo cartas en juego. Se amplían para incluir fuentes en
   Cementerio cuando la declaración declara esa zona, sin alterar el
   comportamiento de las declaraciones normales.
3. **Silencio.** Una carta en el Cementerio no tiene habilidades activas
   ordinarias, pero estas cláusulas son excepciones textuales: se leen si la
   copia está en el Cementerio y no está silenciada por un efecto específico.
4. **Protección fuera de juego.** `prohibido_por_verbo` solo protege en juego.
   #140 necesita una consulta específica para `ser_desterrado` sobre cartas en
   el Cementerio.
5. **Disparadas desde el Cementerio.** Ya existe `zona: cementerio` para
   activadas/disparadas (F3 8C-2); #273 usa ese cauce con límite 3/turno.
6. **Modificador de daño.** #169 necesita que la reducción de daño consulte la
   fuente en el Cementerio; se conectará con `D.DANO`.

## 3. Ambigüedades

- **AMB-035** — ¿Una continua desde el Cementerio sigue activa si la carta se
  baraja y vuelve al Cementerio el mismo turno? Default: sí, es una copia
  nueva y la cláusula se reevalúa; no se conserva ningún estado.
- **AMB-036** — ¿El límite de #062 (`cinco Aliados por turno`) cuenta los que
  entraron antes de que el Sello estuviera en el Cementerio? Default: cuenta
  todo el turno; es una restricción global, no un contador desde la entrada.

## 4. Encargos

1. **C1 — Fuentes en Cementerio.** Hecho: `_Declaracion.zona` y
   `restricciones_activas`/`_auras_de_calc` incluyen copias en el Cementerio
   solo cuando la declaración declara `zona: cementerio`. Añadido
   `fuentes_bloqueadas` (#117: «por Talismanes oponentes»).
2. **C2 — #058/#103/#117.** Hecho: las tres cartas completas.
   - #117 La Bestia: Furia, descarte para dar Furia, restricción desde el
     Cementerio solo contra Talismanes oponentes.
   - #058 El Dragón Emerge: Talismán que busca un Aliado de coste 3+ y lo juega
     con −1 Oro; `no_anulable` y `no_cancelable` (estado temporal
     `no_cancelable`, consultado por `puede_cancelar_marco`); continua desde el
     Cementerio con `filtro: {coste_min: 3}`.
   - #103 Ascenso de Enoc: Talismán con `momentos: [cualquier_fase]`, baraja
     hasta una carta sin habilidad no-Oro (`sin_habilidad_no_oro`) y muestra
     hasta dos Aliados del tope; restricción desde el Cementerio.
3. **C3 — #140 y #169.** Hecho:
   - #169 Primer Sello **completa**: Talismán (busca un Sello, el oponente Bota
     una carta más una por cada otro Sello jugado este turno vía cantidad
     dinámica `historial`) y restricción desde el Cementerio
     `reducir_dano_sello`, consultada por `Game.dano_de_fuente_no_reducible`,
     que impide que el Escudo de Daño reduzca el daño de tus Sello.
   - #140 Segundo Sello **completa**: además de la cláusula desde el Cementerio
     (`objetivo_zona: cementerio`, `ser_desterrado` sobre Sellos en el
     Cementerio, consultada por `_estado_destierro` para cartas fuera del
     juego), su Talismán tiene dos modos (`elige: 1`): A) hasta dos Aliados
     ganan 2 de Fuerza y su daño de combate va al Destierro este turno; B) el
     daño directo de tus Sello aumenta en 1 este turno (verbo
     `aumentar_dano_sello`, leído por `Game.bonus_dano_fuente` en
     `efectos.botar`, caduca en el paso c). En ambos modos se busca un Sello.
4. **C4 — #273.** Hecho: Talismán (barajar hasta dos no-Oro y buscar dos del
   Castillo) y disparada desde el Cementerio (`evento: entrada`,
   `desde_zonas: ["Cementerio"]`, `cuando: {filtro: aliado, jugador: rival}`,
   `veces_por_turno: 3`) que destierra el tope del Castillo oponente. La
   comparación de `desde_zonas` es ahora insensible a mayúsculas.
5. **C5 — #062/#070.** Restos que dependen de otras piezas (D.COSTE, D.CANT).

Cada encargo: test por cláusula, suite de la carta, `test_paso_d` si toca
huellas y L3; L4 al cerrar la pieza.
