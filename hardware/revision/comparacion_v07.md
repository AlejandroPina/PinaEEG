# PinaEEG: comparación de las dos v0.7 y propuesta de diseño único

30-12-2026. Compara la v0.7 de este repositorio («A») con la v0.7 de ChatGPT («B», `PinaEEG_07_KiCad.zip`). Ninguna de las dos está lista para fabricar ni probada en banco.

**Conclusión: ninguna gana entera.** B tiene mejor reparto de la alimentación. A tiene mejor arranque del ADS1299 y mejor protección contra pilas al revés. Propongo unir esas partes.

## Qué se ha comprobado

- B: exportada su netlist con KiCad 10. Sus 746 conexiones coinciden con su texto. ERC con 0 avisos, pero 666 de las 746 patillas de su biblioteca son «pasivas», así que ese 0 prueba poco.
- B: patillas de TPS62933F, TPS7A24, TPS3700 y SN74LVC2G125 cotejadas con sus fichas: correctas.
- A: ERC con 0 avisos, verificador propio correcto y 25 de 25 fallos provocados detectados.
- Secuencia del ADS1299 de ambas simulada con el mismo modelo **propio** (no es el de los fabricantes): sirve para comparar y encontrar fallos, no para dar algo por demostrado.

## Fallos de B (ChatGPT)

| Nº | Gravedad | Fallo | Prueba | Cambio mínimo |
|---|---|---|---|---|
| B1 | Alta | Al encender primero +2,5 V, el ADS1299 empuja AVSS a positivo. Máximo absoluto: +0,2 V (ficha, 7.1). | Simulado: de +0,24 a +0,33 V en 6 de 7 arranques; +0,09 V solo sin las cargas de referencia. Su documento ya lo señala como pendiente. | Secuencia de A |
| B2 | Alta | Pilas al revés con VSYS aún cargado: Q6 tarda en cortar por R101 = 10 kΩ. U4 y U14 admiten -0,3 V. | Simulado: VSYS llega a -2,2 V desde 4,8 V. Desde 1 V o menos no baja de 0. Su documento lo confía al enclavamiento mecánico. | R101 = 100 Ω, AO3407A y supresor de A |
| B3 | Media | No se puede cargar el primer programa por USB: R71 deja U2.PIN a masa y solo el programa la sube. J4 (serie) no va montado. | Ficha ADuM4160: PIN conecta la resistencia que anuncia el equipo al PC. | R71 a +3V3, como A |
| B4 | Media | 0 de 269 componentes tienen huella y muchos no tienen referencia de compra. No se puede pasar a placa. | Netlist | Huellas y lista de A |
| B5 | Baja | R12 = 31,3 kΩ no es un valor normalizado (E192: 31,2 y 31,6). | Serie E192 | 31,6 kΩ: 3,33 V |
| B6 | Baja | Con las pilas agotadas y el interruptor puesto quedan unos 0,6 mA, casi todo por R3 y R102. | Cálculo | R3 = R4 = 100 kΩ, R102 = 100 kΩ |
| B7 | Baja | SW1 corta toda la corriente y exige un interruptor de 2 A, sin elegir. | Documento | Interruptor de señal, o elegir pieza |

## Fallos de A (este repositorio)

| Nº | Gravedad | Fallo | Prueba | Cambio mínimo |
|---|---|---|---|---|
| A1 | Media | Con las pilas agotadas y el interruptor puesto quedan unos 1,5 mA, porque U15 sigue encendido. Puede dañar las pilas en días o semanas. | Ficha TL1963A: 1 a 1,5 mA | Corte de B, que apaga todos los reguladores |
| A2 | Media | Corta tarde: VSYS de 3,46 a 3,67 V, unos 0,9 V por pila. Con pilas desiguales, la más débil puede invertirse. | Cálculo | Corte de B: unos 4,22 V |
| A3 | Media | Rearranque repetido: al apagarse, las pilas se recuperan y vuelve a encender. B también puede rearmarse, pero con más margen. | Cálculo | Corte de B y reposo por programa |
| A4 | Media | Radio, tarjeta y parte analógica comparten VSYS. | Esquema | Rama analógica propia, como B |
| A5 | Baja | Baja la tensión con un regulador lineal para todo el equipo: pierde un 13 % con pilas a 5 V. | Cálculo | Convertidor directo de B |
| A6 | Baja | Dos masas (GNDA y GND) unidas en NT1: es fácil estropearlo al trazar. | Criterio de diseño | Una sola masa continua, como B |
| A7 | Baja | J5 saca +3V3 al exterior. | Esquema | Quitarlo, como B |

La v0.6 tenía además un fallo grave, ya corregido en A: el +2,5 V podía no arrancar.

## Diseño único propuesto (v0.8)

| Parte | De | Decisión |
|---|---|---|
| Portapilas, fusible, supresor D12, Q6 AO3407A con 100 Ω | A | Fusible rearmable frente a fusible fijo: decidir midiendo |
| Corte por pilas bajas (U3 TPS3700, unos 4,22 V) y aviso a unos 4,54 V | B | Con R3, R4 y R102 de 100 kΩ. Recalcular tolerancias |
| 3,3 V: TPS62933F directo de pilas | B | R12 = 31,6 kΩ. Su ruido a 500 kHz hay que medirlo |
| Analógica: TPS7A24 a 3,72 V, independiente | B | Con D10 |
| Secuencia -2,5 V, +2,5 V y 3,0 V, con Q7 y Q8 | A | Quitar U16. Llevar al ESP32 un aviso de «+2,5 V correcto» |
| Lectura del ADS1299 con U15 (SN74LVC2G125) | B | Mejor que mis resistencias de 1 kΩ |
| USB aislado | Iguales | R71 a +3V3 (A) |
| Entradas, 75 + 75 kΩ, protectores, referencia y BIAS | Iguales | Sin cambios |
| Desacoplo de AVDD y AVSS | Ambas | La tabla de patillas del ADS1299 pide 1 µF entre AVDD y AVSS; su figura 78 los dibuja a masa. Poner ambos y simular |
| Masa | B | Una sola, sin NT1 |
| Huellas, referencias de compra, generador y verificador | A | |

Primera comprobación de la unión: mi secuencia alimentada a 3,72 V con límite de 200 y 300 mA. En 5 casos (arranque, peor caso, apagado y reencendido a los 5 ms) arranca siempre, con AVSS máximo de 0,00 V y margen mínimo de 0,29 V en U12. Falta repetir la batería completa.

## Lo que ninguna de las dos resuelve

- Una pila débil entre cuatro: las dos miran solo la suma. Usar juegos iguales, o medir cada pila (exige más cables).
- Corrientes por los electrodos con averías: hay que rehacer el cálculo para el diseño unido.
- Ruido de los convertidores cerca de las frecuencias del ADS1299 (1,024 y 2,048 MHz), consumo real y autonomía.
- Aislamiento, compatibilidad electromagnética y uso con personas: exigen medidas y un revisor humano.

## Límites de esta comparación

El modelo del ADS1299 al encender es una suposición (10 a 25 mA entre AVDD y AVSS): B1 debe confirmarse midiendo. No se ha simulado la estabilidad del TPS62933F ni del TPS7A24. Simulaciones: `calculos/simulacion/casos_simple.py`, `casos_pilas.py` y `casos_comparacion.py`.
