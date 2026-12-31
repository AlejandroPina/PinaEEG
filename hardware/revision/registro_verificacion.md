# Registro de verificación

Lo que hay que comprobar antes de confiar en el diseño. Empieza en la v0.85; esta versión es la de la v0.88. **Nada de la parte B, C o D está hecho: no hay placa ni prototipo.** Los números son criterios propios para banco, no límites de los fabricantes.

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
| A6 | R176 o C77 en corto con el firmware parado | Simulado: U20 corta en 3 a 16 ms y enclava, desde la [v0.87](respuestas_v087.md). El corte puede tener una avería oculta: B12 |
| A7 | Corte de U11: conexiones, valores y diodos propios, separados de WINB | Automático (nuevo) |

## B. Alimentación, en banco y sin electrodos

| Nº | Prueba | Criterio | Estado |
|---|---|---|---|
| B1 | **Q9 en corto.** Sin pilas ni USB, todo descargado. +0,10 V por 1 kΩ a TP11; TP12 a 0 V con un instrumento de baja carga | Sano: TP12 < 1 µA **y** TP11 ≥ 30 mV. En corto: TP12 cerca de 99 µA y TP11 cerca de 0,5 mV. Todo lo demás: no apta. TP11 y TP12 cerca de 0 a la vez: prueba inválida | Pendiente |
| B2 | Validar B1 con un puente de 0 Ω y otro de 1 kΩ entre D y S | 0 Ω: unos 99 µA. 1 kΩ: unos 47 µA a 25 °C | Pendiente |
| B3 | Q9 abierto o sin conducir | Arranque normal: TP12 a menos de 0,1 V de TP11, sin carga | Pendiente |
| B4 | **Avería del inversor emulada**, en un cupón **sin U11 ni U14**: resistencia de 0 a 22 Ω entre INV_IN y VNEG, a 0, 25 y 50 °C. **Nunca unir OUT y V+ con U11 montado** | TP12 < +0,25 V hasta que se estabilice, 10 minutos como máximo, con corte automático. [procedimiento](ensayos_inversor_v086.md), apartado 3 | **Bloqueado:** faltan el útil y las temperaturas de parada |
| B5 | Fugas con **piezas sueltas**: Q9 a 0,55 V y U12 con IN a +0,1 V. No se mide en TP11 ni TP12 | Suma < 60 µA a cada temperatura, de 0 a 85 °C, contando incertidumbres y sin cancelar signos. Tope del instrumento: indeterminado. [procedimiento](ensayos_inversor_v086.md), apartado 4 | **Bloqueado:** falta el útil |
| B6 | WINB y R171 abiertos | Detectarlos antes de cada tanda de pruebas | Pendiente |
| B7a | Temperatura con la avería emulada: R73, D20, U14 y cobre. Primero el cupón; luego la placa completa **sin U11**, de 4,3 a 5,8 V, sin firmware | Ver debajo | **Bloqueado:** igual que B4 |
| B7b | Lo mismo con INV_IN a masa, sin U11: R73 y U14 | Ver debajo | Pendiente |
| B7c | Lo mismo con VPOS_IN a masa, sin U11: R78 y U14 | Ver debajo | Pendiente |
| B8 | **D21.** Con R178 quitada, fuente flotante de 1 mA entre TP12 (+) y TP28, tope 0,5 V. Después, montar R178 y medir TP28 a masa | De 0,08 a 0,35 V, conduce; en el tope, abierto **o mal contacto**; menos de 0,05 V, en corto. R178, con cuatro hilos: < 0,1 Ω. [Procedimiento](respuestas_v087.md), apartado 6 | Candidato, sin validar |
| B9 | **R176 abierta, o R176 o C77 en corto.** Después de B1. TP12 y TP16 a −0,25 V, límite de 1 mA | Absorbe de 100 a 145 µA: compatible con sana. Todo lo demás, no apta. No descarta una fuga de 10 kΩ. [procedimiento](ensayos_inversor_v086.md), apartado 5 | Candidato, sin validar |
| B10 | **Sobrecarga de U11**, con resistencia de TP12 a masa y el corte independiente ya comprobado: 47 Ω, con el ESP32 **funcionando** y con el ESP32 **bloqueado** y `AN_EN` en alto | El corte independiente actúa en los dos casos y no rearma. Sin él, no se hace | **Bloqueado:** hasta pasar B12 y tener el corte externo de respaldo |
| B11 | AN_ON durante el reinicio, con perro guardián y al grabar el programa | Bajo por R17 todo el tiempo | Pendiente |
| B12a | **Corte de U11, funcional,** con R73 quitada e inyección desconectada: 120 Ω y 75 Ω de TP36 a masa | 120 Ω no corta; 75 Ω sí, en 14 a 42 ms, y `PWR_EN` queda a 0. No acredita el umbral. [Procedimiento](ensayo_corte_v088.md) | **Bloqueado:** candidato, sin validar. Una vez validado, en cada placa y tras cada reparación o sobrecarga |
| B12b | **Calibración en corriente:** rampa de 1 mA/s desde 35 mA, y los dos extremos por separado | Corta entre 37,1 y 43,1 mA, descontando el error del amperímetro. Solo a la temperatura medida | **Bloqueado:** candidato, sin validar |
| B12c | **Comparador y diodos:** inyección en TP35; TP31 con `AN_EN` a 0 y a 3,3 V; D23 y D24 a 1 mA en los dos sentidos | TP30 entre 0,396 y 0,404 V. Tablas del [procedimiento](ensayo_corte_v088.md), apartados 5 y 6. Validar con diodos quitados y puenteados | **Bloqueado:** candidato, sin validar |
| B12d | **Canal A,** en la placa de validación sin U4 ni U9 | 2,80 V apaga y 3,20 V permite, medidos en C110 | **Bloqueado:** candidato, sin validar |
| B13 | +3V3 con radio y microSD activas | No baja de 3,10 V: por debajo de 3,05 el canal A puede apagar lo analógico | Pendiente |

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
