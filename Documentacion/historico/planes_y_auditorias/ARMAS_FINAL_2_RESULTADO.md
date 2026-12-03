# ARMAS-FINAL.2 — Silencio continuo y continuas de Armas

**Estado:** corregido y verificado.

## 1. Defecto original

ARMAS-FINAL.1 corrigió el caso de `E.perder_habilidad`, pero mantuvo una
condición basada en el origen técnico del silencio: solo conservaba las
keywords de Armas si el efecto temporal tenía
`datos["origen"] = "perder_habilidad"`.

Eso dejaba fuera los silencios continuos. Reproducción con #191 Malleus
Maleficarum en la Reserva de Oro, nombrando a #088 Matusalén, que porta #141
Armadura Celestial:

| Momento | Fuerza | Indesterrable |
|---|---:|---:|
| Sin silencio | 4 | Sí |
| #191 activo | 4 | **No** |
| #191 abandona la Reserva | 4 | Sí |

Con #171 Alas de Ángel el mismo patrón eliminaba Imbloqueable, Indestructible
e Indesterrable, aunque el Arma seguía en juego y no silenciada.

## 2. Causa técnica

`continuas.keywords_con_auras()` usaba el origen del silencio para decidir si
las auras externas de Armas seguían aplicando. El silencio continuo de #191 se
calcula en `_estado_silencio_calc()` a partir de
`cont:malleus_silencia_nombrada` y no crea un `EFECTO_SILENCIO` con
`origen="perder_habilidad"`.

Por eso la función retornaba por la rama antigua y omitía las auras de Arma,
mientras `Game.fuerza_efectiva()` seguía sumando la Fuerza del Arma. Otra vez:
Fuerza sí, keywords no.

El error conceptual era depender de **quién creó el silencio** en lugar de
distinguir entre:

- habilidades propias de la carta;
- habilidades concedidas externamente;
- habilidades de fuentes silenciadas;
- entrada sin habilidad;
- conversión a “sin habilidad”;
- prohibición de ganar habilidades.

## 3. Corrección semántica

`continuas.keywords_con_auras()` ahora distingue por la **naturaleza del
silencio**, no por el nombre de la carta ni por el evento concreto:

- Si el Aliado está silenciado por una pérdida ordinaria de habilidades
  (puntual, continua o por nombre), se conservan las keywords de Armas
  externas no silenciadas.
- No se incorporan `keywords_efectivas(inst)`: la caja propia sigue perdida.
- Solo se excluyen las auras de Armas cuando **todos** los efectos de silencio
  son de entrada sin habilidad o de conversión, que conservan el
  comportamiento anterior de C2-D4.
- `prohibe_ganar_habilidades` sigue bloqueando las keywords externas.
- `keywords_quitadas(inst)` sigue teniendo prioridad.

Para distinguir entrada y conversión:

- `entrada_sin_habilidad` marca su `EFECTO_SILENCIO` con
  `origen="entrada_sin_habilidad"`.
- `convertir` marca el suyo con `origen="conversion"` tanto en
  `state.convertir()` como en `_convertir_cartas()`.
- `E.perder_habilidad` conserva su marca `origen="perder_habilidad"`, pero la
  decisión ya no depende de ella.

No se añadió ninguna excepción por carta, por identificador de continua ni por
ubicación de la fuente.

## 4. Resultados

### #191 + #141

| Momento | Fuerza | Indesterrable |
|---|---:|---:|
| Sin silencio | 4 | Sí |
| Silencio continuo de #191 | 4 | **Sí** |
| #191 abandona la Reserva | 4 | Sí |

### #191 + #171

| Momento | Fuerza | Imbloqueable | Indestructible | Indesterrable |
|---|---:|---:|---:|---:|
| Sin silencio | 3 | Sí | Sí | Sí |
| Silencio continuo de #191 | 3 | **Sí** | **Sí** | **Sí** |
| #191 abandona la Reserva | 3 | Sí | Sí | Sí |

### Otros contratos

- **Silencio puntual:** sigue conservando Fuerza y keywords del Arma.
- **Silencio del Arma:** el Arma deja de conceder Fuerza y keywords; las
  habilidades propias del Aliado no se tocan.
- **Prohibición de ganar habilidades:** bloquea las keywords del Arma; la
  Fuerza independiente sigue; al retirar la prohibición vuelven las keywords.
- **Fuente del Arma que sale:** desaparecen sus bonificaciones; el Aliado
  conserva el silencio y no recupera sus habilidades propias.
- **Recuperación:** al desaparecer el silencio o la prohibición, las
  habilidades propias y las del Arma se recomponen sin duplicar Fuerza ni
  keywords.
- **Keyword impresa vs concedida:** la impresa desaparece con el silencio; la
  del Arma permanece.
- **Misma keyword desde dos fuentes:** al retirar el Arma desaparece la
  contribución externa; al retirar el silencio vuelve la impresa.

## 5. Pruebas

`tests/test_armas_silencio_p1.py`: **20/20 pruebas**.

Incluye los contratos A-H:

- A: silencio puntual con #141 y #171.
- B: silencio continuo de #191 con #141 y #171.
- C: varias keywords con #171.
- D: silencio del Arma.
- E: silencio continuo + prohibición externa de ganar habilidades.
- F: salida del Arma mientras el Aliado sigue silenciado.
- G: keyword impresa vs concedida.
- H: misma keyword desde dos fuentes.

La suite ya estaba registrada en `tests/run_all.py` desde ARMAS-FINAL.1.

Suites dirigidas verificadas:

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
- `test_c256_cannon_helios`
- `test_espada_divina`
- `test_espada_orden`
- `test_cartas_oleada3_fuerza`
- `test_cartas_oleada3_dano`
- `test_cartas_oleada3_trigmov`
- `test_garras_demonio`
- `test_daga_del_bandido`
- `test_programas`: 2701 aserciones, 0 fallos.
- `test_arrastre_armas`: 35 aserciones, 0 fallos.
- `test_salida_apnap`: 11/11.
- `test_costes`: 242 aserciones, 0 fallos.

Regresión completa:

- **L3:** 312/312 suites, 1369,9 s.
- **L4:** 313/313 suites, 3452,4 s.

## 6. Limitaciones

- Entrada sin habilidad y conversión conservan su comportamiento anterior.
- Las combinaciones simultáneas de conversión/entrada con un silencio
  continuo adicional pertenecen a C2-D4 y no se ampliaron aquí.
- Las auras de Aliados/Tótems sobre un objetivo silenciado conservan su
  comportamiento aceptado; la corrección se limita a Armas.
- No se implementó C4-D3 ni otras mejoras opcionales.
