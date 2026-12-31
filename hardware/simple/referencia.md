# Referencia y BIAS · revisión de la propuesta de entradas

Solo banco. Esta propuesta modifica la conexión directa a REF_LOCAL descrita en interfaces.md. [Modelo ejecutable](referencia.py) con Python 3 sin dependencias. Se ejecuta con `python3 hardware/simple/referencia.py`.

## Decisión provisional de circuito

- REF atraviesa su cadena de protección de 204 kΩ antes de la entrada no inversora de un OPA387. Alimentar el amplificador desde los 5 V analógicos, desacoplar con 100 nF y cerrar la realimentación directamente desde la salida a la entrada inversora. Probar 100 Ω en serie **después** de la realimentación hacia REF_LOCAL para aislar la carga capacitiva. Verificar sobreimpulso y ruido. La simulación supone salida ideal. Dejar huella de 15 pF C0G a masa local en la entrada, inicialmente sin montar.
- Mantener la selección física de CH1–3. Conectar REF_LOCAL o la entrada auxiliar protegida al positivo de cada canal mediante un conmutador de apertura previa al cierre. CH4–8 positivos a REF_LOCAL. SRB1 y SRB2 abiertos. Si se empleara SRB2 como sustituto, un cable auxiliar olvidado quedaría unido a la referencia activa a través de su cadena. Eliminar los selectores exigiría controlar físicamente esa conexión o aceptar que el modo depende de desenchufar cables. Conservar la configuración actual para comparar.
- BIASOUT a BIASINV mediante 1 MΩ en paralelo con 33 nF de partida, antes de los 204 kΩ de la salida BIAS. Ensayar también 22 y 47 nF en la misma huella. Comenzar con CH5–8, ambas polaridades, BIAS_SENSP y BIAS_SENSN a 0xF0. Mantener las dos máscaras emparejadas y retirar canales sin contacto. No extrapolar el resultado a máscaras diferentes.
- BIASREF_INT y PD_BIAS en CONFIG3, dirección 0x03, bits 3 y 2. Preservar el resto de bits según el modo de referencia. Leer de vuelta. La p. 33 cita CONFIG2 por error aparente. El mapa de p. 48 y el ejemplo de p. 68 coinciden en CONFIG3.

## Qué se ha calculado

[TI ADS1299, pp. 9, 20, 33, 48 y 68](https://www.ti.com/lit/ds/symlink/ads1299.pdf) y [TI OPA387, pp. 1 y 7](https://www.ti.com/lit/ds/symlink/opa387.pdf). Se aproximan los 20 pF de entrada del ADS como capacidad a masa por patilla, los 3 pF de modo común del OPA como carga de REF y las resistencias internas de BIAS por 220 kΩ. Son aproximaciones de parámetros de ficha. La distribución real de capacitancias es crítica. Ocho entradas en paralelo cargarían REF con 160 pF frente a 20 pF por canal.

Modelo lineal de ocho canales comunes iguales. Contacto de canal y de BIAS de 10 kΩ, cable de 100 pF por vía, capacidad corporal a masa de 150 pF, 47 pF entre entradas. Se varían contacto y cable de REF. La tabla expresa −20 log10 de la conversión de modo común a diferencial a 50 Hz antes de BIAS. Más dB es mejor. No incluye el rechazo interno del convertidor.

| REF | Directa | Seguidor | Seguidor + 15 pF |
|---|---:|---:|---:|
| 10 kΩ, 100 pF | 40,5 | 58,8 | 77,4 |
| 50 kΩ, 100 pF | 37,9 | 76,4 | 57,4 |
| 10 kΩ, 200 pF | 40,2 | 61,6 | 74,9 |
| 50 kΩ, 200 pF | 36,9 | 55,3 | 50,7 |

Los máximos pueden ser cancelaciones fortuitas. La elección sin 15 pF favorece el peor de los cuatro casos. La primera tabla de salida del programa también ilustra el residuo con 10 nF en BIAS y una perturbación de 10 mV antes del cierre del lazo.

## Estabilidad exploratoria

Se aproxima el amplificador de BIAS por un integrador de 100 kHz de producto ganancia por ancho de banda. Cada pareja de salidas del PGA aporta el doble de su modo común. Se incluyen retorno de BIAS, cargas de las entradas y cables. Para el barrido se amplían los cables hasta 300 pF por vía y la capacidad corporal hasta 500 pF. Se estima un único cruce de ganancia unidad. Mínimos del conjunto simulado, que pueden ocurrir en casos diferentes:

| C en paralelo con 1 MΩ | Margen de fase estimado | Reducción de modo común a 50 Hz |
|---|---:|---:|
| 4,7 nF | 24,5° | 26,0 dB |
| 10 nF | 34,2° | 20,6 dB |
| 22 nF | 47,9° | 14,0 dB |
| 33 nF | 56,0° | 10,6 dB |
| 47 nF | 63,1° | 7,7 dB |

33 nF da un compromiso inicial. La estabilidad real depende también de polos adicionales, contactos complejos, canales bipolares, impedancia de salida, dispersión, cableado y desconexiones. Medir ganancia y fase con simulador de electrodos y barrer las configuraciones de uso antes de fijar valores. Comparar espectros con BIAS activo e inactivo y modo común controlado. Registrar sin filtro de red.

## Ruido y referencia por software

Se mantiene el límite calculado de 0,681 µV RMS para dos cadenas de 204 kΩ a 25 °C en 1–70 Hz, antes de sumar electrónica. Un seguidor comparte el ruido de REF entre canales. Al restar la media de N canales comunes simultáneos, el término idéntico desaparece y la parte resistiva independiente queda en sqrt(4 k T R B × (1 − 1/N)). Resultan 0,450 µV para ocho canales y 0,431 µV para cinco. El montaje cambia la señal EEG y pierde una dimensión. Mantener los datos originales y ofrecer la media solo como procesamiento opcional, excluyendo pares bipolares y canales defectuosos. El objetivo de 0,5 µV de ruido bruto sigue abierto.

El modelo omite fugas de protectores, ruido del OPA, respuesta real del PGA, acoplamiento de red por cada cable, impedancia de entrada resistiva, parásitos y saturación. Tampoco acredita seguridad. Incluir salida del seguidor a cada raíl y cortocircuito del selector en la revisión de fallos.
