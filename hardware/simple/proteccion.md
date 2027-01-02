# Alimentación y arranque para banco

[Esquema](Esquema.pdf) · [Cálculos estáticos](comprobar.py) · [Simulación de arranque](arranque.py)

Cuatro AA NiMH de carga externa. Los cálculos usan la tensión en VBAT tras Q1, salvo que se indique tensión en vacío. SW1 permite quitar alimentación. Abrirlo para guardar el equipo. Tras un corte con 4,5 V en VBAT, R1 todavía consume aproximadamente 0,45 mA. El supervisor mide el paquete completo y puede pasar por alto una celda invertida.

## Pulsador y corte

U1 OUTA (1) controla RUN. OUTB (6) descarga UV cuando VPRE supera el umbral. R4 de 259 kΩ une RUN y UV permanentemente. R5/R6 son de 178 kΩ/10 kΩ. R1 eleva RUN desde VBAT. C1 de 150 nF filtra UV.

SW2 es un pulsador con retorno SPDT que abre antes de cerrar. COM va a C57 de 470 nF, cuyo otro extremo va a UV. NO carga C57 desde VBAT por R2 de 240 kΩ. NC descarga C57 por R3 de 249 kΩ hacia UV. Los números de contacto son funcionales hasta elegir el pulsador. Al soltar, R3 queda en paralelo con C57. Si se mantiene pulsado, C57 bloquea la corriente continua ideal. El cruce entre contactos conserva R4. Como pauta inicial de banco, pulsar 0,5 s. Para repetir, soltar y esperar inicialmente 1 s. Con +20 % en C57 y +0,1 % en R3, la constante sería 141 ms.

La variante anterior propuesta con contacto simple y 1 MΩ permanente en paralelo con C57 deja un camino desde VBAT si se mantiene pulsado. El corte calculado baja a 4,154–4,393 V. Para comparar, 3,3 × 1,03 + 1 = 4,399 V es el criterio conservador de entrada de U2 en PWM. Se eligió el contacto conmutado para eliminar ese camino sin aumentar el recuento. Revisar disponibilidad y coste del pulsador.

| Condición de la versión dibujada | VBAT calculada |
|---|---:|
| Inicio de pulsación, C57 descargado y UV en equilibrio instantáneo aproximado | 4,459–4,734 V |
| Corte en marcha, pulsado o suelto en régimen permanente ideal | 4,482–4,736 V |
| Rearme teórico desde RUN bajo en continua | 7,473–7,946 V |

