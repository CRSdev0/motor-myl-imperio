# 04 — Reglas del juego: qué está implementado

## Fuentes

| Fuente | Qué es | Estado |
|---|---|---|
| `docs/dar/secciones/` | DAR oficial, abril 2026, por secciones | solo reglas, no cartas |
| `Especialista/fe_de_erratas_extracted.txt` | Fe de Erratas, mayo 2026 | disponible |
| `docs/dar/dictamen_02_continuas_activadas.md` | dictamen del especialista sobre D7–D16 | aplicado |
| `datos/programas/*.json` | **qué hace cada carta programada** | 15 entradas; solo #073 figura como carta completa |
| `imagenes_vigilantes/` | el texto impreso | **fuente de verdad** |

## Componentes implementados de las fases 1–7

### Turnos y zonas
- Las 9 zonas del juego, con `ZONAS_ORDEN` y `_ATTR` como única definición.
- Poner un Oro de la mano a la Reserva es la **primera acción** de Vigilia, y una
  acción propia (`CERRAR_VENTANA_ORO`).
- Cambio de zona limpia `habilidades_usadas` (copia distinta, Glosario "Copia").
- Agrupación: un Aliado solo ataca si llevaba un turno en juego, salvo Furia
  (DAR C1c).

### Castigo y daño
- **Botar** es daño al Castillo, desde el tope y resuelto de una en una. No es robo ni
  descarte. Golpear tu propio Castillo te descuenta a ti, para que el auto-daño no pueda
  colarse como error.
- **Escudos de Daño:** si una carta botada por daño (`es_dano=True`, tanto en combate como
  por efecto) contiene la cláusula «dejas de Botar cartas», se desvía a `Zone.DESTIERRO`
  y extingue de inmediato el daño restante. Si se bota como coste, no es por daño y va
  al Cementerio normalmente.
