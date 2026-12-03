# Lote 50 de Drácula — Cochero de Sombras

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1040 | Cochero de Sombras | 2 | 7 |

Balance: **1 completa nueva**, **2 cláusulas** y **7 pruebas** en
`tests/test_lote_dracula_51.py`.

## Cambio de motor

- **`elegir_bloqueador` con atacante explícito.** Admite `atacante` (UID,
  `CardInst` o `{"ref": ...}`). Sin él conserva la derivación histórica desde la
  fuente; con él el bloqueador forzado puede asignarse a cualquier Aliado
  atacante declarado. La validación de ranuras reconoce el segundo `ref` y lo
  exige usado.
- **Filtro `aliado_o_arma_coste_1`** para «un Aliado o Arma de coste 1».

## Interpretación

El especialista recomienda la lectura amplia: «y a qué Aliado bloquea» elige el
atacante bloqueado, no repite al Cochero (contraste con #1063 «lo bloquea» y
#1074 «a qué Aliados bloquean»). Confianza media-alta; se registra como criterio
del especialista, no como ruling oficial.

- **Al atacar:** elige hasta un Aliado oponente para que bloquee y a qué
  atacante propio bloquea. Si no se elige bloqueador, no se fuerza nada.
- **Al hacer daño de combate:** opcional; paga Barajar el Cochero. Elige entre
  destruir una carta de coste 2 o menos o jugar un Aliado/Arma de coste 1 de
  Mano o Cementerio sin pagar su coste. El modo «jugar» no se ofrece si no hay
  candidata de coste 1.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_51
  Ran 7 tests ... OK

Dirigidas (lotes 51 y 50, batalla, costes, terreno y cobertura)
  EXIT=0

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 142 completas | 0 parciales | 98 pendientes
  297 cláusulas | 590 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  368/368 suites | pared 321,6 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  369/369 suites | pared 1425,0 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`.
