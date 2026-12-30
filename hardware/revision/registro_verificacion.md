# Registro de verificación

Lo que hay que comprobar antes de confiar en el diseño. Empieza en la v0.85. **Nada de la parte B, C o D está hecho: no hay placa ni prototipo.** Los números son criterios propios para banco, no límites de los fabricantes.

| Estado | Significado |
|---|---|
| Automático | Lo comprueba `herramientas/verificar.py` cada vez que se genera el esquema |
| Simulado | Modelo propio; no sustituye a la medida |
| Pendiente | Sin hacer |

## A. Esquema

| Nº | Comprobación | Estado |
|---|---|---|
| A1 | Las 18 vías llevan 62k, 62k, protector y 62k, y llegan al pin correcto | Automático |
| A2 | Un segundo polo se monta entero o no se monta; los 5 a 8 exigen D22; los conectores 3 y 4, sus resistencias | Automático (nuevo) |
| A3 | Entrada de U12 por debajo de +0,3 V con el inversor en corto y Q9 sano | Simulado |
| A4 | R73 y R78 soportan de forma continua U14 al límite | Calculado; falta B7 |

## B. Alimentación, en banco y sin electrodos

| Nº | Prueba | Criterio | Estado |
|---|---|---|---|
| B1 | **Q9 en corto.** Sin pilas ni USB, todo descargado. +0,10 V por 1 kΩ a TP11; TP12 a 0 V con un instrumento de baja carga | Sano: TP12 < 1 µA **y** TP11 ≥ 30 mV. En corto: TP12 cerca de 99 µA y TP11 cerca de 0,5 mV. Todo lo demás: no apta. TP11 y TP12 cerca de 0 a la vez: prueba inválida | Pendiente |
| B2 | Validar B1 con un puente de 0 Ω y otro de 1 kΩ entre D y S | 0 Ω: unos 99 µA. 1 kΩ: unos 47 µA a 25 °C | Pendiente |
| B3 | Q9 abierto o sin conducir | Arranque normal: TP12 a menos de 0,1 V de TP11, sin carga | Pendiente |
| B4 | Inversor en corto forzado, 0, 25 y 50 °C | TP12 < +0,3 V durante 10 minutos, no solo en el instante del fallo | Pendiente |
| B5 | Fuga real hacia TP12 en B4 | < 7 µA | Pendiente |
| B6 | WINB y R171 abiertos | Detectarlos antes de cada tanda de pruebas | Pendiente |
| B7 | Temperatura de R73, R78, D20 y U14 en B4, con pilas de 4,3 a 5,8 V, hasta equilibrio y sin firmware | R73 y R78 por debajo del límite de su ficha a esa temperatura; ninguna pieza cercana dañada | Pendiente |

B1 no detecta una avería que aparezca después. Mientras no haya una comprobación periódica, Q9 no cuenta como protección permanente.

## C. SPI y ruido con DVDD de 2,5 V

| Nº | Prueba | Criterio | Estado |
|---|---|---|---|
| C1 | DVDD durante la comunicación | ≥ 2,34 V | Pendiente |
| C2 | Niveles alto y bajo en cada receptor, en DRDY y en el cruce al ESP32 | ≥ 100 mV de margen, sin sobreimpulsos fuera de ficha | Pendiente |
| C3 | SPI modo 1, a 1 MHz y a 2 MHz | DIN y MISO con ≥ 20 ns de reserva | Pendiente |
| C4 | 10⁶ tramas por condición: tensión mínima y máxima; 0, 25 y 50 °C; radio y microSD activas | Cero errores de registro, cabecera, alineación o DRDY. Unos 17 min por condición a 1000 muestras/s | Pendiente |
| C5 | Ruido de los 8 canales, ganancia 24, 500 y 1000 muestras/s, 3 registros alternados de 120 s, 0,5 a 70 Hz. Comparar con DVDD externa, sin R175 | Entradas cortocircuitadas dentro del chip: aumento ≤ 10 % | Pendiente |
| C6 | Líneas nuevas en el espectro, hasta 100 Hz | ≤ 0,03 µV eficaces cada una, propuesta de Claude; ChatGPT propuso 0,10. **Por acordar** | Pendiente |
| C7 | Lo mismo en el conector | Ruido **añadido** ≤ 0,06 µV, no un porcentaje. **Por acordar** | Pendiente |

## D. Placa y fábrica: electrodos

| Nº | Prueba | Criterio | Estado |
|---|---|---|---|
| D1 | Revisión del cobre y las vías en las dos caras | Ningún puente posible entre E y P, ni entre M y la entrada; las tres resistencias, sin alinear | Pendiente |
| D2 | Ninguna alimentación junto a E, M o P; retorno de las descargas separado de las señales | Revisión del trazado | Pendiente |
| D3 | Medir cada tramo, sin alimentar y con tensión pequeña, controlando caminos paralelos y diodos | 62 kΩ, con tolerancia e incertidumbre anotadas | Pendiente |
| D4 | Continuidad hasta el pin correcto del ADS1299 | Cada electrodo a su entrada | Pendiente |
| D5 | Presencia y orientación de los protectores | Inspección: medir resistencias no detecta su ausencia | Pendiente |
| D6 | Fugas y aislamiento entre electrodos y a masa, tras limpiar | Umbral por fijar con el instrumento | Pendiente |
| D7 | Lazo de BIAS con cables y cargas extremos | Sin oscilación | Pendiente |

**No aplicar una prueba de alta tensión directamente a las entradas.**
