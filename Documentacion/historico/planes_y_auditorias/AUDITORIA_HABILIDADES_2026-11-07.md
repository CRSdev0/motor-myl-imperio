# Auditoría de habilidades: pérdida, protección, zonas y conversión

Fecha: **2026-11-07**. Alcance: pérdida de habilidades, protecciones,
habilidades continuas, restricciones de uso, cambios de zona e identidad.
No se modifica el catálogo ni los textos impresos. Las cartas ficticias de las
pruebas se inyectan como declaraciones en memoria y **no** entran en
`datos/programas/`.

## Mecanismos existentes

- **Silencio derivado:** `continuas.silenciada` / `_estado_silencio_calc`. No
  hay caché persistente; se recalcula en cada consulta y solo se memoiza dentro
  de `Game.acciones_legales`.
- **Tres fuentes de silencio:** efecto de instancia (`EFECTO_SILENCIO`), nombre
  silenciado en todas las zonas (`EFECTO_SILENCIO_NOMBRE`) y continuas con
  efecto `silencia`.
- **Dos formas de protección:** continuas `no_pierde_habilidad` (protección
  propia, con ámbito y condiciones) y restricciones
  `prohibe: "perder_habilidad"` (p. ej. «Tus Aliados no pueden perder su
  habilidad», con `alcance`, `filtro`, `zona` y `objetivo_zona`).
- **Restricción de uso separada:** `prohibicion_activar_desde_zona` impide
  utilizar habilidades; no las elimina.
- **Conversión como característica:** `HABILIDAD_SIN` en `CardInst.conversion`
  es distinto de un silencio temporal.

## Correcciones y precisión de alcance

1. `_protegidas` reúne las dos formas de protección y se recalcula en cada paso
   de la iteración con la hipótesis de silencio vigente. La protección gana al
   silencio continuo sin depender del orden de entrada y cae si su fuente sale
   del juego o pierde la habilidad.
2. La autoprotección con ámbito `fuente`/`solo_fuente` («no puede perder su
   habilidad en ninguna Zona») se evalúa también fuera del juego.
3. El silencio de instancia se lee en **todas** las zonas; `perder_habilidad`
   acepta un objetivo explícito fuera del juego y el efecto se purga al cambiar
   de zona.
4. **Silencio continuo por tipo en todas las zonas.** La sección `continuas`
   admite `zonas` (lista o `"todas"`). El parser lo guarda en
   `_Declaracion.zonas_alcance` (separado de `zonas`, que en las restricciones
   son las zonas de origen de #045) y `Aura.zonas` lo consume en
   `alcanza_aura`. Sin `zonas`, el comportamiento histórico no cambia: solo
   cartas en juego.
5. **Ámbitos generales por tipo.** Se añaden `cartas_propias`,
   `cartas_oponentes` y `cartas_todas`: el `filtro` decide el tipo (Aliado,
   Tótem, Arma, Oro...), sin nombrar cartas. Sin `zonas` se limitan a cartas en
   juego; con `zonas` alcanzan las zonas declaradas.
6. **Protecciones acotadas por fuente.** Las restricciones con
   `fuentes_bloqueadas` (p. ej. «solo Talismanes oponentes») solo protegen
   frente a las fuentes que cubren. `protegida(game, inst, fuente=...)` recibe
   la fuente del verbo y la evaluación derivada no asume protección cuando no
   hay fuente conocida; así una fuente silenciada tampoco protege.
7. **Conversión (C) y protección (A).** Criterio del usuario: convertir en una
   carta sin habilidad es un cambio de características y **no** se bloquea por
   «no puede perder su habilidad»; solo se omite el silencio (A). Esto supera
   la lectura anterior de CP-048, que trataba la conversión como una pérdida.

## Pruebas

- `tests/test_auditoria_habilidades.py` (16): protección en juego contra
  silencio instantáneo y continuo; fuera del juego; prioridad en cualquier
  orden; fuente que sale o pierde la habilidad; Arma que silencia al portador;
  cambio de zona; conversión C; entrada expresa sin habilidad; restricción de
  uso; silencio continuo por tipo en todas las zonas; protección general solo
  en juego; autoprotección en cualquier zona; filtro por Tótem; lectura de
  `zonas` (todas o una zona concreta) desde el JSON; reevaluación al salir o
  perder la habilidad la fuente.
- `tests/test_auditoria_habilidades_catalogo.py` (13): matriz explícita de las
  **44 cartas** del catálogo con cláusulas de protección, pérdida, restricción
  de uso o «sin habilidad». Comprueba que:
  1. no hay cartas relevantes fuera de la matriz;
  2. cada carta apunta a una prueba dirigida que existe y está registrada en
     `run_all`;
  3. cada carta declara el primitivo esperado en su programa/declaraciones;
  4. las 8 protecciones bloquean de verdad `perder_habilidad` (prueba de
     comportamiento propia por carta);
  5. #002 y su reimpresión #030 silencian antes de barajar;
  6. #127 conserva la habilidad y solo restringe su uso;
  7. #239 Don de Belial convierte la fuente pagada en Oro sin habilidad (C),
     no la bloquea una protección contra perderla (A), y solo pone un Oro de
     la Mano en el Oro Pagado si el Subir se realiza.
- `tests/test_convertir.py` (38): se actualizaron dos pruebas que fijaban la
  lectura anterior de CP-048 sobre conversión; ahora comprueban C con
  protección activa, la evaluación en la zona de destino y la ausencia de
  silencio latente.

## Límites declarados

- La matriz cubre las **44 cartas** relevantes del catálogo. #239 Don de Belial
  quedó completa: la conversión de la fuente pagada es una conversión C (no un
  silencio A) y el «si lo haces» se modela con `registro_pasos` +
  `resultado_paso`.

- El alcance multizona se consume hoy en la evaluación de **silencio**
  (`_paso_continuo`). Una futura aura de otro tipo que quiera alcanzar cartas
  fuera del juego requerirá alimentar la ruta general de auras con esas cartas.
- Las protecciones declaradas como restricción se evalúan para cartas en juego,
  salvo la autoprotección de las continuas con ámbito `fuente`/`solo_fuente`.
  Una restricción de otro tipo que deba proteger fuera del juego necesitará
  `objetivo_zona` y su evaluación correspondiente.
