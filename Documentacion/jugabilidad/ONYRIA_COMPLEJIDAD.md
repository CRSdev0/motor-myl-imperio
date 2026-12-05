# Complejidad y plan de lotes de la edicion Onyria

Generado por `tools/analizar_onyria.py`. No editar a mano.

- Fichas totales: **384** | disenos unicos: **281** | variantes agrupadas: **103**.
- Reimpresiones exactas de ediciones previas (Vigilantes/Dracula/Libertadores): **24** disenos (**26** fichas).
- Puntuacion heuristica: **4..35** | lotes planificados: **44**.

## Distribucion por dificultad

| Nivel | Etiqueta | Criterio | Disenos unicos | Fichas |
|---|---|---|---:|---:|
| N1 | Base | 1-2 clausulas, primitivas directas | 43 | 56 |
| N2 | Simple | 2 clausulas, eleccion o disparador simple | 45 | 69 |
| N3 | Media | 2-3 clausulas, varias condiciones, zonas o reduccion de coste | 75 | 100 |
| N4 | Compleja | 3-4 clausulas, combate/control/escalado o mecanica especial | 81 | 109 |
| N5 | Compuesta | multi-modo, copia/reemplazo o interaccion compuesta | 37 | 50 |

## Resumen de fases

Cada lote agrupa disenos unicos por dificultad (8 en F0-F2, 6 en F3 complejas y 4 en F4 compuestas); las variantes (Foil, SP, Legendaria, Secreta, Promo) se implementan junto a su representante.

| Fase | Descripcion | Lotes | Disenos unicos |
|---|---|---:|---:|
| F0 | Reimpresiones exactas de ediciones previas | 3 | 24 |
| F1 | Nivel 1-2 (Base y Simple) | 10 | 77 |
| F2 | Nivel 3 (Media) | 9 | 70 |
| F3 | Nivel 4 (Compleja / mecanica especial) | 13 | 77 |
| F4 | Nivel 5 (Compuesta) | 9 | 33 |

## Plan de lotes por dificultad

