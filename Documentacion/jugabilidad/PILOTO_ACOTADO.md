# Piloto acotado de laboratorio (cuatro ediciones)

El modo se activa expresamente. No equivale a abrir un piloto con jugadores ni a certificar un torneo.

```powershell
python -B tools/simular_torneo_mixto.py mazo-a.json mazo-b.json --modo laboratorio --piloto-acotado --semilla 993107 --max-pasos 3000 --salida duelo.json
```

- Aplica el perfil racial y la banlist **locales** al principal y al banquillo según su alcance. Exige metadatos raciales suficientes. No supone que las impresiones estén acreditadas externamente.
- Rechaza antes del duelo cualquier programa que el catálogo no declare completo, en **principal o banquillo**. Incluye Fisión Nuclear #0254 y #0292 mientras su programa siga declarado parcial. También A Través del Espejo (Onyria #3149 y #3248): cobertura parcial de concesión de habilidades, no prohibición de banlist. La marca de «completa» delimita el catálogo; no prueba todo cruce posible.
- Una construcción rechazada sale con código 3; información racial insuficiente o programas parciales salen con código 4. Si hay más de una causa, el JSON recoge cada motivo. `duelo.estado=no_evaluado` confirma que no se jugó. `piloto_acotado.admitido` solo describe la admisión, no el resultado del duelo.
- `--modo laboratorio` sin este filtro queda disponible para investigar cartas parciales. `--modo torneo` tiene controles separados de evidencia aportada y no acepta `--piloto-acotado`.
- El alcance admite las bases soportadas de A&D Vigilantes, Drácula, Libertadores y Onyria. Titanes no está incluido. El canario histórico completo de Paso D conserva su referencia original, incluso si difiere; la verificación focal de un piloto no acredita equivalencia histórica.
