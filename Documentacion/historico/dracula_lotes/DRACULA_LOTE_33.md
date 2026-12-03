# Lote 33 de Drácula — Armas Campesinas

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1018 | Armas Campesinas | 3 | 4 |

Balance: **1 completa nueva**, **3 cláusulas** y **4 pruebas**
`test_c1018_*` en `tests/test_lote_dracula_34.py`.

## Programa

- `momentos_jugar: ["guerra"]`: jugable en Guerra de Talismanes.
- Continua `ambito: "portador"`: +2 Fuerza e Indestructible.
- ETB en dos disparadores:
  1. objetivo Aliado oponente: `botar` al rival tantas cartas como su Fuerza
     actual (valor que pierde al quedar en 0) y después `modificar_fuerza` con
     `signo: "fijar"`, `n: 0`, `duracion: "turno"`.
  2. independiente: `robar` 2.
- Si no hay Aliado oponente, el primer disparador no se utiliza y el robo de 2
  sigue resolviéndose (Anexo 2).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_34
  Ran 4 tests ... OK

python -B -m unittest tests.test_lote_dracula_34 tests.test_dracula_terreno tests.test_dracula_cobertura tests.test_catalogo_fragmentos
  Ran 28 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  36/36 suites | pared 1,6 s

python tests/run_all.py --perfil lote --jobs 6
  351/351 suites | pared 346,6 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 98 completas | 0 parciales | 142 pendientes
  202 cláusulas | 367 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

Sin cambios de motor: **L4 no aplica**. L3 y `--perfil nuevo` verdes; aviso de
tiempos en `fuzz` (+19 %), sin fallo.
