# MD-PA — Auditoría de cobertura del motor

**Fecha:** 2026-11-14  
**Objeto:** banco de 66 interacciones de dificultad media/alta del documento
`Lote_MD_PA_Perdida_Proteccion_Habilidades_y_Portar_Armas.md`.  
**Alcance:** comprobar qué cubre el motor **antes** de cualquier implementación,
cómo lo cubre y con qué confianza. Este documento no fija reglas nuevas ni
sustituye al DAR.

## 1. Fuentes

1. DAR Imperio abril 2026: `docs/dar/DAR_General_2026-04.txt` y
   `docs/dar/secciones/` (especialmente 03, 06, 07 y 08).
2. Criterios A/B de portar Armas: `ACLARACIONES_LOTES_A_B_PORTAR_ARMAS.md`
   (en `HEAD`, hoy borrado del árbol de trabajo) y los cierres
   `ARMAS_FINAL_1_RESULTADO.md`, `ARMAS_FINAL_2_RESULTADO.md`,
   `B5_PORTAR_ARMAS_RESULTADO.md`.
3. Bloque C aceptado: `C_BLOQUE_CRITERIOS_ACEPTADOS.md` (en `HEAD`), con los
   18 criterios `C1-55`…`C4-58B`.
4. Compendio y dictámenes del especialista: `Especialista/` (compendio,
   resolución 6B, dictámenes 02/03, informe de habilidades simultáneas,
   fe de erratas).

## 2. Método

- Inspección de las funciones reales del motor y de sus pruebas.
- Sondas ejecutables con fixtures sintéticos cuando el catálogo no tiene la
  carta exacta. Las sondas viven fuera del repositorio o en tests temporales;
  no se modifica el motor en esta fase.
- Para cada caso se distingue:
  - **Sí:** el escenario exacto o su núcleo funcional está cubierto.
  - **Parcial:** existe el mecanismo, pero falta una parte del escenario, el
    orden, el desempate o la reevaluación.
  - **No:** el motor carece de la operación necesaria.
- La confianza se refiere a **esta auditoría técnica**, no a la regla:
  - **Seguro:** leído en código y reproducido con sonda.
  - **Poco Seguro:** leído en código, sin sonda exacta o con una parte
    inferida.
  - **Muy Inseguro:** depende de una mecánica inexistente o de una combinación
    no representable hoy.

## 3. Mapa preliminar de mecanismos

| Mecanismo | Funciones / datos | Qué hace hoy | Límite conocido |
|---|---|---|---|
| Capacidad de Armas | `Game.capacidad_armas`, `_hay_capacidad_armas`, `continuas.Aura.capacidad_armas` | Máximo de `capacidad_armas` entre auras; mínimo 1 | No hay «Arma que no cuenta»; no hay orden explícito de «última portada» separado de la lista |
| Legalidad de portador | `_validar_portador_arma`, `_cumple_requisitos_portador`, `_prohibicion_portar_arma` | Requisitos iniciales y continuos; prohibiciones; tipo Aliado; capacidad | La capacidad se consulta antes de anexar; la continua propia de la Arma entrante no se considera |
| Revalidación | `_revalidar_armas`, `_soltar_arma`, `state._enviar_arma_sin_portador`, `state._arrastrar_armas` | Una pasada por portador: requisitos continuos, prohibición, capacidad; conserva las últimas de `armas` | No itera a punto fijo; no procesa disparadas entre salidas; no hay guarda de ciclo de capacidad |
| Anexión / desanexión | `CardInst.armas`, `state.mover`, `_arrastrar_armas` | Armas siguen al portador a la zona de su dueño; salir del juego desanexa | No hay evento de «anexada/portada»; no hay orden de anexión distinto de la lista |
| Silencio | `continuas.silenciada`, `_estado_silencio`, `state.silenciar`, `efectos.perder_habilidad` | Efectos de instancia, nombres y continuas; respeta protección; antiloop DAR 7.7 | No hay procedencia por keyword (solo máscara); combinaciones de conversión/entrada sin habilidad son delicadas |
| Protección | `_protegidas`, `protegida`, `fuentes_bloqueadas`, `restricciones_sobre` | Autoprotección y restricciones con selector/alcance/filtro; protección de fuente silenciada no cuenta | No hay objetivo de restricción `portador`; la protección de una fuente que se silencia en el mismo evento depende del orden |
| Keywords | `keywords_con_auras`, `keywords_efectivas` | Impresas + auras − quitadas; silencio del portador conserva auras de Armas no silenciadas | No distingue dos fuentes idénticas; la prioridad es por máscara |
| Requisitos de portador | `requisitos_portador`, `requisitos_portador_continuos` | Iniciales solo al portar; continuos en `_revalidar_armas` | Los requisitos continuos se leen aunque el Arma esté silenciada; la raza concedida por aura no se ve en `definicion_efectiva` |
| Conversión | `state.convertir`, `efectos.convertir`, `_convertir_cartas` | Cambia tipo/características; al dejar de ser Aliado envía Armas al Cementerio; al dejar de ser Arma no siempre desanexa | Conversión de Arma a otro tipo con anexión colgada; `sin_habilidad` no consulta protección |
| Disparadas | `triggers`, `registrar_habilidades_de`, `_registrar_y_disparar_etb`, `disparar_salidas_lote` | ETB, salida, jugada, ataque, daño, etc.; C3-50/54 y C3-39B implementados | No hay evento de anexión/portación; el orden de salidas múltiples es limitado |
| Combate | `dano_de_combate`, `es_imbloqueable`, `es_indestructible`, `destruir_varias` | Fuerza y keywords efectivas en el momento; lotes atómicos C4-35/36 | La revalidación de Armas durante la Guerra de Talismanes y el orden con daño necesitan prueba |
| Expiración | `state.expirar_efectos_fin_turno`, `_proximo_turno` | Purga efectos temporales y devuelve control | No siempre llama a `_revalidar_armas` al expirar capacidad |

