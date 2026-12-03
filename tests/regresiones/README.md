# Regresiones: fallos aleatorios convertidos en pruebas permanentes

Cada vez que una partida aleatoria, el fuzz o una regresión detecten un fallo,
se añade una entrada a `registro.json` y, cuando sea posible, una prueba
determinista que lo reproduzca sin depender de la semilla.

## Formato

```json
{
  "id": "REG-NNN",
  "fecha": "AAAA-MM-DD",
  "sintoma": "mensaje observable",
  "causa": "explicación técnica",
  "semilla": 24,
  "hashseed": 11,
  "comando": "python tests/test_regresion.py --desde 24 --partidas 1",
  "prueba": "tests/...::Clase::test_...",
  "estado": "corregido | obsoleto | abierto"
}
```

Reglas:

- No se borra una entrada; si deja de aplicar, se marca `obsoleto` con motivo.
- La prueba permanente debe fallar antes del arreglo y pasar después.
- La semilla y el comando deben reproducir el síntoma con el código de la fecha.
- Si el fallo dependía del orden de hash, se indica `hashseed`.
