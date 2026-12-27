# Límites comprobados del candidato de laboratorio y piloto

Fuentes: [DAR Imperio, edición abril de 2026](https://blog.myl.cl/como-jugar-imperio/), [FAQ oficial de Imperio: febrero y octubre de 2026](https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/) y [texto impreso de Fisión Nuclear publicado junto al FAQ](https://blog.myl.cl/wp-content/uploads/2024/06/Fision-nuclear.png). Los escenarios de esta página son pruebas del motor local, no homologación del juego ni dictámenes nuevos del editor.

| Interacción | Evidencia y criterio de salida |
|---|---|
| Fisión Nuclear #0254 y #0292, próximo final oponente | El selector deja escoger **Barajar una carta que cumpla** o Robar dos; ya no acepta cero cartas si se eligió Barajar y hay candidatas. Probado con selección desde ambos lados, coste límite y control de robo. Desde el 27-12-2026 el peaje llega a todos los verbos que afectan cartas y la carta figura como completa. |
| Chestnut Hill #1233, salida anunciada | El FAQ de 26-10 establece Paso C y varias copias; con Flecha Ácida #1160 ya está probado par/impar en ambos órdenes y continuidad del Paso D. Las salidas que se eligen al resolver también ofrecen el dado. |
| Chestnut Hill #1233, Fisión diferida | Verificada con Fisión #0254/#0292: el modo y objetivo del Barajar se declaran antes de C y ofrecen ambas copias de Chestnut; el resultado par protege, el impar se resuelve. Probado también el rechazo, objetivos propios y Robo.  |
| Chestnut Hill #1233 y Matusalén #0088 | Verificados el barrido inmediato y el objetivo capturado al comienzo del siguiente turno: abren Paso C antes de Barajar, dos dados se resuelven, declinar no tira dados y un Aliado sin salida posible no genera la oferta. Los Aliados que llegan después no se incorporan al lote diferido. |
| Marca de los Justos y auras | Se verifican Espada del Juicio, Lanza de Exorcista y Patria Vieja entrando/anexándose en ambos órdenes, y la caducidad de Marca. No se extiende ese resultado a toda reactivación de una continua sin reingreso. Antes de ajustar el orden global, aislar una supresión y restauración por cartas reales y verificar si el dictamen aplicable considera la restauración una nueva ganancia para esa interacción. |

Titanes está cargada en el [mismo motor de cinco ediciones](INTEGRACION_TITANES.md). El catálogo no declara ninguna carta parcial, lo que no es una certificación de torneo. Una impresión con programa parcial puede jugarse en laboratorio con advertencia, pero no inicia un duelo en modo torneo.

## A Través del Espejo (Onyria #3149/#3248)

El Aliado gana la caja de texto entera del donante. Se probó con los Aliados de
coste 2 o menos de las cinco ediciones (partidas al azar tras copiar cada uno).
Criterios en `AMBIGUEDADES_Y_DEFAULTS.md`, «Revisión de Titanes».

## Decidir al cierre de Vigilia (DAR 5.C)

`ActionType.SALTAR_BATALLA` (wire: `saltar_batalla`) irá directo a Fase Final.
Se ofrece si existe un ataque posible pero ninguno obligatorio. Sin atacantes
legales, cerrar Vigilia también va a Fase Final. `CERRAR_VIGILIA` conserva
el antiguo wire `omitir_batalla`: no significa declinar cuando hay atacantes.
Si la Batalla ya comenzó, el Paso C2 conserva su ventana aunque desaparezcan
todos los atacantes posibles antes de declararlos. Las ofertas, y por tanto
las trayectorias de bots que eligen entre ellas, pueden cambiar respecto a
semillas anteriores; no se reescriben sus huellas de referencia.