La primera fila aproxima C57 por un corto y omite la dinámica de C1. La última extrapola fuera del intervalo de pilas. El margen inferior de 83 mV respecto a 4,399 V puede agotarse en un transitorio. [TPS3700, pp. 4–7](https://www.ti.com/lit/ds/symlink/tps3700.pdf). Se barren 396–404 y 387–400 mV, VOL de 0–250 mV, ±25 nA de INA+ y ±300 nA de OUTB. Se aplica la fuga de tabla en ambos sentidos como ensayo de sensibilidad. Las tensiones de prueba de ficha difieren de las de UV. Carga supuesta de RUN ±1,8 µA. Comprobar fugas de placa y condensador, arranque lento, rebotes, SW2 atascado y reinserción rápida.

## Resultados de arranque

Ejecutar python3 arranque.py con NumPy. Modelo de comportamiento adaptado de revision-simple 8bbd56d. Una ejecución correcta aquí exige un solo flanco de encendido y cero cortes en 42 ms. Se ensayan pilas en vacío, resistencia serie de 0,15 y 0,55 Ω, dos capacidades por condensador, dos signos de fuga, con y sin rebote. Se añade un salto digital de 400 mA durante 2 ms. La variante de reintento parte de una carga residual estimada tras 1 s, sin simular el ciclo previo completo.

| Tensión en vacío | Soltando a 25 ms | Retenido hasta 42 ms |
|---|---:|---:|
| 4,9 V | 27/32 | 32/32 |
| 5,1 V | 32/32 | 32/32 |
| 5,6 V | 32/32 | 32/32 |
| 6,4 V | 32/32 | 32/32 |

El reintento dio los mismos recuentos. Los cinco cortes a 4,9 V ocurren con 0,55 Ω y fuga positiva. Con C1 de 100 nF y barrido de 80 y 120 nF hubo además dos arranques dobles a 5,1 V con rebote por grupo de 32. Repetir con tiempos reales. Los resultados son casos elegidos, sin interpretación estadística. El modelo simplifica los reguladores, omite la corriente real del ESP durante el arranque y presupone los retardos de U1. La retención de 42 ms cubre solo parte de la carga de C57.

## Regulación y fallos abiertos

- [TPS62162, pp. 4 y 6](https://www.ti.com/lit/ds/symlink/tps62160.pdf). U2 TPS62162DSGR con EP (9) soldado a AGND. Un corto de U2 puede llevar VBAT a 3V3, incluido DVDD del ADS y el aislador. RUN bajo no interrumpe un puente físico.
- [TPS63070, pp. 3, 7, 12–13 y 17](https://www.ti.com/lit/ds/symlink/tps63070.pdf). PS/SYNC bajo. R10/R11 de 113 kΩ/20 kΩ al 0,1 % dan 5,32 V. Con 0,792–0,808 V y ±100 nA se estiman 5,24657–5,39365 V estáticos en VPRE. Comprobar C efectiva de salida de al menos 18 µF para L efectiva de 1,8 µH. El límite absoluto de 12 V de U3 no garantiza el pico con FB abierto.
- [TPS7A24, pp. 3–6 y 14–15](https://www.ti.com/lit/ds/symlink/tps7a24.pdf). EN de U4 a RUN. R13 de 4,7 Ω al 1 % deja 5,15163 V mínimos estimados en IN a 20 mA totales, incluidos R14 y U5. La precisión se caracteriza a partir de 5,5 V para salida de 5 V. Medir AVDD, ruido frente a alimentación lineal, caída y temperatura. Revisar C14 útil ≥1 µF y capacidad conjunta de salida hasta 50 µF. D1 debe conducir desde OUT a IN. Verificar OUT ≤ IN + 0,3 V durante descarga, incluida retirada de pilas. Referencia de D1 pendiente.
- [ADS1299, pp. 7–8](https://www.ti.com/lit/ds/symlink/ads1299.pdf). Objetivo de AVDD de 4,75–5,25 V en adquisición. Un puente de U4 puede quedar oculto y superar 5,25 V. Entre el máximo estático de VPRE y 5,5 V absolutos quedan 106 mV antes de rizado y transitorios. PG_VPRE observa U3. Probar pérdida de cada rama por separado.
- R7/R8 de 130 kΩ/10 kΩ al 0,1 % y ±15 nA dan 5,532–5,668 V. OUTB detecta exceso de VPRE por encima del máximo absoluto del ADS. El retardo típico de 18 µs con 10 mV de sobreexcitación tampoco acota el pico. Medir UV, RUN, VPRE, VIN_LDO, AVDD y 3V3 ante FB abierto, corto de U4 y fallo doble U3/U4 con cargas artificiales sustitutas. Revalidar la descarga de C1 con 150 nF.
- Mantener VPRE y VBAT alejadas de las entradas en todas las capas. Con dos tramos de 68 kΩ al −0,1 % y 6,4 V se estiman 47,11 µA con retorno ideal. A 12 V incluso tres tramos darían 58,88 µA. Revisar también trayectos agrupados y puentes que eviten resistencias. El criterio interno de 50 µA por trayectoria no acredita seguridad para personas.

**SW2 pendiente de referencia y huella.** Exigir apertura antes de cierre (BBM) y contactos especificados para señal débil. A 6,4 V y con R2 al −0,1 %, al pulsar desde reposo circularían como máximo 6,4 V / 239,76 kΩ ≈ 26,7 µA por NO, y la corriente decae. El [NKK AB15AP](https://www.nkkswitches.com/products/pushbutton-switches/ab/ab15ap) especifica un mínimo de 100 µA. Se descarta. Confirmar con la ficha de la pieza elegida la correspondencia física de NC (1), COM (2) y NO (3) antes de asignar huella. Medir rebote y resistencia de contacto con la carga real.
