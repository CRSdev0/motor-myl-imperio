# Documentación — Simulador de Ángeles y Demonios: Vigilantes

Simulador headless de *Mitos y Leyendas* — **formato Imperio**, edición
*Ángeles y Demonios — Vigilantes*, para IA, playtest y balance.

Raíz del proyecto: `C:\Users\Zek\Desktop\Motor Copia`

## Por qué existe esta carpeta

Todo el razonamiento de **por qué** el código está como está vivía únicamente en
una conversación. Eso no sobrevive: cuando se pierde, la siguiente persona (o el
siguiente agente) ve código correcto y tomar decisiones equivocadas, porque las
decisiones que importan no están en el código sino en el motivo de haberlo escrito
así. Aquí está ese motivo, por escrito.

## Índice

| Documento | Qué contiene |
|---|---|
| [01_arquitectura.md](01_arquitectura.md) | Módulos, flujo de datos, dependencias, qué lee el motor |
| [02_decisiones.md](02_decisiones.md) | Decisiones de diseño y **por qué** se tomaron. Lo importante |
| [03_datos.md](03_datos.md) | El pipeline de datos y la crisis de calidad del texto |
| [04_reglas.md](04_reglas.md) | Estado de las reglas del juego: implementado y pendiente |
| [05_trabajo_pendiente.md](05_trabajo_pendiente.md) | Qué falta, en orden, con los bloqueos |
| [06_verificacion.md](06_verificacion.md) | Qué cartas están verificadas contra imagen |
| [07_verbos.md](07_verbos.md) | Los verbos del motor: qué hace cada uno, de dónde saca las cartas y a dónde van |
| [estado_verbos.md](estado_verbos.md) | Estado detallado de los verbos: completados, parciales y no implementados |
| [08_hoja_de_ruta.md](08_hoja_de_ruta.md) | **Desde 2026-10-06:** dirección delegada, Especialista Claude, fases F0–F7 y ciclo de cada etapa |

## Estado en una línea

Estado comprobado el **30 de septiembre de 2026**: la última suite general pasó
**37/37 suites** y 2.500 partidas de regresión. Hay **302 definiciones de carta**;
el JSON contiene **36 entradas de carta** con programas, restricciones o activadas.
Solo **#073 Dagon** figura como `completo_carta: true`. Los cuatro verbos base
(`barajar`, `mirar`, `robar` y `botar`) están cerrados en motor y catálogo de Nivel 1.
`botar` implementa Escudos de Daño, corte terminal por derrota en `cada_jugador` y $N$
dinámico; conecta #009/#027 Satanás, #170 Daga del Bandido, #172 Garras de Demonio,
#182 Ur Nammu, #257 Carcosa y la certificación de #281 Diadema Celestial.
`robar` incluye Nivel 1 (8 cartas) y Nivel 2 (#202 Xanadú y #265 Incensario Seráfico).
El estado operativo completo está en [estado_verbos.md](estado_verbos.md) y [07_verbos.md](07_verbos.md).

## Reglas del proyecto

Estas cuatro se han violado más de una vez y cada corrección ha costado tiempo,
así que están aquí para que no haya que redescubrirlas:

1. **El texto impreso manda.** Si el DAR y el sentido común discrepan, gana el
   DAR. Si el código y el texto discrepan, es un bug.
2. **No se inventa una regla.** Ante ambigüedad: `NO DETERMINADO`, default
   conservador **declarado en los datos**, y el motivo escrito al lado. Un
   default silencioso que el motor aplica sin que nadie lo sepa es el peor
   resultado posible, porque no se ve en el log, solo en el balance.
3. **No se adjusts el diseño por equilibrio.** El juego tiene cartas
   desproporcionadas a propósito. Si una implementación parece rota, puede que
   la carta sea rota. Contéstalo con una cita, no con una intuición.
4. **Una herramienta que discrepa de la realidad no es información.** Antes de
   acusar a los datos, hay que dudar de la herramienta. Ha pasado tres veces en este
   proyecto y en las tres la culpa era del script.
