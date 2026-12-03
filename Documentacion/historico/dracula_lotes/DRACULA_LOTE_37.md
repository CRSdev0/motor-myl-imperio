# Lote 37 de Drácula — seis cartas sin cambios de motor

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1038 | Ángel Barachiel | 2 | 5 |
| 1051 | Pricolici | 3 | 4 |
| 1036 | Dr. Jack Seward | 2 | 5 |
| 1205 | Castillo de Karnstein | 3 | 5 |
| 1010 | Alucard | 2 | 4 |
| 1100 | Mortaja | 2 | 3 |

Balance: **6 completas nuevas**, **14 cláusulas** y **26 pruebas** en
`tests/test_lote_dracula_38.py`.

## Sin cambios de motor

El lote se implementa con primitivas ya existentes: `alguna`, `poner_en_juego`
con conversión, `cartas_oponentes` + `silencia`, `restricciones`,
`repartir`, `suma_coste_max`, `jugar` con reducción, `entrada`/`etb` y
`barajar_todas`.

## Cartas

- **#1038 Ángel Barachiel:** coste reducido con Tótem de coste 1 o más y sin
  Aliados; ETB convierte el tope del Castillo elegido en Oro sin habilidad en
  el Oro Pagado; una vez por turno descarta un Tótem para robar.
- **#1051 Pricolici:** ETB opcional que juega un Aliado del Cementerio con
  reducción de 1 Oro (mínimo 0); el Cementerio oponente pierde habilidades y no
  puede barajarse.
- **#1036 Dr. Jack Seward:** ETB que destruye a los Aliados oponentes si
  controlas Armas o jugaste Armas en tu turno anterior; activada de Oro para
  Armas o reparto de hasta cuatro cartas de los Cementerios + robo.
- **#1205 Castillo de Karnstein:** Exhumar; una vez por turno, cuando este u
  otro Tótem entra bajo tu control, destierra hasta una carta no Oro y roba
  dos; puede Destruirse para Anular una carta jugada en tu turno.
- **#1010 Alucard:** Exhumar; una vez por turno destierra cinco del tope rival
  o hasta dos cartas en juego cuyos costes sumen 3 o menos; otra vez por turno
  juega una carta no Talismán del Destierro rival con reducción 1/mínimo 1.
- **#1100 Mortaja:** Baraja todos los Aliados en juego; desde la Mano puede
  pagar un Oro, ponerse al fondo de su Castillo y subir hasta dos cartas no
  Talismán del Cementerio a la Mano.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_38
  Ran 26 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 114 completas | 0 parciales | 126 pendientes
  236 cláusulas | 431 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
  40/40 suites | pared 1,4 s

python tests/run_all.py --perfil lote --jobs 6
  355/355 suites | pared 336,3 s (EXIT=0)
```

No se ejecuta L4 porque **no se modificó `myl/engine/*`**; el cierre del lote se
verifica con L3 y las suites dirigidas.
