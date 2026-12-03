# F4 oleada 3 / D.FILTRO: filtros declarativos y selección por suma de costes (2026-11-02)

Pieza `D.FILTRO`. Estado: **base hecha** (Fuerza 0, con Furia, suma de costes);
quedan «tipo elegido» y «todas las copias» con sus cartas.

## 1. Qué se añadió

- **`fuerza_0` / `fuerza_0_o_menos`** (`filtros.py`): leen la **Fuerza efectiva**
  de la instancia (`Game.fuerza_efectiva`), no la impresa. Sin partida o
  instancia fallan cerrado.
- **`con_furia`**: lee las **keywords efectivas** (`continuas.keywords_con_auras`),
  de modo que cuenta la Furia impresa y la concedida por un efecto.
- **`cuando.filtro` en entradas**: `_entrada_cumple_cuando` aplica el filtro a la
  carta que ENTRA (antes solo se aplicaba en `talisman_resuelto`). Habilita
  «cuando un Aliado con Furia entra en juego» (#145).
- **`suma_coste_max`** en `objetivos_declaracion`: entero no negativo. La
  elección se valida en `_eleccion_objetivos_valida` (Paso A) y se revalida en
  `_validar_capturas_declaradas` (declaración). La suma usa el coste **efectivo**
  en juego (`coste_en_juego`) y el impreso fuera; un Oro vale 0.
- Las restricciones con `filtro: {fuerza_max: 0}` ya funcionaban
  (`restricciones_sobre` con `permitir_fuerza`): #079 las usa para atacar,
  bloquear y activar.

## 2. Cartas conectadas

| Carta | Estado | Cláusulas |
|---|---|---|
| #079 Gadriel | **completa** | ETB opcional: buscar un Aliado en el Castillo y jugarlo con −1 (mínimo 1); restricciones de Fuerza 0: no atacar, no bloquear, no activar. |
| #145 Llave del Abismo | **completa** | Disparada de entrada con `cuando.filtro: con_furia` (sin límite por turno) → el oponente Bota 1; continua +1 Fuerza e Indestructible. |
| #029 Gran Dragón | parcial | «Cuando entra en juego o ataca, Baraja hasta dos cartas cuyos costes sumen 3 o menos» (`suma_coste_max: 3`). Faltan mirar Mano/Oro y Fuerza por Oros. |
| #252 Torre de Babel | parcial | ETB: elegir cartas cuya suma sea ≤4, pierden su habilidad y son Barajadas. Falta la activada de Cementerios. |
| #264 Lanza de Exorcista | parcial | Portador +3/Furia/Imbloqueable y activada «Destierra cartas oponentes cuyos costes sumen hasta 3». Falta la Fase Final. |

## 3. Pendiente

- **Tipo elegido** (#168 Purificar Alma): se puede modelar con
  `modos_declaracion` (un modo por tipo) sin estado nuevo; falta decidir el
  reparto «Baraja y/o Destierra todas las del tipo».
- **«Todas sus copias»** (#220 Grimorio): filtro de copias por nombre y
  destierro de todas en el Castillo oponente.
- **#107/#122/#287/#145 restantes**: #107 y #122 dependen de reglas globales de
  Fuerza 0 y del coste pagado; #287 de elegir entre modos con suma 3.
- **#029/#252/#264** tienen cláusulas de otras piezas (Mano/Oro, Fase Final,
  activadas de Cementerio).

## 4. Pruebas

`tests/test_filtro_declarativo.py` (13):

- filtros `fuerza_0`, `fuerza_0_o_menos` y `con_furia` (impresa y concedida);
- #145: entrada con Furia → Bota; aura +1/Indestructible;
- #079: Fuerza 0 no ataca/bloquea/activa y ETB de búsqueda con reducción;
- #029: suma 3 aceptada y suma 5 rechazada;
- #252: silencio + Barajar con suma ≤4;
- #264: destierro de oponentes con suma ≤3 y portador +3/Furia.

Verificación dirigida: `test_programas` 1818, `test_filtros` 211,
`test_costes` 235, `test_paso_d` 73/73 (huellas sin regenerar), reimpresiones OK.
Catálogo: **207 con entrada / 113 completas**.

## 5. Dudas

- **AMB-021**: la suma de costes usa el coste efectivo en juego y el impreso
  fuera; un Oro vale 0.
- **AMB-022**: `con_furia` cuenta la Furia efectiva (impresa o concedida).
- **AMB-023**: una selección cuya suma exceda el máximo se rechaza; no se
  recorta en silencio.
