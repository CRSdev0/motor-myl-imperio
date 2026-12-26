# Piloto local de duelo mixto

Alcance: un duelo headless con dos mazos proporcionados por archivos, usando las cinco bases del repositorio (Vigilantes, Drácula, Libertadores, Onyria y Titanes). Una impresión se identifica por **slug y número impreso**, no por nombre ni por ID interno. Distintas impresiones pueden compartir los topes de copia del perfil. El piloto incluye las fichas de Titanes disponibles en el catálogo local, no certifica toda la edición y no implementa cambios de banquillo durante un match.

## Archivos de entrada

Un archivo UTF-8 por jugador. Todos los bloques del principal y del banquillo se indican en el orden deseado. Cada combinación de edición/número aparece como máximo una vez **en cada pila**: usa el campo `copias` para repeticiones. Ejemplo solo de formato (este recorte no es un mazo legal; el principal requiere 50):

~~~json
{
  "schema": "myl-piloto-mazo-v1",
  "nombre": "Mazo de ejemplo",
  "principal": [
    {"edicion": "ayd_vigilantes", "numero": "0092", "copias": 1},
    {"edicion": "dracula", "numero": "1078", "copias": 1}
  ],
  "banquillo": []
}
~~~

Slugs: `ayd_vigilantes`, `dracula`, `libertadores` y `onyria`. El número admite entero o cadena decimal; los ceros iniciales no cambian la identidad. Los números desconocidos no se sustituyen por una carta homónima.

En modo torneo aporta otro archivo con las impresiones que **ya comprobaste** para ese perfil. La herramienta no accede a Internet ni verifica la fuente, por lo que `validez_externa_independiente` siempre es falso. Usa solo evidencia real, no asumas que estar en SQLite implica elegibilidad.

~~~json
{
  "schema": "myl-piloto-impresiones-v1",
  "perfil": "imperio-racial-2026-12-03",
  "fuente_declarada": "Fuente externa y alcance revisado",
  "impresiones": [
    {"edicion": "ayd_vigilantes", "numero": "0092"},
    {"edicion": "dracula", "numero": "1078"}
  ]
}
~~~

## Ejecución

~~~shell
python -B tools/simular_torneo_mixto.py A.json B.json --perfil imperio-racial-2026-12-03 --impresiones impresiones.json --semilla 610203 --salida resultado.json
python -B tools/simular_torneo_mixto.py A.json B.json --modo laboratorio --semilla 610203
~~~

El modo torneo exige una estructura Racial válida: una sola raza entre los Aliados con raza y hasta **cuatro copias de Aliados Sin Raza en el principal** según el [DAR de abril de 2026](https://blog.myl.cl/como-jugar-imperio/) §4.1. Los demás tipos no cuentan. Siguiendo el alcance del DAR §8, no se suma el banquillo al cupo de Sin Raza; el principal resultante debe respetarlo al iniciar cada partida y post-banquillo debe conservar la raza registrada. Se mantiene la política del piloto de no admitir Aliados multirraza en este perfil; las excepciones de eventos como el [Open especial de agosto](https://blog.myl.cl/eventos-agosto-imperio/) no se aplican aquí. Una impresión con metadato de raza ausente o contradictorio queda no verificada, no se presume Sin Raza.

El modo torneo aplica el [snapshot de banlist](https://blog.myl.cl/banlists-actualizadas/) local del 3 de diciembre de 2026 para principal y banquillo, exige evidencia externa por impresión y no inicia si hay un programa conocido como parcial. El modo laboratorio conserva reglas históricas de construcción y permite programas parciales identificados; muestra por separado el resultado de la evaluación de torneo, pero no exige ese veredicto para simular. El banquillo cuenta para validar, no se usa para jugar el duelo. El mismo caso con el mismo candidato, intérprete, entrada y semilla debe reproducir el JSON y sus huellas.

| Código | Resultado |
|---|---|
| 0 | El duelo terminó (ganador o nulo); no equivale a certificación externa. |
| 2 | Datos de entrada, argumentos o impresión inválidos. |
| 3 | Al menos un mazo no es válido según el modo seleccionado. |
| 4 | Torneo no verificado por impresiones sin evidencia, raza sin verificar o programas parciales. No se jugó. |
| 5 | No finalizó limpiamente: límite, bloqueo, rechazo, invariante o error del motor. |

El JSON contiene traza de acciones internas del duelo y huella de sus eventos. Incluye información de ambos jugadores: es un reporte de laboratorio; no lo uses como vista de un jugador ni lo compartas si los mazos son privados. `--salida` exige un archivo nuevo y no sobrescribe reportes.
