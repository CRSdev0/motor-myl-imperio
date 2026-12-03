# ARMAS-FINAL.1 — Silencio del portador y continuas de Armas

**Estado:** corregido y verificado.

## 1. Defecto original

Cuando un efecto hacía que **solo el Aliado** perdiera sus habilidades, el
motor eliminaba también las palabras clave que le seguían concediendo sus
Armas no silenciadas. La Fuerza continuaba aplicándose, así que el mismo Arma
se aplicaba parcialmente.

Reproducción con cartas reales:

| Escenario | #141 Fuerza | #141 Indesterrable | #171 Imbloqueable / Indestructible / Indesterrable |
|---|---:|---:|---:|
| Sin alteraciones | 4 | Sí | Sí / Sí / Sí |
| Aliado pierde sus habilidades | 4 | **No** | **No / No / No** |
| Arma pierde sus habilidades | 3 | No | No / No / No |
| Aliado no puede ganar habilidades | 4 | No | No / No / No |

## 2. Causa técnica

`continuas.keywords_con_auras()` tenía una salida temprana cuando el objetivo
estaba silenciado. Esa salida solo conservaba las keywords de conversión
(`EFECTO_KEYWORDS` con `origen="conversion"`) y no recorría las auras externas.

En cambio, `Game.fuerza_efectiva()` sí recorría `auras_que_afectan()` y sumaba
la Fuerza del Arma aunque el portador estuviera silenciado. De ahí la
asimetría: Fuerza del Arma sí, keyword del Arma no.

## 3. Corrección

### `myl/engine/continuas.py`

En la rama de silencio de `keywords_con_auras()`:

- se siguen excluyendo las keywords **propias** (`keywords_efectivas(inst)`);
- se conservan las keywords de conversión que ya sobrevivían al silencio;
- se incorporan las keywords de auras externas cuya fuente sea un **Arma** y no
  esté silenciada;
- se respeta `prohibe_ganar_habilidades`: si existe, las keywords externas del
  Arma quedan bloqueadas, pero la Fuerza independiente sigue aplicándose;
- se conserva `keywords_quitadas(inst)`.

El filtro se limita a Armas para no alterar el comportamiento ya aceptado de
auras de Aliados/Tótems sobre un objetivo silenciado.

### Distinción de origen del silencio

Para no ampliar el alcance a C2-D4:

- `E.perder_habilidad` marca su efecto de silencio con
  `origen="perder_habilidad"` (`efectos._silenciar_cartas`).
- `entrada_sin_habilidad` marca el suyo con `origen="entrada_sin_habilidad"`
  (`state._aplicar_entradas_sin_habilidad`).
- `keywords_con_auras` solo incorpora auras de Armas cuando el silencio
  proviene de `perder_habilidad`.

Así se conserva el comportamiento anterior de entrada sin habilidad,
conversiones y silencios continuos.

## 4. Resultados después de la corrección

| Escenario | #141 Fuerza | #141 Indesterrable | #171 Imbloqueable / Indestructible / Indesterrable |
|---|---:|---:|---:|
| Sin alteraciones | 4 | Sí | Sí / Sí / Sí |
| Aliado pierde sus habilidades | 4 | **Sí** | **Sí / Sí / Sí** |
| Arma pierde sus habilidades | 3 | No | No / No / No |
| Aliado no puede ganar habilidades | 4 | No | No / No / No |

Además:

- con silencio del Aliado + `prohibe="ganar_habilidad"` externo, las keywords
  del Arma se bloquean; al retirar solo la prohibición vuelven aunque el
  Aliado siga silenciado;
- al salir el Arma no quedan bonificaciones fantasma;
- al terminar el silencio, el Aliado recupera sus habilidades propias y
  conserva las del Arma, sin duplicar Fuerza ni keywords;
- una keyword impresa y otra concedida por el Arma se distinguen: al silenciar
  al Aliado se pierde la impresa y se conserva la del Arma;
- si dos fuentes conceden la misma keyword, el resultado depende de la fuente
  que permanezca.

## 5. Pruebas

Nueva suite `tests/test_armas_silencio_p1.py`: **14/14 pruebas**.

Cubre los contratos A-F:

- A: silencio del Aliado con #141 y #171.
- B: silencio del Arma con #141 y #171, conservando las habilidades impresas
  del Aliado.
- C: prohibición de ganar habilidades con Fuerza independiente y reanudación.
- D: silencio + prohibición externa; retirar solo la prohibición reactiva el
  Arma.
- E: desaparición del Arma sin bonificaciones fantasma.
- F: recuperación de habilidades propias y continuidad de las del Arma.
- Origen de keywords: impresa vs concedida; misma keyword desde dos fuentes.

La suite se añadió a `tests/run_all.py`.

## 6. Regresiones

Suites dirigidas ejecutadas, además de la nueva:

- `test_silenciar`
- `test_cartas_F3_silenciar`
- `test_c_bloque_aceptados`
- `test_portar_armas_ab`
- `test_portar_armas_b5`
- `test_c5a_lote`
- `test_cam`
- `test_convertir`
- `test_control_ganar`
- `test_armadura_celestial`
- `test_cartas_oleada1_continuas`
- `test_auditoria_habilidades_catalogo`
- `test_auditoria_habilidades`
- `test_c256_cannon_helios`, `test_espada_divina`, `test_espada_orden`
- `test_cartas_oleada3_fuerza`, `test_cartas_oleada3_dano`,
  `test_cartas_oleada3_trigmov`, `test_garras_demonio`,
  `test_daga_del_bandido`
- `test_programas` (2701 aserciones, 0 fallos)
- `test_arrastre_armas` (35 aserciones, 0 fallos)
- `test_salida_apnap` (11/11)
- `test_costes` (242 aserciones, 0 fallos)

Regresión completa:

- **L3:** `python tests/run_all.py --perfil lote --jobs 6` → **312/312 suites**,
  1205,9 s.
- **L4:** `python tests/run_all.py --perfil completo --jobs 10` → **313/313
  suites**, 3118,3 s.

## 7. Limitaciones

- La corrección se limita a silencios producidos por `E.perder_habilidad`.
- Entrada sin habilidad, conversiones y silencios continuos conservan el
  comportamiento anterior; sus combinaciones siguen dentro de C2-D4.
- Las auras de Aliados/Tótems sobre un objetivo silenciado conservan el
  comportamiento previo; no se reinterpretan en este lote.