- El daño enviado al Destierro (Segundo Sello #140, Carro Egipcio #186) no toca el
  Cementerio, pero vacía el Castillo igualmente y culmina en derrota inmediata al llegar a 0.
- La asignación de daño en combate es **simultánea** para todos los atacantes: se suma y
  pasa como un solo paquete resuelto carta por carta.

### Palabras clave
- `Indestructible` → no va al Cementerio.
- `Indesterrable` → no va al Destierro.
- Imbloqueable, Furia, Exhumar, Única, y las keywords de **raza adquirida**
  (Azi, Bandido, Titán), que cambian la Raza "en todas las Zonas".

### Coste
- Los Oros no tienen coste 0: se pagan moviéndose de la Reserva al Oro Pagado.
- El **Oro virtual** se gasta primero, se genera por efecto y expira en la Fase
  Final. Nunca es una carta física (Glosario "Generar").
- Los costes no-Oro se pagan al 100%, y hay un tipo de coste que **deja
  referencia** (grimorio: "Baraja una carta de tu mano").

### Habilidades disparadas
- ETB, disparo de ataque, salida de juego, descarte y ventanas de fase.
- Un disparador tiene su propio ciclo de 5 pasos y una ventana de respuesta (DAR 7.3).
- **Cancelar** afecta a la habilidad, **Anular** a la carta que se juega. No son
  sinónimos: una carta Anulada va al Cementerio sin efecto, y su ETB nunca
  dispara; una habilidad Cancelada no se resuelve, pero la carta **permanece**.

### Habilidades continuas
- Auras sin estado, consultadas al instante.
- Ámbitos: `aliados_propios` ("tus Aliados") y `solo_fuente` ("Gana X").
- **Restricciones** aparte de las auras, con el campo `prohibe` que distingue
  activar de disparar.

## Programas de carta

`datos/programas/*.json` contiene **36 entradas de carta** con programas, restricciones
o activadas. Solo **#073 Dagon** está marcada `completo_carta: true`; las otras 35 no están
completas como carta aunque sus habilidades declaradas estén completas y probadas.
Entre las conexiones de catálogo están:
- **`robar` Nivel 1 (8 cartas):** #091 Lilith, #112 Diadema Angelical, #156 Yomiel,
  #171 Alas de Ángel, #253 Arpa de David, #256 y #294 Cañón Helios, y #282 Guerrillero Rodríguez.
- **`robar` Nivel 2 (2 cartas):** #202 Xanadú (condición $\ge 2$ Tótems) e #265 Incensario Seráfico
  (coste de 1 Oro).
- **`botar` (6 cartas conectadas + certificación de escudo):** #0172 Garras de Demonio (salida),
  #0257 Carcosa (salida), #0170 Daga del Bandido (ETB cada_jugador), #0009 y #0027 Satanás
  (descarte desde Mano), #0182 Príncipe Ur Nammu (activada Vigilia con cálculo dinámico), y #0281
  Diadema Celestial (con su escudo de daño certificado a nivel de motor).
- **`mostrar`, `mirar` y `repartir`:** #025 Trono del Cielo, #046, #064, #285, #053, #217,
  #221, #234, #284 y #121 Tanin.

El JSON indica en cada carta qué cláusulas siguen pendientes. Un constructor o verbo implementado
no ejecuta automáticamente el texto de las cartas sin programa.

## Detalles de implementación que conviene conocer

### El ETB se dispara una vez por evento, en un solo sitio

`Game._registrar_y_disparar_etb()` es el punto único, usado por `_jugar_carta` y
por `_poner_oro`. Si el ETB viviera dentro de "jugar", los Oros no dispararían
nunca.

### El ataque se dispara en la declaración, no al resolver

`_declarar_ataque` dispara el ETB de ataque inmediatamente. Motivo: un Aliado
puede ser **bloqueado** y no hacer daño, pero **ataca** igualmente. "Cuando ataca"
y "cuando hace daño" son disparadores distintos. Y no consume el límite de una vez por turno.

### El registro de disparadores se generalizó

`registrar_habilidades_de()` acepta `EVENTOS_CONOCIDOS` (`etb`, `ataque`, `descarte`,
`salida`, `jugada_sin_coste`). Un evento desconocido **no se registra en silencio**:
se avisa por el log, para que la carta se vea incompleta y no muda.

## Lo que no está implementado

| Sistema | Estado | Nota |
|---|---|---|
| Ventana de respuesta A–E | **no** | 37 cartas del pool la mencionan: 14 son restricciones estáticas, **23 necesitarían el hook real** |
| Habilidades activadas | **parcial** | hay infraestructura; muchas activadas de cartas siguen sin programa o integración completa |
| Acciones de elección | **sí** | los tres tipos: opción, cartas y orden sucesivo; el efecto **suspende**, el turno para, el jugador contesta y el efecto sigue |
| Menús y juego de Talismanes | **parcial** | la composición genérica no equivale a conectar sus cartas; jugar Talismanes ordinarios sin objetivos desde la Mano está implementado desde F1 etapa 1 (fixtures, sin catálogo); objetivos, Paso D/Guerra, `anular` y `cancelar` siguen pendientes (F1 etapas 2-7) |
| Mirar | **parcial** | Soporta Castillo propio/rival y Mano rival en privado; destinos Mano/Cementerio/fondo, barajado explícito del resto, reparto libre Tope/Fondo y bloqueo de #262. #025, #046, #064 y #285 conectan sus cláusulas cubiertas. Otras cartas, respuestas y restricciones siguen pendientes. No baraja implícitamente |
| Habilidad de "perder su habilidad" | **no** | la necesita la activada de Tetramorfo |

## Defaults declarados

Un `NO DETERMINADO POR EL DAR` se implementa con el valor más conservador
posible, **declarado en los datos y fijado con un test**:

| Duda | Default | Dónde está |
|---|---|---|
| D7.2: alcance de "mientras atacan" | +1 Fuerza a todos tus Aliados; la protección solo mientras atacan | `datos/programas/base.json` + `test_continuas.py` |
| D8.1: "a menos que" | coste opcional, no habilidad activada | pendiente de implementar |
| D9.2: Fuerza dinámica | se evalúa en el instante, no se congela al declarar | `Game.fuerza_efectiva` |
| D21.1: "Oro Azi" | cuenta **nombres únicos** distintos de Oros Azi, no las cartas | `contar_oro_azi` |
| Búsqueda sin selección previa | si hay más candidatas de las que pide, **pregunta**; si hay las justas, las coge | `buscar_castillo` |
| "hasta N" | pregunta cuántas (0..N) y **respeta el 0** | `_aplicar_paso`, op `hasta` |
