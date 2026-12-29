Actúa como ingeniero electrónico sénior, experto en EEG, ADS1299 y alimentación de bajo ruido. Revisa de forma crítica esta propuesta. NO reescribas el encargo ni me des un plan: quiero que encuentres errores.

CONTEXTO
- EEG de 8 canales, de mesa, open source y no clínico (investigación y neurofeedback). ADS1299 + ESP32-S3, Bluetooth, microSD, batería de litio y USB con aislamiento de datos y alimentación.
- Nada fabricado ni medido. El primer prototipo será solo de banco, sin personas.
- El diseño anterior alimentaba el ADS1299 con un elevador a 5,33 V y un regulador de 5,0 V. Se descarta: con poca carga el elevador llegaba a 5,62 V en simulación, y no quedaba margen entre lo que pide el regulador y el máximo del elevador.
- La propuesta usa ±2,5 V, como OpenBCI Cyton (LM2664 + TPS72325 + LP5907) y HackEEG. Copia la idea y dos piezas de Cyton, no su circuito. El corte automático es nuestro.
- Todavía no se ha pasado al esquema ni a la placa.

CIRCUITO PROPUESTO
1. VSYS (3,3 a 4,4 V) -> interruptor TPS22918 (CT 1 nF; descarga QOD con 220 ohm en serie) -> VANA.
2. Negativo: VANA -> 4,7 ohm -> LM2664 (condensadores de 5 uF efectivos) -> 10 ohm + 1,5 uF -> TPS72325 -> AVSS = -2,5 V, unos 70 uF efectivos.
3. Positivo: VANA -> 33 ohm + 1,5 uF -> TPS73225 -> AVDD = +2,5 V, unos 36 uF efectivos.
4. Dos transistores (NPN con emisor en AVSS y base a masa por 100k, y PNP) solo habilitan el TPS73225 cuando ya hay tensión negativa.
5. DVDD del ADS1299 = 3,0 V con TPS7A2030 desde VANA, habilitado desde el +2,5 V. Un SN74LVC244A alimentado a 3,0 V adapta las señales del ESP32 (3,3 V).
6. Descarga de 2,2k en AVDD y en AVSS; Schottky de AVSS a masa.
7. Dos TPS3700 como vigilantes de ventana, alimentados desde los 3,3 V generales:
   - AVDD: divisor 82,5k / 3,24k / 14,7k a masa. Dispara por exceso a 2,70-2,77 V y por falta a 2,17-2,24 V.
   - AVSS: divisor 232k / 21,5k / 226k entre 3,3 V filtrados y AVSS. Dispara por exceso a -2,62/-2,80 V y por falta a -2,11/-2,26 V.
8. Encendido = AN_EN Y (sin exceso, con espera de 40 ms) Y (sin falta, O arrancando, 200 ms). Con puertas 74LVC, sin depender del programa. Tras un corte queda apagado hasta que AN_EN baja y vuelve a subir.
9. AVSS, VREFN, los condensadores de VREFP y VCAP1-4 referidos a -2,5 V. DGND a 0 V. BIASREF interno (0 V).
10. Electrodos: 62k en serie por electrodo y en la referencia, 47 pF diferenciales, BIAS con 120k en serie, 1M y 47 nF en el lazo. Los protectores ESD unidireccionales a masa (TPD4E05U06) se cambiarán por bidireccionales, por ejemplo TPD4E02B04.

RESULTADOS (simulación en ngspice con un modelo PROPIO hecho con datos de las fichas, no con modelos de TI)
- Normal: 5,00 V entre AVDD y AVSS; consumo supuesto de 8 mA. Rizado del inversor a 40-80 kHz: antes de añadir el corte y cambiar los filtros, unos 27 uVpp estimados en AVSS en el peor caso, suponiendo 40 dB de rechazo.
- Con 3,15 V de entrada quedan 0,35 V de margen en los reguladores. El TPS73225 garantiza precisión con 0,5 V.
- Regulador negativo en corto, VSYS 4,4 V: 6,65 V sin corte; 5,34 V con corte (5,47 V en el peor caso). Corta en 0,17-0,26 ms.
- Regulador positivo en corto: 6,57 V sin corte; 5,39 V con corte (5,48 V en el peor caso). Corta en 0,19-0,22 ms.
- Inversor en corto con su entrada: AVSS sube a +0,32 V sin corte y no pasa de 0 V con corte.
- Límites absolutos del ADS1299: AVDD-AVSS 5,5 V; AVSS-DGND de -3 a +0,2 V.
- No hay cortes por error con saltos de 10 mA ni con cambios de VSYS entre 3,15 y 4,4 V.

PROBLEMAS QUE YA CONOCEMOS
- Un ADS1299 averiado con tensiones correctas: hasta unos 74-76 uA por el peor electrodo y unos 235 uA en total. Sin resolver.
- Dos averías a la vez no están cubiertas.
- No se ha simulado DVDD, la estabilidad real de los reguladores, la temperatura ni la placa.
- Margen pequeño, de 0,02 a 0,16 V, frente a los 5,5 V absolutos.

PREGUNTAS
1. ¿Hay algún error que impida funcionar o pueda dañar el ADS1299? Revisa polaridades, encendido, apagado, pérdida de batería y corrientes inversas.
2. ¿Son correctas estas piezas y valores según sus fichas? Mira sobre todo LM2664, TPS72325 y TPS73225 con esos condensadores y resistencias, y las entradas del TPS3700 cuando AVSS es negativa o falta alguna tensión.
3. ¿La lógica de corte puede oscilar, no cortar, volver a encender o quedarse bloqueada?
4. ¿Merece la pena el corte o hay una solución más simple y segura? Compárala con lo que hace Cyton. ¿Bastaría con limitar la tensión, o elegir otras resistencias?
5. ¿Qué ruido puede meter el LM2664 en el EEG (0-100 Hz), incluidas las mezclas con la frecuencia de muestreo, y cómo lo medirías?
6. ¿Cómo reducirías la corriente si se avería el ADS1299 sin empeorar demasiado el ruido? Di qué límite de qué norma aplicas y en qué condición.
7. ¿Es correcto el punto 9, comparado con la conexión bipolar de la ficha del ADS1299?
8. ¿Qué simulaciones faltan antes de dibujar el esquema, y qué medidas antes de conectar a una persona?

CÓMO RESPONDER
- Empieza con un veredicto: pasar al esquema, pasar tras corregir, o rediseñar.
- Después, una tabla: gravedad (crítico, importante, menor), problema, por qué, cambio concreto con valores, y fuente (ficha y apartado).
- Separa lo que has comprobado en una ficha, lo que has calculado y lo que supones. Si no puedes consultar una ficha, dilo. No inventes cifras ni piezas.
- Termina con las tres cosas que cambiarías primero. Escribe en español claro: no soy ingeniero electrónico.
