# Regresión cruzada Titanes × Drácula

Estas pruebas usan el motor de cinco ediciones y cartas sintéticas creadas en fixtures a partir de sus impresiones reales. Registran cruces, no certificación de todas las cartas ni legalidad de torneo.

## Invariantes protegidos

- Un modo, un blanco público o la zona pública a afectar se anuncian antes de la respuesta. Mirar o buscar una zona privada sólo autoriza al jugador que resuelve: sus identidades, no las de cartas no alcanzadas. Una elección vencida no se transfiere a una copia nueva.
- Un Talismán cuyo texto dice que se destierra al jugarlo queda en Destierro desde A; sigue siendo una jugada en curso y anulable en D cuando corresponda. El coste legal ya pagado no se reembolsa. No extrapolar a los que sólo nombran un destino al cerrar.
- El destierro del tope/fondo del Castillo rival afecta al jugador; los blancos en mesa se procesan aparte. Fisión sigue parcial y excluida del piloto. No se adjudica su ventana diferida de resolución.
- Un barrido explícito de Barajar puede anunciar la salida conocida para el Paso C. Chestnut no queda certificado para salidas descubiertas recién en E.
- Ganar una habilidad no equivale a Convertir; cancelar una habilidad no equivale a anular una jugada; Mostrar no equivale a Buscar.
- Si un programa dice jugar la carta que movió un paso previo, una copia homónima en Mano no ocupa su lugar: se verifica la copia registrada y su zona.

Suite focal: desde la raíz, para una ejecución nativa en el entorno de pruebas, invocar el módulo de pruebas test_cruce_titanes_dracula. El runner histórico y sus referencias no se regeneran por este lote. Los dos fallos históricos de Paso D y los dos de Daikaiju F3D deben comprobarse por separado de regresiones introducidas.

Referencias: [DAR Imperio abril 2026](https://drive.google.com/file/d/1nKsn1ZtcgVa-bCDhKuKiPVhp8urNU6wZ/view) §§6–8; [FAQ/Aclaraciones Imperio](https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/) («Cartas Anuladas jugadas desde el Destierro», «Chestnut Hill», «Hijos de la Noche» y «Manicomio»). Los criterios locales previamente documentados se preservan como interpretaciones, no como nuevas resoluciones de MyL.


## Casos adicionales de este lote

- **Conde Drácula**: seis declaraciones posibles (tres efectos con elección de Castillo propio/rival; una activación de la copia), y el adversario ve solo lo público antes de responder. **Locura de Renfield** distingue el Castillo declarado de las cartas privadas que se mirarán al resolver.
- **Terminal P-12** cuenta la parte efectivamente buscada de una secuencia que se reanuda después de responder, sin sumar de nuevo lo ya obtenido. **Escudo Estelar** impide ofrecer el pago de Pan si Buscar ya estaba prohibido.
- **Daikaiju Renacido** no declara Aliados con Exhumar del Cementerio ajeno cuando su Sarcófago los protege de ese Destierro; la otra alternativa legal se conserva.
- **Furia de Titán** compara la Fuerza viva de la copia declarada. Si desaparece, un objeto nuevo que conserva el mismo UID técnico no repone el ancla.
- **El Lobo** cobra el Oro adicional al afectar al Aliado de mayor Fuerza y no bloquea blancos más baratos. Empates: el motor considera a todos los empatados como de Fuerza máxima; eso no se presenta como fallo o decisión oficial de MyL. No se certificó la ruta de objetivos múltiples o pago alternativo.
- **Las Novias** declara Castillo propio/rival antes de responder por cada disparo; solo el Destierro que afecta al adversario habilita esa respuesta de Transformación. Buscar y jugar conserva la carta real que movió el efecto.
- **Manicomio** atribuye la tirada al titular del efecto, sin cambio de tirada ni consumo de azar. El FAQ distingue el registro del cálculo.

### Ampliación del cruce

- **Romualdito vs Signo Amarillo:** la conversión a Oro sin habilidad se paga en Paso B. Cancelar la prevención con cualquiera de las tres impresiones de Signo no devuelve ese coste. Destino, Tótems que no califican y uso voluntario se verifican en ambos asientos.
- **Corazón de Muerte vs Transformación de Lucy:** en el Talismán ordinario que cambia el control de un único blanco público, la tasa se paga antes de responder. Se ofrece el blanco barato si falta el Oro para el caro, y no se cobra de nuevo ni se reembolsa al anular. No generalizar a una activada, un coste alternativo o un objetivo que recién aparece en E.
- **Envidia vs Guerrillero Rodríguez:** jugar por permiso bajo otro control no cambia la Mano física de origen. Una carta de la Mano del dueño se puede rejugar por Envidia; el veto de iniciar Exhumar desde Cementerio sigue. Controles del original de Libertadores y la impresión de Titanes; no implica implementación completa de Envidia.
- Dar por cerrado un caso no certifica el formato. Permanecen parciales Fisión, el alcance exacto de Tenshi prestado y el umbral de Manicomio con Alfa de coste reducido. El catálogo no contiene La Sentencia de Dioses. El juego no asigna un ruling oficial nuevo para estas tres fronteras.
