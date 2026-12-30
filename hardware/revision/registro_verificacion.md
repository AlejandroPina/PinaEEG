# Registro de verificación

Lo que hay que comprobar antes de confiar en el diseño. Empieza en la v0.85; esta versión es la de la v0.86. **Nada de la parte B, C o D está hecho: no hay placa ni prototipo.** Los números son criterios propios para banco, no límites de los fabricantes.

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
| A3 | Entrada de U12 por debajo de +0,3 V con el inversor en corto y Q9 sano, aunque D21 esté abierto | Simulado, con R176 |
| A4 | R73 y R78 soportan U14 a 620 mA | **Condicionado:** solo potencia nominal; falta B7 y la curva de reducción con el cobre final |
| A5 | R176 entre VNEG_F y masa; ninguna pieza ajena en VNEG, VNEG_Q ni VNEG_F | Automático (nuevo) |

## B. Alimentación, en banco y sin electrodos

| Nº | Prueba | Criterio | Estado |
|---|---|---|---|
| B1 | **Q9 en corto.** Sin pilas ni USB, todo descargado. +0,10 V por 1 kΩ a TP11; TP12 a 0 V con un instrumento de baja carga | Sano: TP12 < 1 µA **y** TP11 ≥ 30 mV. En corto: TP12 cerca de 99 µA y TP11 cerca de 0,5 mV. Todo lo demás: no apta. TP11 y TP12 cerca de 0 a la vez: prueba inválida | Pendiente |
| B2 | Validar B1 con un puente de 0 Ω y otro de 1 kΩ entre D y S | 0 Ω: unos 99 µA. 1 kΩ: unos 47 µA a 25 °C | Pendiente |
| B3 | Q9 abierto o sin conducir | Arranque normal: TP12 a menos de 0,1 V de TP11, sin carga | Pendiente |
| B4 | Inversor en corto forzado, 0, 25 y 50 °C. Sin nada conectado a TP12 salvo un voltímetro de alta impedancia | TP12 < +0,3 V hasta que se estabilice, 10 minutos como máximo. **Parar antes** si una pieza llega al límite de B7 | Pendiente |
| B5 | Fugas por separado, no durante B4. **Q9:** +0,55 V en TP11 y TP12 a 0 V, a 25, 55 y 85 °C. **U12:** R75 retirada, equipo encendido, TP12 a 0 V y luego a +0,1 V, restando R176 | Suma < 60 µA: con R176 da menos de +0,15 V. No supone ninguna cota de ficha | Pendiente |
| B6 | WINB y R171 abiertos | Detectarlos antes de cada tanda de pruebas | Pendiente |
| B7a | Temperatura con el inversor en corto: R73, D20, U14 y cobre. 4,3 a 5,8 V, sin firmware | Ver debajo | Pendiente |
| B7b | Lo mismo con INV_IN a masa: R73 y U14 | Ver debajo | Pendiente |
| B7c | Lo mismo con VPOS_IN a masa: R78 y U14 | Ver debajo | Pendiente |
| B8 | **D21 abierto.** A 25 °C, sin alimentación y descargado: TP12 a +0,25 V y TP16 a +0,15 V con dos fuentes limitadas a 1 mA | Más de 200 µA en TP12, o tensión limitada por la fuente: sano. Entre 105 y 185 µA: abierto. Validar retirando D21 | Pendiente |
| B9 | **R176 abierta.** Sin alimentación: +0,05 V en TP12, midiendo la corriente | 23 µA o algo más. Cerca de 0: abierta | Pendiente |

**B7, en los tres casos:** anotar corriente de pico y eficaz, duración, si U14 cicla, y temperatura de la pieza, del cobre y de las vecinas. Fijar antes, con las fichas, la temperatura de parada de cada pieza y parar al alcanzarla. No mantener 10 minutos si se supera.

B1 no detecta una avería que aparezca después. Mientras no haya una comprobación periódica, Q9 no cuenta como protección permanente.

## C. SPI y ruido con DVDD de 2,5 V

| Nº | Prueba | Criterio | Estado |
|---|---|---|---|
| C1 | DVDD durante la comunicación | ≥ 2,34 V | Pendiente |
| C2 | Niveles alto y bajo en cada receptor, en DRDY y en el cruce al ESP32 | ≥ 100 mV de margen, sin sobreimpulsos fuera de ficha | Pendiente |
| C3 | SPI modo 1, a 1 MHz y a 2 MHz | DIN y MISO con ≥ 20 ns de reserva | Pendiente |
| C4 | 10⁶ tramas por condición: tensión mínima y máxima; 0, 25 y 50 °C; radio y microSD activas | Cero errores de registro, cabecera, alineación o DRDY. Unos 17 min por condición a 1000 muestras/s | Pendiente |
| C5 | Ruido de los 8 canales, ganancia 24, 500 y 1000 muestras/s, 3 registros alternados de 120 s, 0,5 a 70 Hz. Comparar con DVDD externa, sin R175 | Entradas cortocircuitadas dentro del chip: aumento ≤ 10 % | Pendiente |
| C6 | Líneas nuevas en el espectro, hasta 100 Hz, sin filtro de red. Integrar el lóbulo de la ventana y restar el fondo local | ≤ 0,03 µV eficaces cada una | Pendiente |
| C7 | Lo mismo en el conector, por canal. ΔP = RMS² compartida − RMS² externa, en parejas alternadas | Límite superior del 95 % de ΔP < 0,0036 µV² (0,06 µV añadidos). Dar signo e incertidumbre. **3 parejas no bastan: unas 25 por canal, 51 para los 8 a la vez.** No se sustituye por C5 | Pendiente |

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