## 4. Resultados por grupo

> Las tablas se completan con las sondas de los tres frentes de auditoría
> (A/E/H, B/C, D/F/G). Cada fila indica cobertura, función real, evidencia y
> confianza.

### A. Capacidad de portar varias Armas y pérdida de habilidades

| Caso | ¿Cubre? | Cómo / qué falta | Evidencia | Confianza |
|---|---|---|---|---|
| A01 | **Sí** | `capacidad_armas` + `_validar_portador_arma` + `_revalidar_armas`: cap 2, B silencia al portador al entrar; se conserva B y A va al Cementerio del dueño con razón `capacidad_armas`. | Sonda A01: `Action.jugar(B)` legal; tras `aplicar`, `armas=[B]`, A en Cementerio. | Seguro |
| A02 | **Parcial** | `_revalidar_armas` hace una sola pasada y no itera tras las salidas. Si B (fuente del silencio) sale, la capacidad vuelve, pero la decisión de exceso no se corrige; si el silencio era de instancia, el portador sigue silenciado. | Sonda A02: vector `[B,A]` → sale B, cap vuelve a 2; con silencio de instancia, cap sigue 1; vector `[A,B]` → sale A y B queda silenciado. | Seguro |
| A03 | **Parcial** | La capacidad puede venir de un aura de A. Al silenciar A, `capacidad_armas` cae y se conserva la última Arma por orden del vector; no se comprueba si la Arma conservada es la fuente de capacidad. | Sonda A03: `[A,B]` → sale A; `[B,A]` → queda A silenciada y sale B. | Seguro |
| A04 | **No** | `_validar_portador_arma` consulta `capacidad_armas` antes de que la Arma entrante esté en juego/anexada; no evalúa la continua de capacidad de la propia Arma que se juega. | Sonda A04: cap 1, A anexada, B con `capacidad_armas:2` → `GameError ... ya porta el maximo de 1 Arma(s)`. | Seguro |
| A05 | **No** | No existe primitiva «esta Arma no cuenta para el límite»: `capacidad_armas` solo agrega enteros y `_cumple_requisitos_portador` no admite clave de exclusión (una clave desconocida falla cerrada). | Sonda A05: `requisitos_portador_continuos={"no_cuenta": True}` y `{"condicion": ...}` → False. | Seguro |
| A06 | **No** | Misma carencia que A05; tampoco hay reanexión automática al terminar el silencio de A. | Sonda A06: A fuente de capacidad, `[B,A]`, silencio de A → sale B; al expirar, cap vuelve a 2 pero B sigue en Cementerio. | Seguro |
| A07 | **Parcial** | `efectos.poner_en_juego` calcula huecos y, si compiten más Armas, abre una elección de «cupo» al controlador del efecto; no hay desempate por «última jugada» ni APNAP para ese cupo. | Sonda A07: dos Armas, cap 1 → estado `pendiente_cupo_portador`, elección con A y B. | Seguro |
| A08 | **Parcial** | Jugada y puesta en juego usan `portador.armas.append`; `_revalidar_armas` usa el orden del vector. El criterio real es «última anexada», sin distinguir «jugada» de «puesta en juego». | Sonda A08: A jugada, B puesta por efecto → `[A,B]`; al perder capacidad queda B y A sale. | Seguro |
| A09 | **Parcial** | No existe «puede portar cualquier número»: `capacidad_armas` es un entero. El recorte genérico a 1 funciona con `n=4`. | Sonda A09: cap 4 con 4 Armas; tras silenciar la capacidad, cap 1, queda la última y las otras 3 salen. | Seguro |
| A10 | **Sí** | `_prohibicion_portar_arma` se consulta en `_revalidar_armas`, no en el Paso A antes de entrar. Tras anexarse B, la prohibición alcanza a todas las Armas, incluida B (autoexpulsión). | Sonda A10: `_validar_portador_arma` antes de entrar = True; tras entrar y revalidar, A y B salen con razón `prohibicion_portar_arma`. | Seguro |

### B. Habilidades propias, externas, puntuales y continuas

