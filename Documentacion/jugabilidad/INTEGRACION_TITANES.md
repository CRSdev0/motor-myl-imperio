# Integración local de cinco ediciones

Esta copia se construyó sobre el motor corregido de Carlos, conservando su historial local de Git y sus cuatro SQLite. La quinta base `myl_titanes.sqlite` y los datos declarativos de `datos/programas_titanes/` provienen de la copia de implementación Titanes. A partir de esta integración ambos conjuntos se cargan con **un único motor**; no se ejecuta ni se sustituye por el motor del donante. Los respaldos locales son para restaurar, no fuentes de juego en paralelo.

- Slugs activos: `ayd_vigilantes`, `dracula`, `libertadores`, `onyria`, `titanes`. Composición de **1.490 impresiones**, sin reasignar IDs. Titanes aporta 308 entradas (#4001–4309, sin #4220 de portada), en la edición interna 170. La impresión Pulso Kaiju #4046 es SQL **60046**, código **IMPERIO KVM-031-140 M**. `kvsm_titanes` en el importador es un slug del export/staging, **no** otra edición jugable ni un alias de impresión homologada.
- Al ensamblar el catálogo se conserva la identidad de edición + número impreso. Algunas reimpresiones verificadas usan el comportamiento correspondiente ya reparado en otra edición; no se decide por nombre ni se remapean bases. El CSV de catálogo de origen se comparó sin importarlo: no coincide sin ambigüedades en todos los registros (por ejemplo, los promocionales y orden del export). **No usarlo por posición para sustituir la base ni para certificar legalidad**.
- Pulso usa la misma operación **Buscar** que las otras cuatro ediciones: selección privada, nombres distintos, reparto a Mano/Cementerio y barajado cerrado; Colapso #0276/#0291/#4052 puede impedir Buscar por dos pagos y mantiene su robo. El robo independiente de Pulso se conserva por la lectura local del enlace entre cláusulas (DAR, «Buscar», «Luego» y «Respuesta»); no existe dictamen nuevo del editor en este trabajo.
- **Fisión Nuclear #0254/#0292/#4269 sigue parcial y excluida del piloto acotado.** La última impresión comparte las correcciones verificadas del programa (protección de Mano y veto de Chakram), sin elevarlo a completo. También siguen parciales **Terminal P‑12 #4096** (distinto alcance impreso, aunque pasa el caso Wayra/agrupación) y **Envidia #4308** (ramas de Talismán al rejugar y objetivos no cerradas). La selección entre órdenes incompatibles de varios Bullnax usa provisionalmente la primera viable, no un dictamen de torneo.
- Los métodos nativos de cobertura del donante que dependían de `tools/analizar_titanes.py` y de `Edicion Titanes/Titanes.md` se retiraron de las pruebas: esas fuentes/herramientas no venían en la copia, así que **la base Titanes no se contrasta con su transcripción**. Se valida aparte el catálogo cargado y los verbos ejecutables. La referencia histórica de Paso D (`tests/paso_d_referencia.json`) no se modifica; las partidas se comparan con `tests/paso_d_referencia_vigente.json`.

## Entrada de juego

Desde esta carpeta:

```powershell
python tools/simular_torneo_mixto.py mazo-a.json mazo-b.json --modo laboratorio --piloto-acotado --semilla 1012201 --salida resultado.json
```

Los archivos utilizan el esquema [del piloto mixto](../../tools/PILOTO_TORNEO_MIXTO.md). `--piloto-acotado` valida principal y banquillo, aplica el perfil local Imperio Racial y no empieza con programas parciales. Los mazos aprobados deben ser de 50, de una raza y hasta cuatro copias de Aliados Sin Raza en el principal. Los Aliados multirraza permanecen fuera del perfil local. El modo laboratorio sin ese indicador admite programas parciales con advertencia; el modo torneo exige además pruebas de impresión y no equivale a homologación de un evento.

Pruebas enfocadas con el runner existente:

```powershell
python tests/run_all.py --jobs 1 --suite titanes_pulso_mixto --suite titanes_reimpresiones --suite titanes_destruccion_urbana
```

Respeta en Windows las dos CPU físicas/cuatro lógicos autorizados al reproducir las pruebas generadas; el lanzador de evidencia usa Job Object `0xF00`. La integración no ejecuta L4 ni sustituye una partida humana.