| Lote | Fase | Nivel | Cartas (disenos unicos + variantes) |
|---:|---|---|---|
| 01 | F0 | N2 Simple | 3322 Invocar Anfibios (ref vigilantes #195); 3306 Hem Hem Real (ref vigilantes #223); 3294 Santa Diestra (ref vigilantes #211); 3301 Guitarra Morisca (ref vigilantes #218); 3278 Nanna (ref dracula #1172); 3309 Hidromiel (ref vigilantes #226); 3383 Dragón Dorado (ref libertadores #2246); 3297 Carro de Sol (ref vigilantes #214) |
| 02 | F0 | N3 Media | 3299 Legión de Honor (ref vigilantes #216); 3307 Abu Simbel (+1 var; ref vigilantes #224); 3296 Salmón del Saber (ref vigilantes #213); 3291 Camino del Inca (ref vigilantes #208); 3303 Grimorio (ref vigilantes #220); 3308 Onsen (ref vigilantes #225); 3298 Yelmo Jepresh (ref vigilantes #215); 3305 Udjat (ref vigilantes #222) |
| 03 | F0 | N5 Compuesta | 3295 Tetramorfo (ref vigilantes #212); 3293 Compendium Maleficarum (ref vigilantes #210); 3290 Huitzilín (ref vigilantes #207); 3302 Directorium Inquisitorum (ref vigilantes #219; en_vez_de); 3300 Flor de Lis (ref vigilantes #217); 3315 Dulce Canasta (ref vigilantes #236); 3304 Was (ref vigilantes #221); 3014 Drácula (+1 var; ref libertadores #2247) |
| 04 | F1 | N1 Base | 3265 Ventisca; 3100 Axel (+1 var); 3286 Planta de la Juventud; 3384 Ciempiés SP; 3062 Carnacki; 3282 Momificar; 3071 Forma de Niebla; 3176 Maldición en la Tormenta |
| 05 | F1 | N1 Base | 3260 Sabuesos de Arawn; 3288 Ama-no-Saka-hoko; 3340 ¡Aquí Están Todos Locos!; 3043 Watson; 3150 Invocar Ángeles (+1 var); 3287 Capilla de los Susurros; 3094 Dulgruss (+1 var); 3114 Espada de San Jerónimo (+1 var) |
| 06 | F1 | N1 Base | 3136 Ismael (+1 var); 3139 Arthur Gordon Pym (+1 var); 3148 Cae la Casa Usher (+1 var); 3261 Cerbero; 3289 Hacha Solar; 3024 Allan Quatermain; 3042 Dinosaurio Megalosaurus; 3072 Gatling |
| 07 | F1 | N1 Base | 3122 Híbridos (+1 var); 3133 Ziroonderel (+1 var); 3151 Los Descarnados (+1 var); 3157 Ciudad sin Nombre (+1 var); 3269 Dodomeki; 3284 Escorpión de Seth; 3292 Hervidero de Sangre; 3327 Y Vivieron Felices |
| 08 | F1 | N2 Simple | 3143 Abdul Alhazred (+1 var); 3144 Dr. Armitage (+1 var); 3323 Golpe Fulminante; 3334 Sabiduría de la Oruga; 3017 Frankenstein o el Nuevo Prometeo (+1 var); 3027 ¡Vive! (+1 var); 3110 ¡Elemental! (+1 var); 3124 Mycroft Holmes (+1 var) |
| 09 | F1 | N2 Simple | 3140 Abd-El-Kerim (+1 var); 3263 Felipe Augusto; 3380 Pistola de dos Cañones; 3041 Mr. Hyde; 3070 Catalepsia; 3093 Lurulu (+1 var); 3096 Mr. Smee (+1 var); 3104 Melmoth el Errabundo (+1 var) |
| 10 | F1 | N2 Simple | 3108 Viaje Temporal (+1 var); 3128 Tormenta Feroz (+1 var); 3129 Gente Reptil (+1 var); 3175 Espectro del Padre; 3177 Espectros Vindicantes; 3285 Batalla de Trafalgar; 3029 Nautilus; 3040 Devil Owl |
| 11 | F1 | N2 Simple | 3050 Mana-Yood-Sushai; 3053 Humpty Dumpty; 3075 Antártica; 3087 Serpiente Verde (+1 var); 3101 Profesor Challenger (+1 var); 3111 Danza del Cuchillo (+1 var); 3146 Mi-Go (+1 var); 3153 Guía del Guardián (+1 var) |
| 12 | F1 | N2 Simple | 3373 Haquika Tasherit; 3037 En las Montañas de la Locura (+1 var); 3054 Cheshire; 3060 Hombre Invisible; 3065 Jack; 3080 La Isla del Tesoro (+2 var); 3083 Gabriel-Ernest (+1 var); 3112 Ataque Feérico (+1 var) |
| 13 | F1 | N2 Simple | 3156 Gran Maelström (+1 var); 3160 El Último Hombre (+1 var); 3348 Atenea en Wonderland; 3357 León Indiferente; 3385 Red de Plata |
| 14 | F2 | N3 Media | 3007 Alicia (+1 var); 3045 Otto Lidenbrock; 3047 Noth-Yidik; 3127 Come Tiempo (+1 var); 3131 Nyctelios (+1 var); 3132 Ángel Eistibus (+1 var); 3135 Oruga Feérica (+1 var); 3141 Randolph Carter (+1 var) |
| 15 | F2 | N3 Media | 3147 El Horla (+1 var); 3264 Cristalino Amarillo; 3270 Vlad Tepes; 3271 Ilunga Mbili; 3333 Alicia en Wonderland; 3349 Nefertiti de Corazones; 3353 Aventuras de Sancho; 3364 Dorotea |
| 16 | F2 | N3 Media | 3030 Poción del Mal (+1 var); 3038 Viaje al Centro de la Tierra (+1 var); 3057 Sandokán; 3086 John Trelawney (+1 var); 3095 Conejo Puntual (+1 var); 3109 Semilla de Destrucción (+1 var); 3130 Kib (+1 var); 3155 Esfinge Antártica (+1 var) |
| 17 | F2 | N3 Media | 3276 Lamia; 3281 De Rodillas; 3318 Envidia Mortal; 3331 R. L. Stevenson; 3345 Huevos de Oro; 3361 Biblioteca de Caballería; 3371 Jaculus; 3033 Londres |
| 18 | F2 | N3 Media | 3034 Nunca Jamás; 3085 Prendick (+1 var); 3117 Casa de Opio (+1 var); 3121 Dinosaurio Stegosaurus (+1 var); 3123 Gnoll (+1 var); 3158 El Mundo Perdido (+1 var); 3268 Abramelin; 3272 Odiseo |
| 19 | F2 | N3 Media | 3275 Mama Uqllu; 3280 Ritual de Sombras; 3319 Manzana Envenenada; 3320 Espejo Mágico; 3330 E.A. Poe; 3347 Flechero; 3355 Dolor de Rocinante; 3376 Bestia de Gevaudan |
| 20 | F2 | N3 Media | 3382 Sheut; 3012 Estaca (+1 var); 3013 Transilvania; 3018 Moby Dick; 3025 Van Helsing; 3031 Garfio Pirata; 3051 Muerte Roja; 3073 Espada de Akmallah |
| 21 | F2 | N3 Media | 3074 París (vigilia_oponente); 3081 Pulpo Colosal (+1 var); 3089 Bokrug (+1 var; dano_al_destierro); 3097 Corsario Negro (+1 var); 3115 Pegana (+1 var); 3274 Dís Pater; 3277 Orcus; 3311 Caperucita Roja |
| 22 | F2 | N3 Media | 3312 Lobo Malvado; 3316 Blanca Nieves; 3317 Reina Bruja; 3336 Jabberwocky Desatado; 3343 Puertas Grandes y Pequeñas; 3379 Don de Amma |
| 23 | F3 | N4 Compleja | 3098 Capitán Flint (+1 var; cuando_mostrado); 3099 Jonathan Harker (+1 var; debe_atacar_solo); 3058 Quasimodo (solo_ataca_turno_entra,doble_dano); 3279 Cleopatra VII (elegir_raza_etb); 3329 H.P. Lovecraft (gana_habilidad); 3052 Nodens (intercambio_control) |
| 24 | F3 | N4 Compleja | 3056 Long John Silver (cuando_mostrado); 3149 A Través del Espejo (+1 var; gana_habilidad); 3044 Nemo; 3046 Gusano Blanco; 3055 Ahab; 3090 Skarl (+1 var) |
| 25 | F3 | N4 Compleja | 3102 Mina Harker (+1 var); 3106 Primer Shoggoth (+1 var); 3116 Leng (+1 var); 3118 El Cuervo y Otros Poemas (+1 var); 3152 Jauría (+1 var); 3159 La Isla del Doctor Moreau (+1 var) |
| 26 | F3 | N4 Compleja | 3178 Ballesta Abismal; 3266 Veela; 3283 Desafío del Ingenio; 3339 Comité de Animales; 3344 Zapatillas Rojas; 3350 Mesa del Té (en_vez_de) |
| 27 | F3 | N4 Compleja | 3352 Honor del Quijote; 3372 Gersemi; 3378 Animita; 3016 Alicia en el País de las Maravillas (+1 var); 3019 Lupin; 3028 Cuervo Nocturno |
| 28 | F3 | N4 Compleja | 3068 Lucha de Saurios; 3088 Duque Glauru (+1 var); 3091 Gobogeg (+1 var); 3103 Lobon (+1 var); 3107 Lenore (+1 var); 3125 Lord John Roxton (+1 var; cambiar_portador) |
| 29 | F3 | N4 Compleja | 3138 Jane Eyre (+1 var); 3332 Conan Doyle; 3341 Jurado Descontento; 3342 Trampa Dulce; 3346 Capa de Invisibilidad (gana_habilidad); 3354 Amor de Dulcinea |
| 30 | F3 | N4 Compleja | 3356 Batallón de Ovejas (no_puede_bloquear); 3367 Visión Heroica; 3369 Necronomicon; 3370 Trofeo de Cazador; 3377 General Washington; 3008 Dr. Frankenstein (+1 var) |
| 31 | F3 | N4 Compleja | 3010 Reflejo Maldito (+1 var); 3066 Novias de Drácula; 3069 Viaje en Globo; 3134 Tweedledum y Tweedledee (+1 var); 3137 Vathek (+1 var); 3179 Bastón de la Noche |
| 32 | F3 | N4 Compleja | 3338 Desafío de Humpty Dumpty; 3359 Yelmo de Mambrino; 3026 Conde Drácula; 3032 Arpón Ballenero; 3048 Septimus; 3061 Dr. Moreau |
| 33 | F3 | N4 Compleja | 3067 Hundir Barcos; 3079 Veinte Mil Leguas de Viaje Submarino (+2 var); 3082 Dinosaurio Allosaurus (+1 var); 3092 Ithaqua (+1 var); 3113 Lanza Sacra (+1 var); 3313 Cruzar el Bosque |
| 34 | F3 | N4 Compleja | 3314 Descubrir Disfraz; 3325 El Cazador; 3362 Sancho Panza; 3011 Perder la Razón (+1 var); 3021 Shub-Niggurath; 3023 Hook (cuando_mostrado) |
| 35 | F3 | N4 Compleja | 3059 Jim Hawkins; 3105 Lucy (+1 var); 3154 Peacemaker (+1 var); 3328 Julio Verne; 3365 Caballero Espejado |
| 36 | F4 | N5 Compuesta | 3001 El Monstruo (+1 var); 3020 Jabberwocky; 3063 Wendy; 3262 Pipin el Breve |
| 37 | F4 | N5 Compuesta | 3337 Líder del Comité; 3351 Don Quijote; 3366 La Mancha; 3368 Miguel de Cervantes |
| 38 | F4 | N5 Compuesta | 3374 Hattori Hanzo (dano_al_destierro); 3003 Padre Dagon (+1 var); 3006 Dhampir (+1 var; en_vez_de); 3126 Roderick Usher (+1 var; cambiar_portador) |
| 39 | F4 | N5 Compuesta | 3321 Malevolente (elegir_raza_etb); 3358 Regresa la Razón; 3360 Cueva de Montesinos; 3009 Cthulhu (+1 var) |
| 40 | F4 | N5 Compuesta | 3022 Sombrerero Loco; 3049 Angel Gadreel; 3142 Lady Madeline (+1 var); 3145 Mung (+1 var) |
| 41 | F4 | N5 Compuesta | 3375 Imentet; 3002 Sherlock Holmes (+1 var); 3005 Peter Pan (+1 var); 3324 Nombre de Horus |
| 42 | F4 | N5 Compuesta | 3335 El Rey y el Verdugo; 3004 Ángel Vengador (+1 var); 3039 Las Aventuras de Sherlock Holmes (+1 var); 3064 James Moriarty |
| 43 | F4 | N5 Compuesta | 3084 Dorian Gray (+1 var); 3273 Endimión; 3326 Siete Enanos; 3267 Inti |
| 44 | F4 | N5 Compuesta | 3363 Dulcinea |

## Mecanicas comparadas contra ediciones previas

Heuristico sobre los 281 disenos unicos frente al corpus combinado de Vigilantes + Dracula + Libertadores. Marca en **0** las frases sin precedente textual directo.

| Frase | Previas | Onyria | Cartas |
|---|---:|---:|---|
| cambiar de portador | **0** | 2 | 3125 Lord John Roxton, 3126 Roderick Usher |
| cuando sea mostrado | **0** | 3 | 3023 Hook, 3056 Long John Silver, 3098 Capitán Flint |
| con una raza a tu elección | **0** | 2 | 3279 Cleopatra VII, 3321 Malevolente |
| no puede bloquear | **0** | 1 | 3356 Batallón de Ovejas |
| no puedes atacar con otros aliados | **0** | 1 | 3099 Jonathan Harker |
| solo puede atacar el turno que entra | **0** | 1 | 3058 Quasimodo |
| doble de daño | **0** | 1 | 3058 Quasimodo |
| daño al destierro | 2 | 2 | 3089 Bokrug, 3374 Hattori Hanzo |
| oro sin habilidad | 26 | 7 | 3013 Transilvania, 3014 Drácula, 3020 Jabberwocky, 3067 Hundir Barcos, 3074 París, 3319 Manzana Envenenada, ... |
| guerra de talismanes | 14 | 3 | 3031 Garfio Pirata, 3114 Espada de San Jerónimo, 3325 El Cazador |
| al comienzo del bloqueo | 13 | 1 | 3139 Arthur Gordon Pym |
| al comienzo de cualquier fase | 15 | 6 | 3030 Poción del Mal, 3095 Conejo Puntual, 3115 Pegana, 3116 Leng, 3117 Casa de Opio, 3331 R. L. Stevenson |
| en respuesta a | 13 | 2 | 3175 Espectro del Padre, 3343 Puertas Grandes y Pequeñas |
| copia | 31 | 11 | 3039 Las Aventuras de Sherlock Holmes, 3273 Endimión, 3290 Huitzilín, 3291 Camino del Inca, 3295 Tetramorfo, 3303 Grimorio, ... |
| repetir | 2 | 1 | 3109 Semilla de Destrucción |
| no puede ser barajado | 7 | 1 | 3073 Espada de Akmallah |
| vigilia oponente | 7 | 1 | 3074 París |
| si es anulado | 11 | 4 | 3011 Perder la Razón, 3354 Amor de Dulcinea, 3358 Regresa la Razón, 3363 Dulcinea |
| nombra una carta | 14 | 4 | 3293 Compendium Maleficarum, 3333 Alicia en Wonderland, 3344 Zapatillas Rojas, 3347 Flechero |
| reduce su coste | 42 | 17 | 3001 El Monstruo, 3020 Jabberwocky, 3042 Dinosaurio Megalosaurus, 3043 Watson, 3048 Septimus, 3086 John Trelawney, ... |
| sin pagar su coste | 76 | 26 | 3011 Perder la Razón, 3024 Allan Quatermain, 3041 Mr. Hyde, 3048 Septimus, 3054 Cheshire, 3068 Lucha de Saurios, ... |
| gana la habilidad | 6 | 3 | 3149 A Través del Espejo, 3329 H.P. Lovecraft, 3346 Capa de Invisibilidad |
| en vez de | 11 | 3 | 3006 Dhampir, 3302 Directorium Inquisitorum, 3350 Mesa del Té |
| no puede atacar | 4 | 2 | 3101 Profesor Challenger, 3143 Abdul Alhazred |

## Disenos con mecanicas especiales a revisar

| # | Carta | Tipo | Nivel | Score | Mecanicas |
|---:|---|---|---|---:|---|
| 3074 | París | Tótem | N3 | 22 | vigilia_oponente |
| 3089 | Bokrug | Aliado | N3 | 22 | dano_al_destierro |
| 3098 | Capitán Flint | Aliado | N4 | 11 | cuando_mostrado |
| 3099 | Jonathan Harker | Aliado | N4 | 13 | debe_atacar_solo |
| 3058 | Quasimodo | Aliado | N4 | 14 | solo_ataca_turno_entra, doble_dano |
| 3279 | Cleopatra VII | Aliado | N4 | 14 | elegir_raza_etb |
| 3329 | H.P. Lovecraft | Talismán | N4 | 17 | gana_habilidad |
| 3052 | Nodens | Aliado | N4 | 21 | intercambio_control |
| 3056 | Long John Silver | Aliado | N4 | 21 | cuando_mostrado |
| 3149 | A Través del Espejo | Talismán | N4 | 21 | gana_habilidad |
| 3350 | Mesa del Té | Tótem | N4 | 23 | en_vez_de |
| 3125 | Lord John Roxton | Aliado | N4 | 24 | cambiar_portador |
| 3346 | Capa de Invisibilidad | Talismán | N4 | 24 | gana_habilidad |
| 3356 | Batallón de Ovejas | Aliado | N4 | 24 | no_puede_bloquear |
| 3302 | Directorium Inquisitorum | Oro | N4 | 26 | en_vez_de |
| 3023 | Hook | Aliado | N4 | 27 | cuando_mostrado |
| 3374 | Hattori Hanzo | Aliado | N5 | 28 | dano_al_destierro |
| 3006 | Dhampir | Aliado | N5 | 29 | en_vez_de |
| 3126 | Roderick Usher | Aliado | N5 | 29 | cambiar_portador |
| 3321 | Malevolente | Aliado | N5 | 29 | elegir_raza_etb |

## Tabla completa (384 fichas)

| # | Carta | Tipo | Rep. | N | Score | Claus. | Keywords | Disparadores | Verbos | Especiales |
|---:|---|---|---:|---:|---:|---:|---|---|---|---|
| 3265 | Ventisca | Aliado | 3265 | 1 | 4 | 1 | Furia | mientras | modificar_fuerza |  |
| 3100 | Axel | Aliado | 3100 | 1 | 7 | 3 | Indestructible |  | jugar |  |
| 3199 | Axel | Aliado | 3100 | 1 | 7 | 3 | Indestructible |  | jugar |  |
| 3286 | Planta de la Juventud | Tótem | 3286 | 1 | 7 | 1 |  | vigilia, activada | jugar |  |
| 3384 | Ciempiés SP | Talismán | 3384 | 1 | 7 | 2 | Única |  | anular |  |
| 3062 | Carnacki | Aliado | 3062 | 1 | 9 | 2 |  |  | desterrar |  |
| 3282 | Momificar | Talismán | 3282 | 1 | 9 | 1 |  |  | poner_en_juego |  |
| 3071 | Forma de Niebla | Talismán | 3071 | 1 | 10 | 2 |  |  | destruir, perder_habilidad |  |
| 3176 | Maldición en la Tormenta | Talismán | 3176 | 1 | 10 | 2 |  |  | barajar, jugar, cancelar |  |
| 3260 | Sabuesos de Arawn | Aliado | 3260 | 1 | 10 | 1 |  | activada | buscar, modificar_fuerza |  |
| 3288 | Ama-no-Saka-hoko | Arma | 3288 | 1 | 10 | 2 | Indestructible | fase_final | robar, modificar_fuerza |  |
| 3340 | ¡Aquí Están Todos Locos! | Talismán | 3340 | 1 | 10 | 2 |  |  | convertir, copiar |  |
| 3043 | Watson | Aliado | 3043 | 1 | 11 | 3 | Imbloqueable | activada | control |  |
| 3150 | Invocar Ángeles | Talismán | 3150 | 1 | 11 | 2 |  |  | jugar |  |
| 3249 | Invocar Ángeles | Talismán | 3150 | 1 | 11 | 2 |  |  | jugar |  |
| 3287 | Capilla de los Susurros | Tótem | 3287 | 1 | 11 | 3 | Exhumar |  | modificar_fuerza, control |  |
| 3322 | Invocar Anfibios | Talismán | 3322 | 1 | 11 | 2 |  |  | mostrar, jugar, cancelar |  |
| 3094 | Dulgruss | Aliado | 3094 | 1 | 12 | 2 |  | activada | buscar, control |  |
| 3114 | Espada de San Jerónimo | Arma | 3114 | 1 | 12 | 3 |  | activada | modificar_fuerza |  |
| 3136 | Ismael | Aliado | 3136 | 1 | 12 | 3 | Furia | ataque | modificar_fuerza |  |
| 3139 | Arthur Gordon Pym | Aliado | 3139 | 1 | 12 | 3 |  | bloqueo, comienzo |  |  |
| 3148 | Cae la Casa Usher | Talismán | 3148 | 1 | 12 | 2 | Exhumar |  | robar, barajar |  |
| 3193 | Dulgruss | Aliado | 3094 | 1 | 12 | 2 |  | activada | buscar, control |  |
| 3213 | Espada de San Jerónimo | Arma | 3114 | 1 | 12 | 3 |  | activada | modificar_fuerza |  |
| 3235 | Ismael | Aliado | 3136 | 1 | 12 | 3 | Furia | ataque | modificar_fuerza |  |
| 3238 | Arthur Gordon Pym | Aliado | 3139 | 1 | 12 | 3 |  | bloqueo, comienzo |  |  |
| 3247 | Cae la Casa Usher | Talismán | 3148 | 1 | 12 | 2 | Exhumar |  | robar, barajar |  |
| 3261 | Cerbero | Aliado | 3261 | 1 | 12 | 3 | Furia | activada | buscar |  |
| 3289 | Hacha Solar | Arma | 3289 | 1 | 12 | 2 | Indestructible | vigilia, activada | buscar, modificar_fuerza |  |
| 3306 | Hem Hem Real | Oro | 3306 | 1 | 12 | 2 |  | activada | robar, modificar_fuerza, subir |  |
| 3024 | Allan Quatermain | Aliado | 3024 | 1 | 13 | 3 | Indestructible | activada | destruir, jugar |  |
| 3042 | Dinosaurio Megalosaurus | Aliado | 3042 | 1 | 13 | 2 | Furia | condicional | modificar_fuerza, control |  |
| 3072 | Gatling | Arma | 3072 | 1 | 13 | 3 | Imbloqueable | activada | robar, modificar_fuerza, perder_habilidad |  |
| 3122 | Híbridos | Aliado | 3122 | 1 | 13 | 2 |  | activada, condicional | modificar_fuerza, descartar |  |
| 3133 | Ziroonderel | Aliado | 3133 | 1 | 13 | 2 |  | activada | mostrar, descartar |  |
| 3151 | Los Descarnados | Talismán | 3151 | 1 | 13 | 2 |  | condicional | robar, subir |  |
| 3157 | Ciudad sin Nombre | Tótem | 3157 | 1 | 13 | 2 |  | activada | modificar_fuerza, subir, descartar |  |
| 3221 | Híbridos | Aliado | 3122 | 1 | 13 | 2 |  | activada, condicional | modificar_fuerza, descartar |  |
| 3232 | Ziroonderel | Aliado | 3133 | 1 | 13 | 2 |  | activada | mostrar, descartar |  |
| 3250 | Los Descarnados | Talismán | 3151 | 1 | 13 | 2 |  | condicional | robar, subir |  |
| 3256 | Ciudad sin Nombre | Tótem | 3157 | 1 | 13 | 2 |  | activada | modificar_fuerza, subir, descartar |  |
| 3269 | Dodomeki | Aliado | 3269 | 1 | 13 | 2 |  | activada, condicional | robar |  |
| 3284 | Escorpión de Seth | Talismán | 3284 | 1 | 13 | 3 |  |  | barajar, anular |  |
| 3292 | Hervidero de Sangre | Oro | 3292 | 1 | 13 | 2 | Única |  | poner_en_juego, control, intercambiar |  |
| 3294 | Santa Diestra | Oro | 3294 | 1 | 13 | 1 |  |  | desterrar, jugar, anular |  |
| 3301 | Guitarra Morisca | Oro | 3301 | 1 | 13 | 2 |  |  | desterrar, barajar, destruir |  |
| 3327 | Y Vivieron Felices | Talismán | 3327 | 1 | 13 | 3 |  |  | robar, desterrar, barajar |  |
| 3143 | Abdul Alhazred | Aliado | 3143 | 1 | 14 | 2 | Exhumar, No puede atacar | etb | desterrar, poner_en_juego |  |
| 3144 | Dr. Armitage | Aliado | 3144 | 1 | 14 | 2 |  | vigilia | desterrar, botar, subir |  |
| 3203 | Melmoth el Errabundo | Aliado | 3104 | 1 | 14 | 2 | Imbloqueable | activada | desterrar, modificar_fuerza, conceder_keyword |  |
| 3242 | Abdul Alhazred | Aliado | 3143 | 1 | 14 | 2 | Exhumar, No puede atacar | etb | desterrar, poner_en_juego |  |
| 3278 | Nanna | Aliado | 3278 | 1 | 14 | 2 | Única |  | desterrar, anular |  |
| 3309 | Hidromiel | Oro | 3309 | 1 | 14 | 1 |  | etb | robar, barajar, poner_en_juego |  |
| 3323 | Golpe Fulminante | Talismán | 3323 | 1 | 14 | 3 |  |  | barajar, jugar, mirar |  |
| 3334 | Sabiduría de la Oruga | Talismán | 3334 | 1 | 14 | 3 |  |  | robar, mirar |  |
| 3383 | Dragón Dorado | Talismán | 3383 | 1 | 14 | 4 | Única |  | barajar, anular |  |
| 3017 | Frankenstein o el Nuevo Prometeo | Oro | 3017 | 2 | 15 | 2 |  | activada | barajar, descartar, cancelar |  |
| 3027 | ¡Vive! | Talismán | 3027 | 2 | 15 | 3 |  |  | robar, modificar_fuerza, perder_habilidad, descartar |  |
| 3036 | Frankenstein o el Moderno Prometeo | Oro | 3017 | 2 | 15 | 2 |  | activada | barajar, descartar, cancelar |  |
| 3110 | ¡Elemental! | Talismán | 3110 | 2 | 15 | 3 |  |  | buscar, jugar, descartar |  |
| 3124 | Mycroft Holmes | Aliado | 3124 | 2 | 15 | 2 |  | etb | buscar, poner_en_juego, perder_habilidad, convertir |  |
| 3140 | Abd-El-Kerim | Aliado | 3140 | 2 | 15 | 3 | Furia | etb | poner_en_juego |  |
| 3173 | ¡Vive! | Talismán | 3027 | 2 | 15 | 3 |  |  | robar, modificar_fuerza, perder_habilidad, descartar |  |
| 3209 | ¡Elemental! | Talismán | 3110 | 2 | 15 | 3 |  |  | buscar, jugar, descartar |  |
| 3223 | Mycroft Holmes | Aliado | 3124 | 2 | 15 | 2 |  | etb | buscar, poner_en_juego, perder_habilidad, convertir |  |
| 3239 | Abd-El-Kerim | Aliado | 3140 | 2 | 15 | 3 | Furia | etb | poner_en_juego |  |
| 3243 | Dr. Armitage | Aliado | 3144 | 2 | 15 | 2 | Imbloqueable | vigilia | desterrar, botar, subir |  |
| 3263 | Felipe Augusto | Aliado | 3263 | 2 | 15 | 2 | Furia | etb | poner_en_juego |  |
| 3297 | Carro de Sol | Oro | 3297 | 2 | 15 | 2 | Furia, Indestructible, Imbloqueable | activada, condicional | desterrar, conceder_keyword |  |
| 3380 | Pistola de dos Cañones | Arma | 3380 | 2 | 15 | 4 |  |  | robar, barajar, botar, modificar_fuerza |  |
| 3041 | Mr. Hyde | Aliado | 3041 | 2 | 16 | 2 |  | activada | modificar_fuerza, descartar |  |
| 3070 | Catalepsia | Talismán | 3070 | 2 | 16 | 2 |  |  | robar, buscar, jugar, perder_habilidad, control |  |
| 3076 | En las Montañas de la Locura | Oro | 3037 | 2 | 16 | 2 |  | activada | barajar, mostrar |  |
| 3093 | Lurulu | Aliado | 3093 | 2 | 16 | 3 |  | fase_final | robar, destruir, descartar |  |
| 3096 | Mr. Smee | Aliado | 3096 | 2 | 16 | 3 | Furia | etb, ataque | botar, poner_en_juego, perder_habilidad |  |
| 3104 | Melmoth el Errabundo | Aliado | 3104 | 2 | 16 | 2 | Imbloqueable | activada | desterrar, modificar_fuerza, conceder_keyword, control |  |
| 3108 | Viaje Temporal | Talismán | 3108 | 2 | 16 | 5 | Única |  | jugar |  |
| 3128 | Tormenta Feroz | Aliado | 3128 | 2 | 16 | 3 | Furia | ataque | poner_en_juego, subir |  |
| 3129 | Gente Reptil | Aliado | 3129 | 2 | 16 | 3 | Furia, Exhumar | etb | destruir, poner_en_juego |  |
| 3175 | Espectro del Padre | Talismán | 3175 | 2 | 16 | 2 |  | respuesta | destruir, jugar |  |
| 3177 | Espectros Vindicantes | Talismán | 3177 | 2 | 16 | 3 |  |  | buscar, anular, nombrar, descartar |  |
| 3192 | Lurulu | Aliado | 3093 | 2 | 16 | 3 |  | fase_final | robar, destruir, descartar |  |
| 3195 | Mr. Smee | Aliado | 3096 | 2 | 16 | 3 | Furia | etb, ataque | botar, poner_en_juego, perder_habilidad |  |
| 3207 | Viaje Temporal | Talismán | 3108 | 2 | 16 | 5 | Única |  | jugar |  |
| 3227 | Tormenta Feroz | Aliado | 3128 | 2 | 16 | 3 | Furia | ataque | poner_en_juego, subir |  |
| 3228 | Gente Reptil | Aliado | 3129 | 2 | 16 | 3 | Furia, Exhumar | etb | destruir, poner_en_juego |  |
| 3285 | Batalla de Trafalgar | Talismán | 3285 | 2 | 16 | 2 |  |  | subir, control |  |
| 3299 | Legión de Honor | Oro | 3299 | 2 | 16 | 2 |  | vigilia, activada, condicional | modificar_fuerza, control |  |
| 3307 | Abu Simbel | Oro | 3307 | 2 | 16 | 3 |  | etb | modificar_fuerza, poner_en_juego, perder_habilidad, control |  |
| 3381 | Abu Simbel | Oro | 3307 | 2 | 16 | 3 |  | etb | modificar_fuerza, poner_en_juego, perder_habilidad, control |  |
| 3029 | Nautilus | Talismán | 3029 | 2 | 17 | 3 | Exhumar |  | barajar, perder_habilidad, control |  |
| 3040 | Devil Owl | Aliado | 3040 | 2 | 17 | 1 |  | condicional | desterrar, poner_en_juego |  |
| 3050 | Mana-Yood-Sushai | Aliado | 3050 | 2 | 17 | 3 | Indestructible | activada | buscar, control |  |
| 3053 | Humpty Dumpty | Aliado | 3053 | 2 | 17 | 3 | Indestructible |  | modificar_fuerza, poner_en_juego, perder_habilidad, anular |  |
| 3075 | Antártica | Tótem | 3075 | 2 | 17 | 2 |  | activada, condicional | robar, modificar_fuerza, jugar, perder_habilidad, generar_oro |  |
| 3087 | Serpiente Verde | Aliado | 3087 | 2 | 17 | 2 |  | condicional | barajar, jugar, generar_oro, control |  |
| 3101 | Profesor Challenger | Aliado | 3101 | 2 | 17 | 4 | No puede atacar | activada, condicional | robar, generar_oro |  |
| 3111 | Danza del Cuchillo | Talismán | 3111 | 2 | 17 | 2 |  |  | robar, buscar, destruir |  |
| 3146 | Mi-Go | Aliado | 3146 | 2 | 17 | 3 | Exhumar | vigilia, activada, condicional | desterrar |  |
| 3153 | Guía del Guardián | Arma | 3153 | 2 | 17 | 2 |  | etb | robar, modificar_fuerza, poner_en_juego, subir |  |
| 3186 | Serpiente Verde | Aliado | 3087 | 2 | 17 | 2 |  | condicional | barajar, jugar, generar_oro, control |  |
| 3200 | Profesor Challenger | Aliado | 3101 | 2 | 17 | 4 | No puede atacar | activada, condicional | robar, generar_oro |  |
| 3210 | Danza del Cuchillo | Talismán | 3111 | 2 | 17 | 2 |  |  | robar, buscar, destruir |  |
| 3245 | Mi-Go | Aliado | 3146 | 2 | 17 | 3 | Exhumar | vigilia, activada, condicional | desterrar |  |
| 3252 | Guía del Guardián | Arma | 3153 | 2 | 17 | 2 |  | etb | robar, modificar_fuerza, poner_en_juego, subir |  |
| 3296 | Salmón del Saber | Oro | 3296 | 2 | 17 | 4 | Oro Inicial | comienzo, condicional | robar |  |
| 3373 | Haquika Tasherit | Aliado | 3373 | 2 | 17 | 3 | Imbloqueable | etb | mostrar, poner_en_juego |  |
| 3037 | En las Montañas de la Locura | Oro | 3037 | 2 | 18 | 2 |  | activada | barajar, mostrar, control |  |
| 3054 | Cheshire | Aliado | 3054 | 2 | 18 | 2 |  | etb | barajar, jugar, poner_en_juego |  |
| 3060 | Hombre Invisible | Aliado | 3060 | 2 | 18 | 3 | Imbloqueable | ataque, activada | botar, modificar_fuerza |  |
| 3065 | Jack | Aliado | 3065 | 2 | 18 | 2 |  | etb, condicional | desterrar, modificar_fuerza, poner_en_juego, perder_habilidad, convertir |  |
| 3080 | La Isla del Tesoro | Oro | 3080 | 2 | 18 | 2 |  | condicional | desterrar, jugar, perder_habilidad |  |
| 3083 | Gabriel-Ernest | Aliado | 3083 | 2 | 18 | 2 |  | activada, condicional | buscar, descartar |  |
| 3112 | Ataque Feérico | Talismán | 3112 | 2 | 18 | 3 |  |  | barajar, mostrar, nombrar |  |
| 3120 | La Isla del Tesoro | Oro | 3080 | 2 | 18 | 2 |  | condicional | desterrar, jugar, perder_habilidad |  |
| 3156 | Gran Maelström | Tótem | 3156 | 2 | 18 | 2 |  | fase_final, condicional | perder_habilidad, control |  |
| 3160 | El Último Hombre | Oro | 3160 | 2 | 18 | 3 |  | activada | mostrar, modificar_fuerza |  |
| 3182 | Gabriel-Ernest | Aliado | 3083 | 2 | 18 | 2 |  | activada, condicional | buscar, descartar |  |
| 3211 | Ataque Feérico | Talismán | 3112 | 2 | 18 | 3 |  |  | barajar, mostrar, nombrar |  |
| 3219 | La Isla del Tesoro | Oro | 3080 | 2 | 18 | 2 |  | condicional | desterrar, jugar, perder_habilidad |  |
| 3255 | Gran Maelström | Tótem | 3156 | 2 | 18 | 2 |  | fase_final, condicional | perder_habilidad, control |  |
| 3259 | El Último Hombre | Oro | 3160 | 2 | 18 | 3 |  | activada | mostrar, modificar_fuerza |  |
| 3348 | Atenea en Wonderland | Aliado | 3348 | 2 | 18 | 3 | Indestructible | activada | desterrar, mostrar |  |
| 3357 | León Indiferente | Talismán | 3357 | 2 | 18 | 3 |  | condicional | robar, perder_habilidad, convertir, control |  |
| 3385 | Red de Plata | Talismán | 3385 | 2 | 18 | 4 |  | condicional | anular, cancelar |  |
| 3007 | Alicia | Aliado | 3007 | 3 | 19 | 3 |  | activada | robar, modificar_fuerza, poner_en_juego |  |
| 3045 | Otto Lidenbrock | Aliado | 3045 | 3 | 19 | 3 |  | activada | mostrar, perder_habilidad, convertir |  |
| 3047 | Noth-Yidik | Aliado | 3047 | 3 | 19 | 4 | Furia, Imbloqueable | etb, fase_final | robar, modificar_fuerza, poner_en_juego |  |
| 3127 | Come Tiempo | Aliado | 3127 | 3 | 19 | 4 | Furia, Imbloqueable |  | robar |  |
| 3131 | Nyctelios | Aliado | 3131 | 3 | 19 | 3 | Indestructible | etb | buscar, modificar_fuerza, poner_en_juego |  |
| 3132 | Ángel Eistibus | Aliado | 3132 | 3 | 19 | 2 |  | activada | barajar, botar |  |
| 3135 | Oruga Feérica | Aliado | 3135 | 3 | 19 | 2 | Indestructible | activada | robar, desterrar, botar |  |
| 3141 | Randolph Carter | Aliado | 3141 | 3 | 19 | 4 | Furia | etb | jugar, poner_en_juego, anular |  |
| 3147 | El Horla | Aliado | 3147 | 3 | 19 | 3 |  | etb, activada | buscar, jugar, poner_en_juego |  |
| 3167 | Alicia | Aliado | 3007 | 3 | 19 | 3 |  | activada | robar, modificar_fuerza, poner_en_juego |  |
| 3226 | Come Tiempo | Aliado | 3127 | 3 | 19 | 4 | Furia, Imbloqueable |  | robar |  |
| 3230 | Nyctelios | Aliado | 3131 | 3 | 19 | 3 | Indestructible | etb | buscar, modificar_fuerza, poner_en_juego |  |
| 3231 | Angel Eístibus | Aliado | 3132 | 3 | 19 | 2 |  | activada | barajar, botar |  |
| 3234 | Oruga Feérica | Aliado | 3135 | 3 | 19 | 2 | Indestructible | activada | robar, desterrar, botar |  |
| 3240 | Randolph Carter | Aliado | 3141 | 3 | 19 | 4 | Furia | etb | jugar, poner_en_juego, anular |  |
| 3246 | El Horla | Aliado | 3147 | 3 | 19 | 3 |  | etb, activada | buscar, jugar, poner_en_juego |  |
| 3264 | Cristalino Amarillo | Aliado | 3264 | 3 | 19 | 1 |  | vigilia, activada, condicional | robar, barajar, control |  |
| 3270 | Vlad Tepes | Aliado | 3270 | 3 | 19 | 4 | Indestructible |  | barajar, poner_en_juego, mirar |  |
| 3271 | Ilunga Mbili | Aliado | 3271 | 3 | 19 | 2 | Indestructible | etb | barajar, botar, mostrar, poner_en_juego |  |
| 3291 | Camino del Inca | Oro | 3291 | 3 | 19 | 2 |  | mientras | jugar, control, copiar |  |
| 3303 | Grimorio | Oro | 3303 | 3 | 19 | 2 |  |  | buscar, barajar, copiar |  |
| 3308 | Onsen | Oro | 3308 | 3 | 19 | 2 |  | etb | buscar, desterrar, barajar, poner_en_juego |  |
| 3333 | Alicia en Wonderland | Aliado | 3333 | 3 | 19 | 2 |  | etb, mientras | mostrar, poner_en_juego, nombrar |  |
| 3349 | Nefertiti de Corazones | Aliado | 3349 | 3 | 19 | 3 | Imbloqueable | activada | desterrar, barajar, destruir |  |
| 3353 | Aventuras de Sancho | Talismán | 3353 | 3 | 19 | 3 |  |  | barajar, poner_en_juego, perder_habilidad |  |
| 3364 | Dorotea | Aliado | 3364 | 3 | 19 | 2 |  |  | robar, desterrar, barajar, subir |  |
| 3030 | Poción del Mal | Talismán | 3030 | 3 | 20 | 4 |  | comienzo, cada_vez | robar, barajar |  |
| 3038 | Viaje al Centro de la Tierra | Oro | 3038 | 3 | 20 | 2 |  | activada | robar, desterrar, jugar, anular |  |
| 3057 | Sandokán | Aliado | 3057 | 3 | 20 | 3 | Furia | ataque, activada | botar, mostrar, perder_habilidad |  |
| 3077 | Un Viaje al Centro de la Tierra | Oro | 3038 | 3 | 20 | 2 |  | activada | robar, desterrar, jugar, anular |  |
| 3086 | John Trelawney | Aliado | 3086 | 3 | 20 | 2 |  | condicional | anular, control |  |
| 3095 | Conejo Puntual | Aliado | 3095 | 3 | 20 | 3 |  | etb, comienzo | buscar, poner_en_juego, descartar |  |
| 3109 | Semilla de Destrucción | Talismán | 3109 | 3 | 20 | 3 |  | resolucion | mostrar |  |
| 3130 | Kib | Aliado | 3130 | 3 | 20 | 2 |  | etb | robar, botar, poner_en_juego |  |
| 3155 | Esfinge Antártica | Tótem | 3155 | 3 | 20 | 2 |  | etb, activada | barajar, poner_en_juego, perder_habilidad, convertir |  |
| 3174 | Poción del Mal | Talismán | 3030 | 3 | 20 | 4 |  | comienzo, cada_vez | robar, barajar |  |
| 3185 | John Trelawney | Aliado | 3086 | 3 | 20 | 2 |  | condicional | anular, control |  |
| 3194 | Conejo Puntual | Aliado | 3095 | 3 | 20 | 3 |  | etb, comienzo | buscar, poner_en_juego, descartar |  |
| 3208 | Semilla de Destrucción | Talismán | 3109 | 3 | 20 | 3 |  | resolucion | mostrar |  |
| 3229 | Kib | Aliado | 3130 | 3 | 20 | 2 |  | etb | robar, botar, poner_en_juego |  |
| 3254 | Esfinge Antártica | Tótem | 3155 | 3 | 20 | 2 |  | etb, activada | barajar, poner_en_juego, perder_habilidad, convertir |  |
| 3276 | Lamia | Aliado | 3276 | 3 | 20 | 2 |  | vigilia, activada, condicional | robar, botar, control |  |
| 3281 | De Rodillas | Talismán | 3281 | 3 | 20 | 3 | Única |  | perder_habilidad, anular |  |
| 3298 | Yelmo Jepresh | Oro | 3298 | 3 | 20 | 3 |  | activada | robar, barajar, mostrar, descartar |  |
| 3318 | Envidia Mortal | Talismán | 3318 | 3 | 20 | 3 |  |  | robar, buscar, mostrar |  |
| 3331 | R. L. Stevenson | Talismán | 3331 | 3 | 20 | 4 |  | comienzo | mostrar, perder_habilidad, convertir |  |
| 3345 | Huevos de Oro | Oro | 3345 | 3 | 20 | 3 | Oro Inicial | activada, condicional | perder_habilidad, convertir, control |  |
| 3361 | Biblioteca de Caballería | Oro | 3361 | 3 | 20 | 2 | Oro Inicial | fase_final, condicional | robar, perder_habilidad, anular, control |  |
| 3371 | Jaculus | Aliado | 3371 | 3 | 20 | 2 |  | etb | buscar, destruir, poner_en_juego, anular |  |
| 3033 | Londres | Tótem | 3033 | 3 | 21 | 3 | Indestructible | etb, activada | buscar, modificar_fuerza, poner_en_juego |  |
| 3034 | Nunca Jamás | Tótem | 3034 | 3 | 21 | 4 | Exhumar | activada | modificar_fuerza, control |  |
| 3085 | Prendick | Aliado | 3085 | 3 | 21 | 2 |  | etb, activada, condicional | mostrar, modificar_fuerza, poner_en_juego, control |  |
| 3117 | Casa de Opio | Tótem | 3117 | 3 | 21 | 3 |  | comienzo, activada | jugar, anular, generar_oro |  |
| 3121 | Dinosaurio Stegosaurus | Aliado | 3121 | 3 | 21 | 3 | Furia | condicional | descartar, control |  |
| 3123 | Gnoll | Aliado | 3123 | 3 | 21 | 3 | Exhumar | activada, condicional | buscar, modificar_fuerza, descartar |  |
| 3158 | El Mundo Perdido | Oro | 3158 | 3 | 21 | 2 |  | activada | mostrar, poner_en_juego, perder_habilidad, nombrar |  |
| 3184 | Prendick | Aliado | 3085 | 3 | 21 | 2 |  | etb, activada, condicional | mostrar, modificar_fuerza, poner_en_juego, control |  |
| 3205 | Primer Shoggoth | Aliado | 3106 | 3 | 21 | 3 | Exhumar | activada | desterrar, barajar, destruir |  |
| 3216 | Casa de Opio | Tótem | 3117 | 3 | 21 | 3 |  | comienzo, activada | jugar, anular, generar_oro |  |
| 3220 | Dinosaurio Stegosaurus | Aliado | 3121 | 3 | 21 | 3 | Furia | condicional | descartar, control |  |
| 3222 | Gnoll | Aliado | 3123 | 3 | 21 | 3 | Exhumar | activada, condicional | buscar, modificar_fuerza, descartar |  |
| 3257 | El Mundo Perdido | Oro | 3158 | 3 | 21 | 2 |  | activada | mostrar, poner_en_juego, perder_habilidad, nombrar |  |
| 3268 | Abramelin | Aliado | 3268 | 3 | 21 | 4 | Indestructible, Única | activada | anular, descartar |  |
| 3272 | Odiseo | Aliado | 3272 | 3 | 21 | 3 |  | etb, comienzo | barajar, mostrar, modificar_fuerza, poner_en_juego |  |
| 3275 | Mama Uqllu | Aliado | 3275 | 3 | 21 | 4 | Imbloqueable | etb, condicional | desterrar, barajar, poner_en_juego |  |
| 3280 | Ritual de Sombras | Talismán | 3280 | 3 | 21 | 2 |  | comienzo, condicional | robar, barajar |  |
| 3319 | Manzana Envenenada | Talismán | 3319 | 3 | 21 | 3 |  | condicional | desterrar, perder_habilidad, anular |  |
| 3320 | Espejo Mágico | Oro | 3320 | 3 | 21 | 2 |  | etb, activada | robar, buscar, poner_en_juego |  |
| 3330 | E.A. Poe | Talismán | 3330 | 3 | 21 | 3 |  |  | robar, desterrar |  |
| 3347 | Flechero | Talismán | 3347 | 3 | 21 | 4 |  |  | mostrar, nombrar, generar_oro |  |
| 3355 | Dolor de Rocinante | Talismán | 3355 | 3 | 21 | 2 |  | comienzo | robar, perder_habilidad, convertir, control |  |
| 3376 | Bestia de Gevaudan | Aliado | 3376 | 3 | 21 | 3 |  | vigilia, activada | modificar_fuerza, destruir, jugar, descartar |  |
| 3382 | Sheut | Talismán | 3382 | 3 | 21 | 3 |  | condicional | anular, control, cancelar |  |
| 3012 | Estaca | Arma | 3012 | 3 | 22 | 3 | Furia | activada | robar, barajar, modificar_fuerza, prevenir |  |
| 3013 | Transilvania | Tótem | 3013 | 3 | 22 | 4 | Exhumar | fase_final | robar, perder_habilidad, convertir |  |
| 3018 | Moby Dick | Aliado | 3018 | 3 | 22 | 4 | Furia | ataque, vigilia, activada | modificar_fuerza, destruir, descartar |  |
| 3025 | Van Helsing | Aliado | 3025 | 3 | 22 | 3 |  | activada | desterrar, jugar, generar_oro, prevenir |  |
| 3031 | Garfio Pirata | Arma | 3031 | 3 | 22 | 3 | Furia | etb, condicional | robar, modificar_fuerza, poner_en_juego, generar_oro |  |
| 3051 | Muerte Roja | Aliado | 3051 | 3 | 22 | 3 | Indestructible | activada, condicional | robar, barajar, botar |  |
| 3073 | Espada de Akmallah | Arma | 3073 | 3 | 22 | 4 | Exhumar | fase_final | barajar, modificar_fuerza |  |
| 3074 | París | Tótem | 3074 | 3 | 22 | 3 |  | vigilia, comienzo, activada | buscar, jugar, perder_habilidad | vigilia_oponente |
| 3081 | Pulpo Colosal | Aliado | 3081 | 3 | 22 | 2 | Furia, Exhumar | activada, condicional |  |  |
| 3089 | Bokrug | Aliado | 3089 | 3 | 22 | 3 | Furia, Exhumar | activada | desterrar, conceder_keyword | dano_al_destierro |
| 3097 | Corsario Negro | Aliado | 3097 | 3 | 22 | 2 |  | etb, vigilia | botar, mostrar, poner_en_juego, control |  |
| 3115 | Pegana | Tótem | 3115 | 3 | 22 | 3 |  | comienzo | desterrar, jugar, anular, nombrar |  |
| 3172 | Estaca | Arma | 3012 | 3 | 22 | 3 | Furia | activada | robar, barajar, modificar_fuerza, prevenir |  |
| 3180 | Pulpo Colosal | Aliado | 3081 | 3 | 22 | 2 | Furia, Exhumar | activada, condicional |  |  |
| 3188 | Bokrug | Aliado | 3089 | 3 | 22 | 3 | Furia, Exhumar | activada | desterrar, conceder_keyword | dano_al_destierro |
| 3196 | Corsario Negro | Aliado | 3097 | 3 | 22 | 2 |  | etb, vigilia | botar, mostrar, poner_en_juego, control |  |
| 3214 | Pegana | Tótem | 3115 | 3 | 22 | 3 |  | comienzo | desterrar, jugar, anular, nombrar |  |
| 3274 | Dís Pater | Aliado | 3274 | 3 | 22 | 2 |  | salida, vigilia, activada, condicional | desterrar, barajar, destruir |  |
| 3277 | Orcus | Aliado | 3277 | 3 | 22 | 4 | Exhumar, Única | etb, vigilia, activada | buscar, poner_en_juego |  |
| 3305 | Udjat | Oro | 3305 | 3 | 22 | 2 |  | fase_final, activada | robar, desterrar, barajar, modificar_fuerza |  |
| 3311 | Caperucita Roja | Aliado | 3311 | 3 | 22 | 2 |  | etb, activada | buscar, desterrar, barajar, poner_en_juego |  |
| 3312 | Lobo Malvado | Aliado | 3312 | 3 | 22 | 3 | Furia | etb, activada | robar, poner_en_juego, descartar |  |
| 3316 | Blanca Nieves | Aliado | 3316 | 3 | 22 | 3 | Indestructible | etb, activada | barajar, jugar, poner_en_juego |  |
| 3317 | Reina Bruja | Aliado | 3317 | 3 | 22 | 3 | Exhumar | etb | robar, destruir, poner_en_juego, prevenir |  |
| 3336 | Jabberwocky Desatado | Aliado | 3336 | 3 | 22 | 3 | Exhumar | activada | robar, buscar, desterrar, jugar, descartar |  |
| 3343 | Puertas Grandes y Pequeñas | Talismán | 3343 | 3 | 22 | 3 |  | respuesta | botar |  |
| 3379 | Don de Amma | Oro | 3379 | 3 | 22 | 3 |  | activada | buscar, desterrar, poner_en_juego |  |
| 3098 | Capitán Flint | Aliado | 3098 | 4 | 11 | 2 |  |  | desterrar, modificar_fuerza | cuando_mostrado |
| 3197 | Capitán Flint | Aliado | 3098 | 4 | 11 | 2 |  |  | desterrar, modificar_fuerza | cuando_mostrado |
| 3099 | Jonathan Harker | Aliado | 3099 | 4 | 13 | 3 | Furia |  |  | debe_atacar_solo |
| 3198 | Jonathan Harker | Aliado | 3099 | 4 | 13 | 3 | Furia |  |  | debe_atacar_solo |
| 3058 | Quasimodo | Aliado | 3058 | 4 | 14 | 3 | Furia |  | jugar, poner_en_juego | solo_ataca_turno_entra, doble_dano |
| 3279 | Cleopatra VII | Aliado | 3279 | 4 | 14 | 3 | Indestructible |  | poner_en_juego | elegir_raza_etb |
| 3329 | H.P. Lovecraft | Talismán | 3329 | 4 | 17 | 2 |  | activada, mientras | desterrar | gana_habilidad |
| 3052 | Nodens | Aliado | 3052 | 4 | 21 | 2 |  | etb, activada | buscar, poner_en_juego, intercambiar | intercambio_control |
| 3056 | Long John Silver | Aliado | 3056 | 4 | 21 | 3 |  | activada | botar, mostrar | cuando_mostrado |
| 3149 | A Través del Espejo | Talismán | 3149 | 4 | 21 | 3 | Furia, Exhumar, Imbloqueable | mientras, condicional | conceder_keyword, control | gana_habilidad |
| 3248 | A Través del Espejo | Talismán | 3149 | 4 | 21 | 3 | Furia, Exhumar, Imbloqueable | mientras, condicional | conceder_keyword, control | gana_habilidad |
| 3044 | Nemo | Aliado | 3044 | 4 | 23 | 2 |  | etb, activada | buscar, mostrar, poner_en_juego, perder_habilidad |  |
| 3046 | Gusano Blanco | Aliado | 3046 | 4 | 23 | 3 | Exhumar | activada | botar, poner_en_juego |  |
| 3055 | Ahab | Aliado | 3055 | 4 | 23 | 3 | Furia | etb, activada, condicional | buscar, poner_en_juego |  |
| 3090 | Skarl | Aliado | 3090 | 4 | 23 | 3 | Indestructible | etb, condicional | buscar, poner_en_juego, control |  |
| 3102 | Mina Harker | Aliado | 3102 | 4 | 23 | 2 |  | activada | barajar, subir |  |
| 3106 | Primer Shoggoth | Aliado | 3106 | 4 | 23 | 3 | Exhumar | activada | desterrar, barajar, destruir, control |  |
| 3116 | Leng | Tótem | 3116 | 4 | 23 | 3 |  | etb, comienzo | jugar, poner_en_juego, anular |  |
| 3118 | El Cuervo y Otros Poemas | Oro | 3118 | 4 | 23 | 2 |  | etb, activada | desterrar, mostrar, destruir, poner_en_juego |  |
| 3152 | Jauría | Talismán | 3152 | 4 | 23 | 3 |  | condicional | buscar, barajar, destruir |  |
| 3159 | La Isla del Doctor Moreau | Oro | 3159 | 4 | 23 | 2 |  | etb, activada | robar, barajar, jugar, poner_en_juego, generar_oro |  |
| 3178 | Ballesta Abismal | Arma | 3178 | 4 | 23 | 4 | Exhumar | condicional | buscar, desterrar, modificar_fuerza, control |  |
| 3189 | Skarl | Aliado | 3090 | 4 | 23 | 3 | Indestructible | etb, condicional | buscar, poner_en_juego, control |  |
| 3201 | Mina Harker | Aliado | 3102 | 4 | 23 | 2 |  | activada | barajar, subir |  |
| 3215 | Leng | Tótem | 3116 | 4 | 23 | 3 |  | etb, comienzo | jugar, poner_en_juego, anular |  |
| 3217 | El Cuervo y Otros Poemas | Oro | 3118 | 4 | 23 | 2 |  | etb, activada | desterrar, mostrar, destruir, poner_en_juego |  |
| 3251 | Jauría | Talismán | 3152 | 4 | 23 | 3 |  | condicional | buscar, barajar, destruir |  |
| 3258 | La Isla del Doctor Moreau | Oro | 3159 | 4 | 23 | 2 |  | etb, activada | robar, barajar, jugar, poner_en_juego, generar_oro |  |
| 3266 | Veela | Aliado | 3266 | 4 | 23 | 2 |  | etb, activada, condicional | mostrar, poner_en_juego |  |
| 3283 | Desafío del Ingenio | Talismán | 3283 | 4 | 23 | 2 |  |  | robar, buscar, desterrar, barajar |  |
| 3295 | Tetramorfo | Oro | 3295 | 4 | 23 | 2 |  | etb, activada | robar, desterrar, poner_en_juego, copiar |  |
| 3339 | Comité de Animales | Talismán | 3339 | 4 | 23 | 2 | Furia |  | anular, convertir, prevenir |  |
| 3344 | Zapatillas Rojas | Oro | 3344 | 4 | 23 | 3 |  | etb, condicional | robar, poner_en_juego, nombrar |  |
| 3350 | Mesa del Té | Tótem | 3350 | 4 | 23 | 3 | Exhumar | activada | robar, modificar_fuerza, control | en_vez_de |
| 3352 | Honor del Quijote | Talismán | 3352 | 4 | 23 | 3 |  | condicional | buscar, barajar, jugar |  |
| 3372 | Gersemi | Aliado | 3372 | 4 | 23 | 3 | Indestructible | etb | robar, desterrar, barajar, poner_en_juego, anular |  |
| 3378 | Animita | Oro | 3378 | 4 | 23 | 2 | Exhumar | etb, vigilia, activada | robar, botar, poner_en_juego |  |
| 3016 | Alicia en el País de las Maravillas | Oro | 3016 | 4 | 24 | 2 |  | vigilia, activada, condicional | robar, barajar, jugar, control |  |
| 3019 | Lupin | Aliado | 3019 | 4 | 24 | 2 |  | etb, condicional | jugar, poner_en_juego, perder_habilidad, convertir, control |  |
| 3028 | Cuervo Nocturno | Talismán | 3028 | 4 | 24 | 4 | Exhumar | condicional | robar, anular |  |
| 3035 | Alicia en el País de las Maravillas | Oro | 3016 | 4 | 24 | 2 |  | vigilia, activada, condicional | robar, barajar, jugar, control |  |
| 3068 | Lucha de Saurios | Talismán | 3068 | 4 | 24 | 4 | Exhumar |  | buscar, barajar, botar, nombrar |  |
| 3088 | Duque Glauru | Aliado | 3088 | 4 | 24 | 4 | Furia, Imbloqueable | activada | buscar, mostrar |  |
| 3091 | Gobogeg | Aliado | 3091 | 4 | 24 | 2 |  | etb, activada | buscar, poner_en_juego, anular |  |
| 3103 | Lobon | Aliado | 3103 | 4 | 24 | 3 | Imbloqueable | etb, vigilia, activada | mostrar, destruir, poner_en_juego |  |
| 3107 | Lenore | Aliado | 3107 | 4 | 24 | 3 | Exhumar | etb | desterrar, barajar, poner_en_juego |  |
| 3125 | Lord John Roxton | Aliado | 3125 | 4 | 24 | 2 |  | activada, condicional | robar, destruir, subir, control | cambiar_portador |
| 3138 | Jane Eyre | Aliado | 3138 | 4 | 24 | 3 | Furia | activada | modificar_fuerza, destruir, prevenir |  |
| 3187 | Duque Glauru | Aliado | 3088 | 4 | 24 | 4 | Furia, Imbloqueable | activada | buscar, mostrar |  |
| 3190 | Gobogeg | Aliado | 3091 | 4 | 24 | 2 |  | etb, activada | buscar, poner_en_juego, anular |  |
| 3202 | Lobon | Aliado | 3103 | 4 | 24 | 3 | Imbloqueable | etb, vigilia, activada | mostrar, destruir, poner_en_juego |  |
| 3206 | Lenore | Aliado | 3107 | 4 | 24 | 3 | Exhumar | etb | desterrar, barajar, poner_en_juego |  |
| 3224 | Lord John Roxton | Aliado | 3125 | 4 | 24 | 2 |  | activada, condicional | robar, destruir, subir, control | cambiar_portador |
| 3237 | Jane Eyre | Aliado | 3138 | 4 | 24 | 3 | Furia | activada | modificar_fuerza, destruir, prevenir |  |
| 3332 | Conan Doyle | Talismán | 3332 | 4 | 24 | 4 |  | fase_final, condicional | anular |  |
| 3341 | Jurado Descontento | Talismán | 3341 | 4 | 24 | 3 |  |  | barajar, anular, control |  |
| 3342 | Trampa Dulce | Arma | 3342 | 4 | 24 | 3 | Indestructible | activada | modificar_fuerza, anular |  |
| 3346 | Capa de Invisibilidad | Talismán | 3346 | 4 | 24 | 4 | Indesterrable | comienzo, mientras | robar, barajar, generar_oro | gana_habilidad |
| 3354 | Amor de Dulcinea | Talismán | 3354 | 4 | 24 | 3 |  | condicional | robar, desterrar, barajar, anular, prevenir |  |
| 3356 | Batallón de Ovejas | Aliado | 3356 | 4 | 24 | 5 | Furia, Indestructible | fase_final, activada, condicional | desterrar | no_puede_bloquear |
| 3367 | Visión Heroica | Talismán | 3367 | 4 | 24 | 3 | Única |  | robar, barajar, anular, subir |  |
| 3369 | Necronomicon | Oro | 3369 | 4 | 24 | 2 | Indesterrable | activada | robar, conceder_keyword, jugar, poner_en_juego |  |
| 3370 | Trofeo de Cazador | Oro | 3370 | 4 | 24 | 2 |  | etb | buscar, mostrar, jugar, poner_en_juego, perder_habilidad, convertir |  |
| 3377 | General Washington | Aliado | 3377 | 4 | 24 | 3 | Indestructible | vigilia, activada | barajar, jugar, anular |  |
| 3008 | Dr. Frankenstein | Aliado | 3008 | 4 | 25 | 4 | Imbloqueable | activada, condicional | robar, desterrar, barajar |  |
| 3010 | Reflejo Maldito | Talismán | 3010 | 4 | 25 | 4 |  |  | robar, desterrar, barajar, botar, anular |  |
| 3066 | Novias de Drácula | Aliado | 3066 | 4 | 25 | 3 | Exhumar | bloqueo, activada, condicional | robar, desterrar, modificar_fuerza, destruir, perder_habilidad |  |
| 3069 | Viaje en Globo | Talismán | 3069 | 4 | 25 | 3 |  | fase_final, cada_vez | robar, barajar, descartar, prevenir |  |
| 3134 | Tweedledum y Tweedledee | Aliado | 3134 | 4 | 25 | 2 |  | etb | buscar, modificar_fuerza, poner_en_juego, control |  |
| 3137 | Vathek | Aliado | 3137 | 4 | 25 | 2 |  | etb | robar, barajar, mostrar, poner_en_juego |  |
| 3168 | Dr. Frankenstein | Aliado | 3008 | 4 | 25 | 4 | Imbloqueable | activada, condicional | robar, desterrar, barajar |  |
| 3170 | Reflejo Maldito | Talismán | 3010 | 4 | 25 | 4 |  |  | robar, desterrar, barajar, botar, anular |  |
| 3179 | Bastón de la Noche | Arma | 3179 | 4 | 25 | 4 | Exhumar | condicional | robar, modificar_fuerza, poner_en_juego, control |  |
| 3233 | Tweedledum y Tweedledee | Aliado | 3134 | 4 | 25 | 2 |  | etb | buscar, modificar_fuerza, poner_en_juego, control |  |
| 3236 | Vathek | Aliado | 3137 | 4 | 25 | 2 |  | etb | robar, barajar, mostrar, poner_en_juego |  |
| 3293 | Compendium Maleficarum | Oro | 3293 | 4 | 25 | 3 |  | comienzo, condicional | desterrar, jugar, poner_en_juego, nombrar |  |
| 3338 | Desafío de Humpty Dumpty | Talismán | 3338 | 4 | 25 | 3 |  |  | convertir, mirar, generar_oro, copiar |  |
| 3359 | Yelmo de Mambrino | Arma | 3359 | 4 | 25 | 2 | Indesterrable | etb, activada | robar, modificar_fuerza, poner_en_juego, perder_habilidad, convertir |  |
| 3026 | Conde Drácula | Aliado | 3026 | 4 | 26 | 3 |  | etb | barajar, poner_en_juego, anular, mirar |  |
| 3032 | Arpón Ballenero | Arma | 3032 | 4 | 26 | 3 | Indestructible | etb, fase_final, condicional | buscar, barajar, modificar_fuerza, poner_en_juego |  |
| 3048 | Septimus | Aliado | 3048 | 4 | 26 | 3 |  | vigilia, activada | destruir, jugar, perder_habilidad, control |  |
| 3061 | Dr. Moreau | Aliado | 3061 | 4 | 26 | 2 |  | etb | desterrar, barajar, poner_en_juego, mirar, descartar |  |
| 3067 | Hundir Barcos | Talismán | 3067 | 4 | 26 | 3 |  | condicional | robar, barajar, perder_habilidad, anular, convertir, descartar |  |
| 3079 | Veinte Mil Leguas de Viaje Submarino | Oro | 3079 | 4 | 26 | 3 |  | etb, comienzo | barajar, mostrar, poner_en_juego, subir, descartar |  |
| 3082 | Dinosaurio Allosaurus | Aliado | 3082 | 4 | 26 | 3 | Furia | condicional | buscar, desterrar, descartar, control |  |
| 3092 | Ithaqua | Aliado | 3092 | 4 | 26 | 3 |  | etb, vigilia, activada, condicional | barajar, jugar, poner_en_juego, generar_oro, control |  |
| 3113 | Lanza Sacra | Arma | 3113 | 4 | 26 | 3 | Furia | etb | robar, desterrar, barajar, modificar_fuerza, jugar, poner_en_juego |  |
| 3119 | Veinte Mil Leguas de Viaje Submarino | Oro | 3079 | 4 | 26 | 3 |  | etb, comienzo | barajar, mostrar, poner_en_juego, subir, descartar |  |
| 3181 | Dinosaurio Allosaurus | Aliado | 3082 | 4 | 26 | 3 | Furia | condicional | buscar, desterrar, descartar, control |  |
| 3191 | Ithaqua | Aliado | 3092 | 4 | 26 | 3 |  | etb, vigilia, activada, condicional | barajar, jugar, poner_en_juego, generar_oro, control |  |
| 3212 | Lanza Sacra | Arma | 3113 | 4 | 26 | 3 | Furia | etb | robar, desterrar, barajar, modificar_fuerza, jugar, poner_en_juego |  |
| 3218 | Veinte Mil Leguas de Viaje Submarino | Oro | 3079 | 4 | 26 | 3 |  | etb, comienzo | barajar, mostrar, poner_en_juego, subir, descartar |  |
| 3290 | Huitzilín | Oro | 3290 | 4 | 26 | 3 |  | condicional | barajar, control, cancelar, copiar |  |
| 3302 | Directorium Inquisitorum | Oro | 3302 | 4 | 26 | 3 |  | etb, condicional | robar, buscar, poner_en_juego | en_vez_de |
| 3313 | Cruzar el Bosque | Talismán | 3313 | 4 | 26 | 4 |  |  | robar, desterrar, destruir, jugar, subir |  |
| 3314 | Descubrir Disfraz | Talismán | 3314 | 4 | 26 | 3 |  |  | robar, buscar, anular, copiar |  |
| 3325 | El Cazador | Aliado | 3325 | 4 | 26 | 3 | Indestructible | etb, condicional | conceder_keyword, poner_en_juego, perder_habilidad |  |
| 3362 | Sancho Panza | Aliado | 3362 | 4 | 26 | 4 | Furia | etb | robar, jugar, poner_en_juego, control |  |
| 3011 | Perder la Razón | Talismán | 3011 | 4 | 27 | 4 | Exhumar | condicional | mostrar, jugar, anular, generar_oro |  |
| 3021 | Shub-Niggurath | Aliado | 3021 | 4 | 27 | 2 |  | vigilia, activada | robar, barajar, botar, jugar, generar_oro |  |
| 3023 | Hook | Aliado | 3023 | 4 | 27 | 3 |  | activada | desterrar, jugar, anular, generar_oro, prevenir | cuando_mostrado |
| 3059 | Jim Hawkins | Aliado | 3059 | 4 | 27 | 3 |  | etb | barajar, mostrar, poner_en_juego, anular, cancelar |  |
| 3105 | Lucy | Aliado | 3105 | 4 | 27 | 3 |  | etb, activada, condicional | desterrar, poner_en_juego, perder_habilidad, convertir |  |
| 3154 | Peacemaker | Arma | 3154 | 4 | 27 | 2 | Furia | etb | buscar, modificar_fuerza, poner_en_juego, nombrar |  |
| 3171 | Perder la Razón | Talismán | 3011 | 4 | 27 | 4 | Exhumar | condicional | mostrar, jugar, anular, generar_oro |  |
| 3204 | Lucy | Aliado | 3105 | 4 | 27 | 3 |  | etb, activada, condicional | desterrar, poner_en_juego, perder_habilidad, convertir |  |
| 3253 | Peacemaker | Arma | 3154 | 4 | 27 | 2 | Furia | etb | buscar, modificar_fuerza, poner_en_juego, nombrar |  |
| 3328 | Julio Verne | Talismán | 3328 | 4 | 27 | 4 |  | comienzo | modificar_fuerza, jugar, anular, subir, control |  |
| 3365 | Caballero Espejado | Aliado | 3365 | 4 | 27 | 4 | Furia, Imbloqueable | etb | desterrar, destruir, jugar, poner_en_juego |  |
| 3001 | El Monstruo | Aliado | 3001 | 5 | 28 | 3 | Furia, Exhumar | activada | botar, conceder_keyword, anular |  |
| 3020 | Jabberwocky | Aliado | 3020 | 5 | 28 | 3 |  | etb, condicional | poner_en_juego, perder_habilidad, anular, convertir, control, cancelar |  |
| 3063 | Wendy | Aliado | 3063 | 5 | 28 | 4 | Imbloqueable | etb | robar, desterrar, poner_en_juego, anular, prevenir |  |
| 3161 | El Monstruo | Aliado | 3001 | 5 | 28 | 3 | Furia, Exhumar | activada | botar, conceder_keyword, anular |  |
| 3262 | Pipin el Breve | Aliado | 3262 | 5 | 28 | 3 | Imbloqueable | etb | buscar, modificar_fuerza, poner_en_juego |  |
| 3337 | Líder del Comité | Aliado | 3337 | 5 | 28 | 3 |  | etb, vigilia, activada | robar, poner_en_juego, perder_habilidad, mirar, nombrar, descartar |  |
| 3351 | Don Quijote | Aliado | 3351 | 5 | 28 | 4 | Exhumar, Indesterrable | etb, activada | robar, buscar, jugar, poner_en_juego, generar_oro |  |
| 3366 | La Mancha | Tótem | 3366 | 5 | 28 | 4 | Indestructible, Indesterrable | fase_final, activada | robar, buscar, barajar |  |
| 3368 | Miguel de Cervantes | Oro | 3368 | 5 | 28 | 2 |  | activada, condicional | jugar, poner_en_juego, perder_habilidad, anular, generar_oro, control |  |
| 3374 | Hattori Hanzo | Aliado | 3374 | 5 | 28 | 5 | Furia, Imbloqueable | activada | desterrar, barajar, mostrar, modificar_fuerza | dano_al_destierro |
| 3003 | Padre Dagon | Aliado | 3003 | 5 | 29 | 3 |  | activada | destruir, poner_en_juego, perder_habilidad, anular, prevenir, cancelar |  |
| 3006 | Dhampir | Aliado | 3006 | 5 | 29 | 4 | Furia | ataque, activada, condicional | robar, botar, mostrar | en_vez_de |
| 3126 | Roderick Usher | Aliado | 3126 | 5 | 29 | 3 | Imbloqueable | etb, fase_final | jugar, poner_en_juego, subir | cambiar_portador |
| 3163 | Padre Dagón | Aliado | 3003 | 5 | 29 | 3 |  | activada | destruir, poner_en_juego, perder_habilidad, anular, prevenir, cancelar |  |
| 3166 | Dhampir | Aliado | 3006 | 5 | 29 | 4 | Furia | ataque, activada, condicional | robar, botar, mostrar | en_vez_de |
| 3321 | Malevolente | Aliado | 3321 | 5 | 29 | 3 |  |  | poner_en_juego, anular, control, prevenir, copiar | elegir_raza_etb |
| 3358 | Regresa la Razón | Talismán | 3358 | 5 | 29 | 3 |  | condicional | jugar, anular, mirar, generar_oro |  |
| 3360 | Cueva de Montesinos | Tótem | 3360 | 5 | 29 | 3 |  | etb, condicional | robar, desterrar, barajar, botar, poner_en_juego, descartar, control |  |
| 3009 | Cthulhu | Aliado | 3009 | 5 | 30 | 3 | Exhumar | etb, activada | barajar, poner_en_juego, perder_habilidad, convertir |  |
| 3022 | Sombrerero Loco | Aliado | 3022 | 5 | 30 | 4 |  | etb, fase_final | buscar, barajar, modificar_fuerza, poner_en_juego, anular |  |
| 3049 | Angel Gadreel | Aliado | 3049 | 5 | 30 | 4 | Indestructible | etb | barajar, mostrar, poner_en_juego, anular, prevenir |  |
| 3142 | Lady Madeline | Aliado | 3142 | 5 | 30 | 4 | Imbloqueable | etb, salida | robar, desterrar, barajar, mostrar, poner_en_juego |  |
| 3145 | Mung | Aliado | 3145 | 5 | 30 | 4 | Furia, Exhumar |  | buscar, modificar_fuerza, perder_habilidad |  |
| 3169 | Cthulhu | Aliado | 3009 | 5 | 30 | 3 | Exhumar | etb, activada | barajar, poner_en_juego, perder_habilidad, convertir |  |
| 3241 | Lady Madeline | Aliado | 3142 | 5 | 30 | 4 | Imbloqueable | etb, salida | robar, desterrar, barajar, mostrar, poner_en_juego |  |
| 3244 | Mung | Aliado | 3145 | 5 | 30 | 4 | Furia, Exhumar |  | buscar, modificar_fuerza, perder_habilidad |  |
| 3300 | Flor de Lis | Oro | 3300 | 5 | 30 | 3 |  | etb | barajar, mostrar, poner_en_juego, descartar, cancelar |  |
| 3315 | Dulce Canasta | Oro | 3315 | 5 | 30 | 3 |  | etb, activada, condicional | buscar, desterrar, modificar_fuerza, poner_en_juego |  |
| 3375 | Imentet | Aliado | 3375 | 5 | 30 | 3 |  | etb, activada | robar, desterrar, botar, conceder_keyword, destruir, poner_en_juego |  |
| 3002 | Sherlock Holmes | Aliado | 3002 | 5 | 31 | 3 |  | etb | robar, poner_en_juego, perder_habilidad, convertir, control, cancelar |  |
| 3005 | Peter Pan | Aliado | 3005 | 5 | 31 | 3 |  | etb, activada | robar, buscar, modificar_fuerza, jugar, poner_en_juego, generar_oro |  |
| 3162 | Sherlock Holmes | Aliado | 3002 | 5 | 31 | 3 |  | etb | robar, poner_en_juego, perder_habilidad, convertir, control, cancelar |  |
| 3165 | Peter Pan | Aliado | 3005 | 5 | 31 | 3 |  | etb, activada | robar, buscar, modificar_fuerza, jugar, poner_en_juego, generar_oro |  |
| 3225 | Roderick Usher | Aliado | 3126 | 5 | 31 | 3 | Imbloqueable | etb, fase_final | jugar, poner_en_juego, subir, control | cambiar_portador |
| 3324 | Nombre de Horus | Oro | 3324 | 5 | 31 | 4 |  | etb, condicional | desterrar, poner_en_juego, mirar |  |
| 3335 | El Rey y el Verdugo | Aliado | 3335 | 5 | 31 | 3 | Imbloqueable | etb | robar, desterrar, barajar, poner_en_juego |  |
| 3004 | Ángel Vengador | Aliado | 3004 | 5 | 32 | 3 |  | etb, activada | buscar, barajar, poner_en_juego |  |
| 3039 | Las Aventuras de Sherlock Holmes | Oro | 3039 | 5 | 32 | 3 |  | etb | buscar, modificar_fuerza, poner_en_juego, copiar |  |
| 3064 | James Moriarty | Aliado | 3064 | 5 | 32 | 3 | Exhumar | etb, activada, condicional | robar, desterrar, destruir, poner_en_juego, control, prevenir |  |
| 3078 | Las Aventuras de Sherlock Holmes | Oro | 3039 | 5 | 32 | 3 |  | etb | buscar, modificar_fuerza, poner_en_juego, copiar |  |
| 3084 | Dorian Gray | Aliado | 3084 | 5 | 32 | 3 |  | etb, condicional | barajar, poner_en_juego, anular, control, cancelar |  |
| 3164 | Ángel Vengador | Aliado | 3004 | 5 | 32 | 3 |  | etb, activada | buscar, barajar, poner_en_juego |  |
| 3183 | Dorian Gray | Aliado | 3084 | 5 | 32 | 3 |  | etb, condicional | barajar, poner_en_juego, anular, control, cancelar |  |
| 3273 | Endimión | Aliado | 3273 | 5 | 32 | 3 |  | activada, condicional | modificar_fuerza, poner_en_juego, control, copiar |  |
| 3326 | Siete Enanos | Aliado | 3326 | 5 | 32 | 3 |  | etb | buscar, modificar_fuerza, poner_en_juego, copiar |  |
| 3304 | Was | Oro | 3304 | 5 | 33 | 3 |  | etb, fase_final, condicional | desterrar, mostrar, poner_en_juego, control, cancelar |  |
| 3014 | Drácula | Oro | 3014 | 5 | 34 | 4 |  | etb | robar, poner_en_juego, perder_habilidad, anular, prevenir, cancelar |  |
| 3015 | Drácula | Oro | 3014 | 5 | 34 | 4 |  | etb | robar, poner_en_juego, perder_habilidad, anular, prevenir, cancelar |  |
| 3267 | Inti | Aliado | 3267 | 5 | 34 | 5 | Indestructible, Única | etb, activada, condicional | barajar, poner_en_juego, anular, control |  |
| 3363 | Dulcinea | Aliado | 3363 | 5 | 35 | 3 | Indestructible | etb, condicional | robar, buscar, barajar, poner_en_juego, anular |  |
