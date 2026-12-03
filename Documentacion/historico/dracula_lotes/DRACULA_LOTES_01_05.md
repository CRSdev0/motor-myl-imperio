# Lotes 1-4 de Drácula — reimpresiones y cartas cortas

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`
**Alcance:** del lote 0 (8 cartas) al cierre de este bloque: **41 cartas
completas**, 70 cláusulas y 131 pruebas `test_cNNNN_*`.

## Composición

- **Lote 1 (8):** Oros y Aliados reimpresos de AyD con texto idéntico:
  1130, 1136, 1138, 1140, 1146, 1148, 1174 y 1211.
- **Lote 2 (8):** Oros reimpresos: 1129, 1131, 1135, 1137, 1141, 1142, 1143
  y 1144, más 1133 (Santa Diestra).
- **Lote 3 (8):** Talismanes, Armas y Oros reimpresos: 1147, 1185, 1195, 1207,
  1209, 1223, 1224 y 1225.
- **Lote 4 (8):** cartas cortas propias: 1166 Malocchio, 1170 Caminar el
  Tablón, 1172 Nanna, 1091 El Dracul, 1156 Cathach, 1163 Guardia Gozosa, 1077
  Destruir Refugio y 1097 Moroi.

Además se completaron por reimpresión 1133 y, en el cierre, 1134 Tetramorfo y
1197 Diadema Celestial con primitivas ya existentes.

## Pruebas y cobertura

- `python -B -m unittest discover -s tests -p "test_lote_dracula_*.py"`:
  **139/139 OK** (0,6 s).
- Manifiesto: **240 cartas, 41 completas, 199 pendientes, 70 cláusulas, 131
  tests, 0 completas sin test por cláusula, 0 textos divergentes**.
- `--perfil nuevo`: 7 suites Dracula (terreno, cobertura y lotes 01-06).
- **L3:** `python tests/run_all.py --perfil lote --jobs 6` → **322/322
  suites**, pared **322,7 s** (robustez 99,2 s; regresión 196,5 s; fuzz 20,4 s).

No se tocó `myl/engine/*`, `myl_vigilantes.sqlite` ni `datos/programas/`; por
eso no se ejecutó L4. No hubo regresiones ni se retiró ningún test.

## Decisiones

Las decisiones de las cartas propias están en `DRACULA_DECISIONES.md`. Las
reimpresiones se copian solo con texto normalizado idéntico y se vuelven a
probar sobre la base de Drácula; las cláusulas de respuesta complejas validan
la declaración transplantada y remiten a la suite de AyD de la misma carta.

## Pendiente

197 cartas. Los siguientes bloqueos detectados se dejan **parciales** y no se
fuerzan:

- Falta un filtro de Fuerza ≤2 para 1157 y 1160.
- 1153/1150/1151 dependen de «puede atacar al entrar» sin primitiva propia.
- 1167 necesita «robar hasta igualar la mano rival».
- 1168 necesita contar Aliados de ambos jugadores para el coste.
- 1178 necesita silenciar por aura a los Aliados de Fuerza 0.
- 1014/1048/1181/1188 tienen cláusulas de reemplazo, coste alternativo o
  protección de área que el motor aún no expresa sin inventar primitivas.