| Caso | ¿Cubre? | Cómo / qué falta | Evidencia | Confianza |
|---|---|---|---|---|
| B01 | **Sí** (con matiz) | `keywords_con_auras` conserva auras externas de Arma no silenciada al silenciar al portador; al silenciar A desaparece. Matiz: la máscara OR no distingue dos fuentes idénticas; `tiene_keyword_por_aura` no sirve con el portador silenciado. | Sonda B01: `ind=True` → silenciar Aliado `True` → silenciar Arma `False` → fin de turno `True`. | Seguro |
| B02 | **Sí** | `conceder_keyword(duracion="permanente")` crea un efecto persistente; el silencio lo enmascara y al expirar vuelve. La continua del Arma no se toca. Límite: si la fuente no es Arma, sus keywords se pierden durante el silencio del portador. | Sonda B02: durante silencio `furia=False`, `ind=True`; tras fin de turno `furia=True`, `ind=True`. | Seguro |
| B03 | **Parcial** | La conducta es correcta (Furia por aura del Arma se mantiene, cae al silenciar el Arma y vuelve), pero no se guarda qué fuente aporta cada keyword. | Sonda B03: inicial `True`; silenciado `True`; Arma silenciada `False`; fin de turno `True`; `tiene_keyword_por_aura=False`. | Seguro |
| B04 | **Sí** | Silencio continuo calculado en `_estado_silencio_calc`; `_auras_de_calc` descarta fuentes silenciadas. Al silenciar A cesa el silencio del portador y se recalculan capacidad/activadas. Nada ya resuelto se revierte. | Sonda B04: `silenciada(p)=True` → silenciar A → `False`; `puede_activar` vuelve a `True`. | Seguro |
| B05 | **Parcial** | Soporta varios `EFECTO_SILENCIO` con expiraciones distintas y mezcla instancia+continua. Falta el “momento de comprobación de capacidad”: `_revalidar_armas` solo corre al cerrar la acción. | Sonda B05: sigue silenciado tras fin de turno y cesa al comenzar el turno de P1; con capacidad caída y recuperada antes de revalidar, no sale ninguna Arma. | Seguro |
| B06 | **Sí** | «No utilizar» = restricción `prohibe:"activar"/"disparar"`; no toca `capacidad_armas`. «Perder» = `EFECTO_SILENCIO`, que sí tumba las auras propias y con ello la capacidad. | Sonda B06: con `prohibe activar` → cap 2, 2 Armas, `puede_activar=False`, no se retiran; con `perder_habilidad` → cap 1 y sale la sobrante. | Seguro |
| B07 | **Parcial** | `entrada_sin_habilidad` crea `EFECTO_SILENCIO` con origen propio; `keywords_con_auras` **no** concede keywords de auras externas, pero `fuerza_efectiva` **sí** suma la Fuerza del Arma. Inconsistencia y falta el flujo “anexada al entrar”. | Sonda B07: `ind=False`, `fuerza=5` (base 3) durante el silencio; al próximo turno `ind=True`. | Poco Seguro |
| B08 | **Parcial** | Un efecto puede alcanzar varios objetivos, pero `_silenciar_cartas` consulta protección en vivo por objetivo y no hay snapshot atómico; el DSL no distingue «simultáneo» de «y luego». | Sonda B08: `todas=True` silencia a ambos. C03: `[protector, aliado]` silencia al Aliado; `[aliado, protector]` no. | Seguro |

### C. Protección frente a pérdida de habilidades

| Caso | ¿Cubre? | Cómo / qué falta | Evidencia | Confianza |
|---|---|---|---|---|
| C01 | **Parcial** | `no_pierde_habilidad` se aplica siempre a la propia fuente: `_protegidas` añade `inst.uid` ignorando `ambito`. Un Arma con `ambito:"portador"` protege al Arma, no al portador. Como restricción aliado+alcance controlador, la protección gana al silencio de la misma fuente. | Sonda C01: `protegida(aliado)=False`, `protegida(arma)=True`, `silenciada(aliado)=True`; con restricción aliado, `protegida=True`, `silenciada=False`. | Seguro |
| C02 | **Parcial** | Protecciones acumuladas sin orden; vencen al silencio. No hay prioridad por antigüedad/entrada/controlador. «Solo el portador» no es expresable (restricción aliado+alcance controlador alcanza a todos). `fuentes_bloqueadas` sí distingue tipo/controlador de fuente. | Sonda C02: `protegida=True`, `silenciada=False`; al silenciar la fuente protectora, `silenciada=True`. | Seguro |
| C03 | **Parcial** | La secuencia se resuelve contra estado vivo: `_silenciar_cartas` comprueba protección por objetivo y `_protegidas` excluye fuentes ya silenciadas. La protección del Arma hacia su portador no existe. | Sonda C03: `prot_primero` → hechas `[prot, aliado]`; `aliado_primero` → hechas `[prot]`, Aliado no silenciado. | Seguro |
| C04 | **Sí** | La rama de silencio de `keywords_con_auras` conserva keywords de Arma no silenciada; `es_indestructible` la consulta y `destruir` la respeta. Si también se silencia A, desaparece. | Sonda C04: portador silenciado → `ind=True`, `destruir=[]`; + Arma silenciada → `ind=False`, `destruir=[uid]`. | Seguro |
| C05 | **Parcial** | (i) Protección impresa = continua `no_pierde_habilidad` de la propia fuente; funciona y evita que la silencien. (ii) Protección concedida por un Arma al portador: imposible, mismo hueco que C01. | Sonda C05: `perder_habilidad=[]`; declaración `no_pierde`+`silencia` deja `silenciada=False`; con `ambito:"aliados_propios"` solo protege a la fuente. | Seguro |
| C06 | **Parcial** | `prohibe_ganar_habilidades` bloquea concesiones nuevas, conserva impresas y ya aplicadas, y no toca Fuerza ni capacidad. La pata «A protege al Aliado» depende de C01/C02. | Sonda C06: `quitar=[]` (protegido), `conceder=[]`, `fuerza=5`; `no_ganar` no reduce capacidad. | Poco Seguro |
| C07 | **Parcial** | Dos rutas: estado `inmune_oponentes` y restricción `ser_afectado` + `fuentes_bloqueadas`. Ambas comparan el controlador del efecto con el controlador de la carta afectada, no con el dueño del Arma. La restricción no puede limitarse al portador. | Sonda C07: fuente rival → `[]`; fuente propia → silencia; restricción ally-wide también protege a otro Aliado. | Poco Seguro |
| C08 | **Sí** | `_revalidar_armas` recorta sobrantes y `_soltar_arma` usa la ruta común: al Cementerio del dueño, sin destrucción. Indestructible no interviene en esa salida. | Sonda C08: Arma con `no_pierde_habilidad` propia sale igual; `eventos destruccion=0`; razón `capacidad_armas`. | Seguro |

