# F4 Oleada 1: area de costes (D.AUTOCOSTE, D.COSTEDECL, D.COSTE)

## Alcance y cambios
- **D.AUTOCOSTE** (`costes.py`): `Coste.fuente_propia` + `_seleccionar_fuente`. Declaracion `{"tipo":"accion","accion":"destruir|desterrar|barajar|descartar|pagar","fuente":true}`. La zona de la fuente decide la legalidad (Destruir solo en juego; Desterrar salvo Destierro; Barajar salvo Castillo; Descartar solo Mano; «pagar» = Oro de Reserva a Oro Pagado). Funciona para cualquier zona de la fuente (listo para D.ACTFUERA). Consulta pura (`puede_pagar_accion(..., fuente=)`), validacion previa al cobro, `jugandose` excluido, inmunidad a efectos no impide pagar un coste.
- **D.COSTEDECL**: `coste_activacion_declarado` admite Descartar/Barajar/Desterrar/Botar/Destruir/«pagar» (`n`, `oro`, `zona`, `filtro` nombrado, `fuente`, `deja_referencia`). `validar_pago_accion` (pura) se ejecuta antes de marcar uso o cobrar; `acciones_legales` enumera las combinaciones de UID. `_normalizar_coste_disparador` admite las mismas acciones; la eleccion de cartas del pago de disparadas se generalizo (Descartar ya existente sin cambios). `deja_referencia` ya se guarda en `CostePagado.referencia` (Descartar), pero NO se pasa al programa (ver pendientes).
- **D.COSTE** (`modcoste.py`, nuevo): `coste_propio` (reducir/aumentar propio, `por_cada` con contadores `aliados_controlados`, `mano_otras`, `controladas_filtro`, `oros_mas_que_rival`, condiciones `no_controlas`/`controlas_como_maximo`/`controlas_al_menos`, suelo `minimo`) y `modificadores_coste` (continuas `aplica: en_juego|jugar`, objetivo propias/oponentes/todas, tipo, filtro). `Game.coste_efectivo`, `coste_adicional_total`, `coste_en_juego`, `def_filtrable`. Los filtros de coste de destruir/desterrar/barajar en juego y de los costes ven el coste en juego (E.COSTE0). `prohibe_reducir_costes` anula tambien estas reducciones. #167 Rugido no se toca.
- Fuera de area (minimos): `efectos.destruir` resuelve filtros por nombre; `_cargar_programas` acepta entradas con solo `coste_propio`/`modificadores_coste`; `test_poner_en_juego_disparadores` test_42 usa `subir` como coste no soportado (Destruir ya lo esta).

## Cartas (`datos/programas/oleada1_costes.json`, `tests/test_cartas_oleada1_costes.py`)
- **#225 Onsen: completa** (ETB buscar + activada con autocoste Destruir y `repartir` 5).
- #233 Miguel Grau: solo cl. 2 (Barajarlo para Destruir carta coste <=2). Pendiente cl. 1 (barajar «de los Cementerios», ECL-011) y cl. 3.
- #246 Arcanistas: solo cl. 4 (Descartar, modal barajar no Oro / buscar). Pendiente ETB buscar y jugar sin pagar.
- #013/#093 Asmodeus: solo la continua de coste. No conectado: ETB (alcance «sus cartas» = en juego por defecto del DAR, pero poner en el fondo varias con orden requiere decision) y activada «hasta dos del fondo de un Castillo» (eleccion del Castillo).
- No conectadas: #258 Ciudad de los Cesares (Anular como activada), #215 Yelmo Jepresh (falta pasar la referencia del coste al `mostrar`).

## Criterios y dudas
- E.COSTE0 («en juego: impreso + modificadores continuos») esta aplicado en `def_filtrable`. **No se canonizo como CP-044**: se aplica en consultas de filtro (no hay un evento de aplicacion unico que emitir sin ruido); queda para el director decidir su CP. CP-044..049 sin usar.
- Suelo concurrente: `coste_suelo` 0 por defecto es «sin suelo»; con un suelo propio y otro de la copia se toma el menor solo si el de la copia es > 0.
- «Cuesta un Oro adicional afectar» (Herácles, Fision, Colmillo) y recargos «este turno» (#139) no estan: requieren D.REST2 / efectos temporales.
- Costes ligados a una sola opcion de `elegir_entre` en activadas: no implementado (hace falta decidir si la opcion se elige en el Paso A y si se ofrece una opcion impagable).

## Pruebas
`test_costes_oleada1.py` (38), `test_modificadores_coste.py` (35), `test_cartas_oleada1_costes.py` (15). Roja: contra HEAD 28 de los 31 primeros tests fallan/erran (API inexistente). Resultado: 91/91 suites, `test_costes.py` OK, validadores, `--check` de reimpresiones y `auditar_partidas` sin hallazgos.
