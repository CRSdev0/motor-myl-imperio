# Titanes: staging opcional, sin descarga ni publicación

Solo a partir de un export local cuya utilización esté autorizada. El slug
de [TOR](https://tor.myl.cl/) es `kvsm_titanes`. Esta herramienta no prueba
que exista un export oficial ni concede derechos de redistribución.

Normaliza el export a JSON v1: objeto `version: 1`, `edicion: {id, slug,
titulo}`, `procedencia` (descripción breve de la fuente autorizada) y
`cartas` (lista). Cada ficha requiere `id, numero, nombre, slug, tipo,
habilidad, coste_oro, fuerza`; `numero` es texto numérico y coste/fuerza
son enteros o null donde no corresponden. Tipos: Aliado, Talismán, Tótem,
Arma y Oro. Los IDs son enteros internos que conserva el importador: no
son identificadores oficiales nuevos. Usa IDs sin colisión y compara
contra toda base que vayas a combinar.

```powershell
python -B tools/importar_titanes.py --fichas <export-normalizado.json> --destino <carpeta-nueva> --confirmar-export-autorizado --comparar myl_vigilantes.sqlite --comparar myl_dracula.sqlite --comparar myl_libertadores.sqlite --comparar myl_onyria.sqlite
```

Verifica las rutas existentes antes de ejecutar. Salida: `myl_titanes.sqlite`
compatible con `CardDb.load` e `importacion.json` con huella SHA-256,
procedencia y estado **fichas sin programas**. No genera efectos, no toca
el registro de ediciones ni catálogos previos. No homologa juego competitivo,
cobertura ni legalidad de mazos.