### D. Momentos, declaraciones y resolución de eventos

| Caso | ¿Cubre? | Cómo / qué falta | Evidencia | Confianza |
|---|---|---|---|---|
| D01 | **Parcial** | No hay evento nativo de portación/anexión. Lo más cercano es un observador `entrada` con `tipos_entrada:["Arma"]` o `jugada` (#071), pero dispara para cualquier Arma que entre, no solo para el Aliado que la porta. Las disparadas capturadas se resuelven aunque la fuente pierda habilidades. | Sonda D01: Aliado propio y rival con el mismo observador; se juega el Arma sobre el propio y su ETB lo silencia → disparan **los dos** Aliados; mano `1→2`. | Seguro |
| D02 | **Sí** | La legalidad se revalida al resolver (`_paso_d_y_e_jugada` → `_resolver_entrada_jugada` → `_validar_portador_arma`); si falla, el Arma va al Cementerio del dueño con razón `arma_sin_portador_durante_jugada`; el coste pagado no se devuelve. | Sonda D02: se anuncia la segunda Arma, se silencia al portador en la ventana (cap 2→1) y se cierra → Arma a Cementerio, `jugada_interrumpida`, `portador.armas=[a1]`. | Seguro |
| D03 | **Sí (resuelve) / Parcial (fuente no anexada)** | La activada pagada abre Paso D y al reanudar `habilidad_programa_paso_e` no comprueba `C.silenciada(fuente)` ni que el Arma siga anexada; solo `marco.cancelada`. | Sonda D03: se silencia el Arma en la ventana → la habilidad igualmente roba 1; si además se silencia al portador y el Arma sale, la activada igualmente resuelve. | Seguro |
| D04 | **Sí (recálculo) / Parcial (salida)** | Fuerza, Indestructible y bloqueo se recalculan en vivo; la pérdida de capacidad se recorta al terminar la acción, conservando la última Arma. Si el portador muere, sus Armas salen con `portador_a_cementerio`. No hay ventana ni elección para la salida por capacidad. | Sonda D04: el plan de daño cambia al silenciar el Arma; la salida por capacidad no abre ventana. | Seguro |
| D05 | **Sí** | `destruir` con `carta=UID` usa `destruir_varias([c])`: cada instrucción es un lote atómico; dos instrucciones son secuenciales. Un lote conjunto evalúa todas las protecciones sobre el mismo estado inicial. | Sonda D05: `[destruir A, destruir Aliado]` → ambos salen; `destruir_varias([A, Aliado])` → A sale y el Aliado sobrevive si A le daba Indestructible. | Seguro |
| D06 | **Sí** | Furia se comprueba al declarar ataque (`es_con_furia`) e Imbloqueable al declarar bloqueo (`es_imbloqueable`); no hay derechos fijados, cada punto reevalúa. | Sonda D06: ataque declarado con Furia del Arma; tras silenciar el Arma, el ataque no se revierte, `imbloqueable=False` y el bloqueo se declara. | Seguro |
| D07 | **Parcial** | La capacidad es un aura, pero la revalidación solo ocurre tras una acción; `_concluir_efectos_de_turno` expira y despacha salidas, pero **no** llama `_revalidar_armas`. `_hay_capacidad_armas` ignora la capacidad concedida por conversión. | Sonda D07: capacidad temporal vencida → cap 1 pero 2 Armas siguen anexadas hasta `_revalidar_armas`; con capacidad concedida por conversión, `capacidad_armas()` devuelve 1. | Seguro |
| D08 | **Parcial** | `_revalidar_armas` saca todas las sobrantes antes de despachar disparadas; no hay intercalado, reversión ni re-revisión posterior. | Sonda D08: 3 Armas con capacidad 2; al quitar la fuente salen A y B antes de que la salida de A devuelva capacidad 2; queda C. | Seguro |

### E. Cambio de controlador, dueño y referencia a «oponente»

| Caso | ¿Cubre? | Cómo / qué falta | Evidencia | Confianza |
|---|---|---|---|---|
| E01 | **Parcial** | No hay elección por jugador: `_revalidar_armas` conserva las últimas N. El destino lo resuelve `state.mover` por dueño, no por controlador. | Sonda E01: portador controlado por P1, A owner P0 y B owner P1, cap 2→1 → queda B; A a Cementerio de P0; sin elección pendiente. | Seguro |
| E02 | **Parcial** | `E.ganar_control` → `_mover_control` arrastra las Armas; la revisión por capacidad/silencio ocurre al final de la acción. No hay segunda revisión específica del cambio de control. | Sonda E02: cambio de control a P1; armas `[A,B]`; luego silencio → queda `[B]` y A sale. | Seguro |
| E03 | **Parcial** | `puede_ser_afectado` y `fuente_bloqueada` miden «oponente» contra el controlador de la carta protegida, no contra dueño ni controlador del Arma. | Sonda E03: Arma owner P0/controller P1 protege al portador; efecto de P0 bloqueado, efecto de P1 permitido. | Seguro |
| E04 | **No** | `_cumple_requisitos_portador` solo admite fuerza/coste/raza/filtro; no hay clave de controlador y los filtros no exponen identidad de controlador. El único desanexado por control es `_mover_control` por `prohibe_ganar_control`/`prohibe_portar`. | Sonda E04: `requisitos_portador_continuos={"filtro":{"controlador":0}}` y `{"controlador":0}` → False. | Seguro |
| E05 | **Parcial** | `efectos.aplicar_programa` ejecuta instrucciones sin `_revalidar_armas` entre ellas; solo `Game.aplicar` revalida al final. | Sonda E05: programa `[ganar_control, perder_habilidad]` → armas intactas; solo tras `_revalidar_armas(force=True)` sale A. | Seguro |
| E06 | **Parcial** | `prohibe_ganar_control` lee restricciones activas (respetan silencio) y se consulta antes de mutar. `_mover_control` no revalida los requisitos genéricos del Arma bajo el nuevo controlador. | Sonda E06: restricción `cambiar_control` en A → `[]`; tras silenciar A → `[uid]` y A sigue anexada. | Seguro |
| E07 | **Parcial** | `_devolver_controles_temporales` devuelve el control y no reanexa nada; el Arma que salió permanece en Cementerio. | Sonda E07: control temporal → silencio → sale A; al devolver control, armas `[B]`, A sigue en Cementerio. | Seguro |
| E08 | **Parcial** | `aliados_propios` usa el controlador actual. Cambiar solo el Arma sin portador válido se rechaza; `_mover_control` deja el Arma en `LINEA_DEFENSA` en vez de `LINEA_APOYO`. | Sonda E08: al cambiar el control del portador, la Furia de «tus Aliados» pasa de P1 a P0; cambiar solo el Arma sin portador válido → `[]`. | Seguro |

### F. Conversiones, cambios de tipo y salida/reentrada

| Caso | ¿Cubre? | Cómo / qué falta | Evidencia | Confianza |
|---|---|---|---|---|
| F01 | **Parcial** | `State.convertir` cambia el tipo y reubica, pero `mover` solo desanexa si la carta sale del juego. El Arma convertida en Aliado sigue en `portador.armas` y, si conserva `ambito:"portador"`, sigue concediendo capacidad; al expirar vuelve y la relación permanece (reanexión implícita). `convertir(a="arma")` está prohibido. | Sonda F01: A convertida a Aliado → `zona=Defensa`, `en armas=True`, `cap 2`, B sigue en Apoyo; al expirar, A vuelve a Arma y sigue en `armas`. | Seguro |
| F02 | **Sí** | `State.convertir` llama `_enviar_armas_sin_portador`: arrastra las Armas al Cementerio del dueño y encola sus salidas. Al volver a Aliado no hay reanexión. | Sonda F02: portador a Oro → A/B a Cementerio, `portador.armas=[]`; al expirar vuelve a Defensa con las Armas aún en Cementerio. | Seguro |
| F03 | **Sí** | Conversión `a="mismo_tipo", sin_habilidad=True` llama `silenciar`; las continuas propias dejan de contar, la capacidad cae y `_revalidar_armas` recorta. La sustitución se modela sobre la misma copia (nombre/fuerza/raza/sin_habilidad), conservando identidad y orden. | Sonda F03: capacidad propia 2 + 2 Armas; tras `sin_habilidad=True`, cap 1, A sale y B permanece. | Seguro |
| F04 | **Parcial** | Convertir el Arma a Tótem no la desanexa; `_revalidar_armas` tampoco comprueba que el anexo siga siendo Arma. Solo `poner_en_castillo` limpia. Si la continua lleva `requiere_tipo:"arma"`, la concesión cesa y la carta puede salir por capacidad, no por anexo ilegal. | Sonda F04: sin `requiere_tipo`, el Tótem sigue en `armas` y concede cap 2; con `requiere_tipo:"arma"`, sale por `capacidad_armas`. | Seguro |
| F05 | **Sí** | `_arrastrar_armas` manda el Arma a la misma zona de destino del portador, en la zona de su dueño. Volver al juego no reanexa. | Sonda F05: portador a Destierro → A a Destierro (owner P0); al volver, A sigue en Destierro y `portador.armas=[]`. | Seguro |
| F06 | **Parcial** | Los requisitos son datos estáticos de `habilidades` y no consultan `C.silenciada(arma)`. El silencio del Arma no desactiva el requisito; el escenario «el silencio vuelve legal la anexión» no se puede producir. | Sonda F06/G08: Arma con requisito continuo de raza, silenciada → `_revalidar_armas` la manda igualmente a Cementerio. | Seguro |
| F07 | **Parcial (inconsistencia)** | `State.convertir(sin_habilidad=True)` llama `silenciar` directamente, sin pasar por `prohibe_perder_habilidad`; `C.silenciada` puede decir `False` mientras `definicion_efectiva.habilidad` está vacía. Dos fuentes de verdad para el mismo estado. | Sonda F07: con `prohibe="perder_habilidad"`, `perder_habilidad=[]` y `silenciada=False`, pero `convertir(sin_habilidad=True)` deja `definicion_efectiva.habilidad=""`. | Seguro |
| F08 | **Parcial** | `_expirar_efectos` quita todos los vencidos en una pasada y reubica conversiones; no hay APNAP ni `_revalidar_armas`. La reanexión automática no existe: la relación sobrevive porque nunca se rompió. | Sonda F08: Arma→Tótem y capacidad extra vencen a la vez; A vuelve a Arma en Apoyo, sigue en `armas`, cap 2; sin revalidación hasta la siguiente acción. | Seguro |

### G. Fuerza efectiva, requisitos de portación y habilidades

| Caso | ¿Cubre? | Cómo / qué falta | Evidencia | Confianza |
|---|---|---|---|---|
| G01 | **Sí** | `_cumple_requisitos_portador` usa `fuerza_efectiva` al validar; el aura del Arma solo alcanza al portador si ya está en `inst.armas`, así que el +2 propio no cuenta antes de anexar. Misma ruta para jugar y `poner_en_juego`. | Sonda G01: base 3 / requisito 5 → `GameError`; con +2 de otra fuente valida; ya anexada, la Fuerza pasa a 5 contando el +2 del Arma. | Seguro |
| G02 | **Sí (con matiz)** | Requisito continuo + aura propia negativa: `_revalidar_armas` reevalúa, saca el Arma y la Fuerza vuelve; no hay ciclo. Matiz: la salida por anexo inválido no consulta `puede_salir_del_juego`; un Arma con «no puede salir» sale igual. | Sonda G02: requisito continuo 4, aura −2 → Arma a Cementerio, Fuerza 4; segunda revalidación estable. `dbg9`: `no_puede_salir` no impide la salida. | Seguro |
| G03 | **Sí (según declaración)** | Los requisitos iniciales solo se comprueban al portar; los continuos se reevalúan. El motor soporta ambas lecturas; decide el dato de la carta. | Sonda G03: con `requisitos_portador` el Arma permanece tras el silencio; con `requisitos_portador_continuos` sale a Cementerio. | Seguro |
| G04 | **Parcial** | El requisito continuo de raza funciona, pero no existe aura que conceda raza: `_aplicar_efecto` no tiene efecto `raza`; la raza solo se cambia con `convertir(raza=...)`. «A pierde su habilidad de conversión» no es representable como continua silenciable del Arma. | Sonda G04: conversión temporal a Bestia permite anexar B; al expirar, B sale a Cementerio. | Poco Seguro |
| G05 | **Parcial** | `_revalidar_armas` hace una sola pasada en orden de `portador.armas`, recalculando Fuerza en vivo; la salida de una Arma puede tumbar a la siguiente, pero no hay punto fijo ni regla de circularidad. Una segunda llamada es idempotente. | Sonda G05: A y B con requisito continuo Fuerza 5 y +1 cada una; al sacar B, A también sale en la misma pasada. | Poco Seguro |
| G06 | **No** | No existe `prohibe`/verbo «la Fuerza no puede modificarse»: `_puede_modificar_fuerza` solo cubre el verbo explícito `modificar_fuerza` vía `puede_ser_afectado`. La desaparición de un bono impreso es una recomputación de `fuerza_efectiva` que no consulta inmunidades. | Sonda G06: `ser_afectado` bloquea `modificar_fuerza`, pero no impide que `perder_habilidad` borre el +2 y la Fuerza caiga. | Seguro |
| G07 | **Sí (destrucción) / No hay SBA** | `E.destruir` respeta Indestructible; la Fuerza 0 se puede fijar con `modificar_fuerza(signo="fijar")`. No existe regla automática que destruya por Fuerza 0; si el texto la ordena, es un `destruir` normal. | Sonda G07: Fuerza 0 + Indestructible → `destruir=[]`; tras silenciar el Arma → `[uid]` y Cementerio. | Seguro |
| G08 | **No** | Mismo problema que F06: el requisito «solo puede ser portada por…» es un dato de `habilidades`, no una habilidad silenciable. `_cumple_requisitos_portador` no consulta `C.silenciada(arma)`. | Sonda G08: Arma con requisito continuo de raza y Arma silenciada → `_revalidar_armas` la manda igualmente a Cementerio. | Poco Seguro |

### H. Disparadas, retiradas y dependencias circulares

| Caso | ¿Cubre? | Cómo / qué falta | Evidencia | Confianza |
|---|---|---|---|---|
| H01 | **Parcial** | Una sola pasada de `_revalidar_armas`; la salida de B es irreversible aunque al cesar su continua el portador recupere capacidad. No hay corrección de la decisión inicial ni reentrada. | Sonda H01: vector `[B,A]`, B con continua `silencia` → sale B, cap 2, portador no silenciado; no se reevalúa si B debía salir. | Seguro |
| H02 | **Sí** | `_soltar_arma` usa la ruta común que encola `salidas_armas_pendientes`; `_preparar_salidas_lote` captura solo `salida` y marca `suprimida` si la fuente no puede disparar o estaba silenciada. No emite destrucción. | Sonda H02: salida por capacidad → `salida_dispara`; `destruida` no aparece; Arma silenciada → `suprimida=True`. | Seguro |
| H03 | **Parcial** | `_revalidar_armas` mueve todas las inválidas en el bucle y solo después despacha las salidas; no hay reevaluación tras la primera salida. | Sonda H03: dos Armas con `fuerza_min:99` → ambas a Cementerio; después se dispara la salida de A y silencia al portador. | Seguro |
| H04 | **Parcial** | `_carta_de_referencia` resuelve `{"ref":"portador"}` con `portador_previo`, pero `conceder_keyword` y `conceder_estado` exigen UID entero y rechazan el ref; `modificar_fuerza` sí lo acepta. | Sonda H04: salida con `conceder_keyword {"ref":"portador"}` → no concede nada; `modificar_fuerza` con ref OK. | Seguro |
| H05 | **Parcial** | El silencio continuo se resuelve con punto fijo y corte DAR 7.7, pero la capacidad se recalcula una sola vez después; no hay punto fijo conjunto capacidad/protección. | Sonda H05: A (capacidad 2 + protección) y B (silencio de Armas) → A silenciada, protección False, cap 1, sale A y queda B. | Seguro |
| H06 | **Parcial** | La disparada capturada guarda `puede`/`motivo` y `_resolver_disparo` usa `puede_capturado` sin reconsultar; una salida de fuente ya silenciada se marca `suprimida` al capturar. No hay sonda del intercalado completo. | Evidencia de código `game.py:12186-12203` y H02b para la salida suprimida. | Poco Seguro |
| H07 | **Parcial** | La salida de A dispara su habilidad y silencia B; la capacidad del segundo portador cae, pero no hay cascada dentro de la misma resolución. | Sonda H07: A sale por capacidad; su salida silencia B; `capacidad_armas(p2)=1` pero p2 conserva 2 Armas; solo tras una segunda `_revalidar_armas` sale B. | Seguro |
| H08 | **Parcial** | Combinación de `protegida`/`_protegidas`, silencio de instancia y una pasada de capacidad. La protección de A bloquea el silencio mientras A tenga habilidad; al silenciar A, cesa y el silencio pasa. No hay bucle de capacidad/protección. | Sonda H08: con A activa, silencio externo `[]`; tras silenciar A, `protegida=False`, silencio `[portador]`, cap 1 y sale A. | Seguro |

## 5. Huecos técnicos consolidados

> Consolidado de los 66 casos. Resultado: **19 Sí**, **41 Parcial**, **6 No**.
> La clasificación «Parcial» incluye los casos marcados «Sí (resuelve) /
> Parcial (fuente)»: se cuenta la parte no cubierta.

| Grupo | Sí | Parcial | No |
|---|---:|---:|---:|
| A (A01–A10) | 2 | 5 | 3 |
| B (B01–B08) | 4 | 4 | 0 |
| C (C01–C08) | 2 | 6 | 0 |
| D (D01–D08) | 3 | 5 | 0 |
| E (E01–E08) | 0 | 7 | 1 |
| F (F01–F08) | 3 | 5 | 0 |
| G (G01–G08) | 4 | 2 | 2 |
| H (H01–H08) | 1 | 7 | 0 |
| **Total** | **19** | **41** | **6** |

1. **Protección dirigida al portador.** `no_pierde_habilidad` se aplica
   siempre a la propia fuente y `SELECTORES` no tiene `portador`. Afecta a
   C01–C03, C05(ii), C06 y C07. Funciones: `continuas._protegidas`,
   `continuas.SELECTORES`, `restriccion_alcanza_carta`.
2. **Revalidación de Armas sin punto fijo.** `_revalidar_armas` hace una sola
   pasada y no revalida tras las disparadas de salida. Afecta a A02, A09, B05,
   D08, E05, G05, H01, H03, H05, H07 y H08. Funciones: `_revalidar_armas`,
   `despachar_armas_sin_portador`, `Game.aplicar`.
3. **«Arma que no cuenta para el límite».** No existe primitiva. Afecta a A05
   y A06. Funciones: `capacidad_armas`, `_cumple_requisitos_portador`,
   `_Declaracion`.
4. **Capacidad auto-habilitante del Arma entrante.** La validación consulta la
   capacidad antes de que la propia Arma esté anexada. A04. Función:
   `_validar_portador_arma`.
5. **Requisito de portador por identidad de controlador/dueño.** No hay clave
   ni filtro. E04, E06. Funciones: `_cumple_requisitos_portador`,
   `filtros.py`.
6. **`conceder_keyword`/`conceder_estado` con `ref="portador"`.** Solo aceptan
   UID entero; `modificar_fuerza` sí resuelve el ref. H04. Funciones:
   `efectos._keyword_verbo`, `efectos.conceder_estado`.
7. **Evento de anexión/portación.** No existe en `EVENTOS_CONOCIDOS` ni hay
   flujo «anexada al entrar»; el observador `entrada` de Armas dispara para
   cualquier Arma, no solo para el portador. B07, D01. Funciones:
   `state.mover`, `_preparar_etb_lote`, `Game.disparar_evento_lote`.
8. **Consistencia de «entra sin habilidad».** Bloquea keywords de Armas pero
   no su Fuerza; no hay flujo de anexión al entrar. B07, F07. Función:
   `keywords_con_auras` / `fuerza_efectiva`.
9. **Atomicidad multiobjetivo.** `_silenciar_cartas` consulta protección en
   vivo por objetivo; no hay snapshot. B08, C03, C04. Función:
   `_silenciar_cartas`.
10. **«Oponente» respecto a dueño/controlador del Arma.** Se mide contra el
    controlador de la carta afectada. C07, E03. Función: `fuente_bloqueada`.
11. **Cambio de control de un Arma sola.** `_mover_control` la deja en
    `LINEA_DEFENSA` y no revalida requisitos genéricos. E04, E06, E08.
12. **Desempate de anexión simultánea.** El cupo se resuelve por elección del
    controlador, no por «última jugada». A07, A08. Función:
    `efectos.poner_en_juego`.
13. **Capacidad «cualquier número».** `capacidad_armas` es un entero. A09.
14. **Procedencia de keywords.** La máscara OR no distingue dos fuentes
    idénticas. B01, B03.
15. **Capacidad concedida por conversión oculta.** `_hay_capacidad_armas`
    ignora `declaraciones_concedidas`, así que la capacidad temporal de una
    conversión no se ve. D07, F08. Funciones: `_hay_capacidad_armas`,
    `capacidad_armas`.
16. **El anexo convertido no se desanexa.** `_revalidar_armas` no comprueba
    que la carta siga siendo Arma; solo `poner_en_castillo` limpia. F01, F04.
    Funciones: `_revalidar_armas`, `State.convertir`.
17. **La expiración no revalida Armas.** `_concluir_efectos_de_turno` y
    `expirar_efectos_*` no llaman `_revalidar_armas`. D07, F08. Funciones:
    `Game._concluir_efectos_de_turno`, `GameState.expirar_efectos_*`.
18. **Conversión «sin habilidades» esquiva la protección.** `State.convertir`
    llama `silenciar` directo, sin `prohibe_perder_habilidad`; además
    `definicion_efectiva` y `C.silenciada` pueden discrepar. F07. Función:
    `State.convertir` / `definicion_efectiva`.
19. **Los requisitos de portador no son silenciables.** Se leen del JSON sin
    consultar `C.silenciada(arma)`; no se distingue requisito impreso de
    habilidad. F06, G08. Función: `_cumple_requisitos_portador`.
20. **La salida por anexo inválido no consulta «no puede salir del juego».**
    `_soltar_arma` mueve directo. G02 (variante), C08 (variante). Funciones:
    `_soltar_arma`, `State._enviar_arma_sin_portador`.
21. **No existe «la Fuerza no puede modificarse».** `_puede_modificar_fuerza`
    solo cubre el verbo explícito; `fuerza_efectiva` recomputa los bonos sin
    consultar inmunidades. G06. Funciones: `fuerza_efectiva`,
    `_puede_modificar_fuerza`.
22. **La activada pendiente no revalida la fuente en el Paso E.**
    `habilidad_programa_paso_e` no comprueba silencio ni anexión. D03.
    Función: `habilidad_programa_paso_e`.

## 6. Siguiente paso

La matriz se cerró y se remitió al subagente especialista. El documento de
respuestas está en:

`Resoluciones Interacciones Complicadas/Mezcla Portar armas + Proteccion y
Perdida de habilidades/Respuesta a Interacciones de Lote_MD_PA_Perdida_
Proteccion_Habilidades_y_Portar_Armas.md`

La implementación y las pruebas derivadas se registran en
`Documentacion/jugabilidad/MD_PA_IMPLEMENTACION_RESULTADO.md`. Las cartas
ficticias `FIC-MDPA-*` viven solo en `tests/ficticias_md_pa.py` y no forman
parte del catálogo real.
