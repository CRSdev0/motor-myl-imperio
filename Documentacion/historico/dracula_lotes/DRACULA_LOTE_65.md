# Lote 65 de Drácula — No Más Magia y Zhong Kui

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1119 | No Más Magia | 2 | 8 |
| 1183 | Zhong Kui | 2 | 5 |

Balance: **2 completas nuevas**, **4 cláusulas** y **13 pruebas** en
`tests/test_lote_dracula_65.py`, con **cambios de motor acotados**.

## Interpretaciones

Dictamen del especialista, registrado como criterio interpretativo:

- Las condiciones de una misma cláusula son **OR** y suman **+1 una sola vez**.
- Un Talismán jugado sin pagar cuesta **+1**, no +2.
- «Coste 0» se toma como **coste impreso 0**; una reducción B1 que deje el coste
  en 0 no convierte la carta en «de coste 0».
- El recargo alcanza a **ambos jugadores** y solo a **jugar** (también jugadas
  gratuitas por efecto), no a `poner_en_juego`.

## Implementación

- **Motor:** `modificar_coste` admite `duracion` `turno`,
  `proximo_turno_propio` y `permanente`, y el predicado `jugada`
  (`sin_pagar_coste`, `talisman_o_sin_pagar_coste`,
  `sin_pagar_coste_o_coste_0_o_talisman`). `_coste_adicional_temporal` respeta
  vencimiento y predicado; `coste_adicional_total` propaga `sin_pagar_coste`.
- **#1119:** solo desde Mano y coste impreso; se destierra; crea un recargo
  permanente global para Talismanes o cartas sin pagar su coste.
- **#1183:** aplica primero el recargo temporal (hasta tu próximo turno) y
  después busca y juega un Arma o Tótem con `-1 Oro`, mínimo 0.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_65
  Ran 13 tests ... OK

Dirigidas (lotes 65 y 64, terreno y cobertura)
  Ran 38 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 159 completas | 0 parciales | 81 pendientes
  334 cláusulas | 723 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  67/67 suites | pared 3,2 s

python tests/run_all.py --perfil lote --jobs 6
  382/382 suites | pared 348,0 s (EXIT=0)
  (aviso de tiempos en fuzz: 19,8 s -> 23,4 s, +18 %)

python tests/run_all.py --perfil completo --jobs 10
  383/383 suites | suma 2339,4 s | pared 1470,0 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/efectos.py` y
`myl/engine/game.py`; sin avisos de tiempos en el perfil completo.
