# PinaEEG v0.84: electrodos de 186 kΩ y alimentación

30-12-2026. Rama `v0.84`, que parte de la v0.83. Responde a dos mensajes de las 22:28 del 30-12-2026: `electrodos-186k` y `alimentacion-v083`.

**No apta para fabricar ni para pasar a la placa. Solo banco, sin personas.** Son cálculos y simulaciones con modelos propios, no medidas. La PCB y `fabricacion/` no han cambiado.

## 1. Cambios

| Cambio | Motivo |
|---|---|
| Todas las vías con 62 + 62 kΩ, protector y 62 kΩ: 8 activos, 8 segundos polos, REF y BIAS | Tema de electrodos |
| R135 a R138, R165 a R168 y D22, sin montar | Los segundos polos 5 a 8 tenían una sola resistencia y ningún protector. Ahora son iguales a los demás |
| **Q9 (AO3400A)** entre el inversor y R75, con la puerta a masa | Solo deja pasar tensión negativa hacia U12 |
| R175: 10 Ω y 1 W, 2512 | DVDD en corto |
| Modelos: fuera los restos de U7 y el doble consumo de VPOS_IN | Errores que señalaste |

Montados: canales 1 a 8, segundos polos 1 y 2, REF y BIAS. Sin montar: segundos polos 3 a 8.

## 2. Electrodos: qué cambia frente a 150,8 kΩ

Corriente por un electrodo con el ADS1299 roto, en µA. Cuerpo de 0 Ω, resistencias al −1 %, los demás caminos al rail contrario. 11 retornos es lo montado; 13, con los polos 3 y 4; 17, con todo.

| Caso | 150,8 kΩ | 186 kΩ |
|---|---|---|
| Normal, 5,10 V, 11 / 13 / 17 retornos | 31,3 / 31,7 / 32,3 | 25,4 / 25,7 / 26,2 |
| Una puenteada, 5,10 V | 45,4 / 46,2 / 47,4 | 36,6 / 37,2 / 38,2 |
| Una puenteada, 5,55 V (pulso) | 49,4 / 50,3 / 51,6 | 39,8 / 40,5 / 41,5 |
| Una puenteada, 6,51 V (U18 averiado) | 57,9 / 59,0 / 60,5 | 46,7 / 47,5 / 48,7 |
| **Dos puenteadas, 5,10 V** | 81 / 84 / 88 | **65 / 68 / 71** |
| Protector propio en corto y ADS1299 roto a 2,75 V, 11 retornos | 24,2 | 19,7 |
| Lo mismo con una puenteada | 43,7 | 35,2 |
| Protector en corto y BIAS a tope, lo demás sano | 10,2 | 8,3 |
| Retorno por una masa ajena, 2,75 V | 18,4 | 14,9 |

Son cotas resistivas. **Dos resistencias puenteadas siguen pasando de 50 µA:** de ahí los requisitos del apartado 3.

| Otros efectos | 150,8 kΩ | 186 kΩ |
|---|---|---|
| Ruido, 70 Hz, con ADS1299 y U13 | 0,617 µV | 0,682 µV |
| Ruido, 40 Hz | 0,467 µV | 0,516 µV |
| Filtro de cada canal | 9,0 kHz | 7,3 kHz |
| Desplazamiento por 10 nA de fuga del protector | 1,01 mV | 1,24 mV |
| Rechazo de 50 Hz sin BIAS, electrodos de 2 a 10 kΩ: mediana / peor 5 % | 79 / 71 dB | 77 / 69 dB |
| Electrodos desiguales, 5 a 50 kΩ | 70 / 61 dB | 70 / 61 dB |
| Electrodos muy desiguales, 5 a 200 kΩ | 58 / 49 dB | 57 / 49 dB |
| Margen del lazo de BIAS, C50 = 100 nF: uso previsto / extremo | 62° / 30° | 58° / 29° |

- El modelo de rechazo usa resistencias al 1 %; las de la lista son del 0,1 %.
- Con electrodos muy desiguales manda la impedancia del electrodo, no estas resistencias.
- El ruido de la cadena de REF es común a los 8 canales. Lo quita una media común; un canal suelto, no.
- La medida de impedancia debe restar 372 kΩ por bucle, no 302.
- **Existencias:** quedaban 325 unidades de la 62 kΩ en 1206 (C870834). Cada placa lleva 12.

## 3. Requisitos para la placa y la fábrica

1. Las tres resistencias de cada vía, separadas y sin alinear, para que una sola gota de estaño no pueda puentear dos.
2. Ninguna pista de alimentación junto a los nodos E, M o P.
3. En fábrica, medir cada tramo: 62 kΩ de E a M, 62 kΩ de M a P y 62 kΩ de P a la entrada. La suma sola no basta.
4. Medir el aislamiento de cada electrodo a los demás y a masa.

## 4. Inversor en corto

**Confirmo tu resultado en frío.** Consulté dos fichas:

- [1N5819HW de Diodes](https://www.diodes.com/assets/Datasheets/ds30217.pdf), p. 2: 0,32 V como máximo a 0,1 A y 25 °C. En frío sube.
- [SS34 de Vishay](https://www.vishay.com/docs/88751/ss32.pdf), fig. 3: unos 0,23 V típicos a 10 mA y 25 °C. No mejora.

La lista usa otras marcas, así que solo orientan. **Dos diodos no pueden garantizar los 0,3 V de U12.** Por eso añado Q9 en serie, con la caída de un transistor encendido.

| Inversor en corto | Entrada de U12, sin Q9 | Entrada de U12, con Q9 | AVSS, con Q9 |
|---|---|---|---|
| 0 °C | +0,317 V | **0,000 V** | +0,001 V |
| 10 °C | +0,302 V | **0,000 V** | +0,001 V |
| 27 °C | +0,276 V | **0,000 V** | +0,001 V |
| 50 °C | +0,241 V | **0,000 V** | +0,001 V |
| Avería previa, 0 a 50 °C | - | **≤ 0,003 V** | +0,010 V |

- Aguanta también sin D20, sin D21 y sin los dos a la vez, y con el umbral mínimo de Q9 (0,65 V).
- **Por el modelo, Q9 en corto es una avería oculta:** todo funciona, pero vuelve la columna «sin Q9». D20 y D21 quedan como respaldo.
- Q9 sin conducir, solo con su diodo interno: el margen de U12 baja a 0,065 V a 25 mA. Q9 abierto, D20 en corto o D21 en corto: no hay −2,5 V y +2,5 V no arranca.
- El margen de U12 en régimen no empeora: 0,43 V a 25 mA en el peor caso, también con umbral máximo y 0 °C.
- Q9 no corta la energía aguas arriba. R73, D20 y U14 siguen calientes hasta que el ESP32 corta o se apaga el equipo. U14 se limita solo; R73 es de 1 W. **[Medir]**

## 5. DVDD

| Caso | Resultado |
|---|---|
| DVDD en corto a masa | R175 disipa 0,32 a 0,33 W sin límite de tiempo, con un pico de 0,57 W. Con 1 W aguanta sin depender del ESP32. AVDD baja a 1,83 V |
| R175 abierta | DVDD a 0 V. U10 se alimenta de la misma red, así que tampoco empuja las entradas del ADS1299 |
| Consumo digital de 2 mA | DVDD = 2,477 V |
| Consumo digital de 10 mA | DVDD = 2,396 V |

- **Nivel de MISO y DRDY:** hace falta más de 2,222 V. Con 10 mA y +2,5 V un 2 % baja quedan unos 2,35: margen de 0,12 V.
- **SPI a 2,5 V: abierto.** La ficha no da tiempos entre 2,0 y 2,7 V y no los interpolo. Propongo empezar con un reloj lento en banco y medir.
- **Ruido por compartir AVDD: abierto.** No está simulado. Hay que medirlo con SPI, radio y microSD en marcha, y compararlo con DVDD de una fuente aparte.

## 6. Enclavado con las cargas corregidas

51 casos. Los 14 con U6 en corto acaban apagados con un solo encendido. También con 0 o 10 mA digitales.

- El pico de +2,5 V baja de unos 3,0 a 2,87 V al quitar cargas que no existían; 2,97 con retardo × 4.
- Pulsar SW4 otra vez con la avería presente: enciende una vez más y se apaga.
- Quitar las pilas 20 ms y volver a ponerlas **con SW4 pulsado** enciende el equipo.
- El resto coincide con la v0.83: 2,75 V durante 20 µs apaga; WINB o R171 abiertos dejan sin protección y sin aviso.

## 7. Comprobaciones

- ERC con 0 errores y 0 avisos. Verificador: 335 componentes, 243 redes; solo U2 cruza la barrera. 140 de 140 fallos provocados, detectados.
- **Fallo mío corregido:** `pruebas_negativas.py` no comprobaba que el esquema de partida estuviera bien. Una tanda dio 140 de 140 sin valer. Ahora se detiene.
- `casos_v084_analogica.py`: 54 casos, todos con la versión final. U6 en corto: 5,46 V entre AVDD y AVSS; con retardo × 4, 5,56 V y 0,56 ms por encima de 5,5.
- [Diferencias de conexiones](diferencias_v083_v084.md) y [cálculos](../calculos/calculos_v084.py).

## 8. Siguen bloqueando la placa

1. SPI y ruido con DVDD a 2,5 V tomada de AVDD.
2. Forma de detectar Q9 en corto, WINB abierto y R171 abierta: hoy solo en banco.
3. Retardos reales de U3, U5, U16, U17 y U18, y fuga de D17.
4. Exceso de +2,5 V al arrancar frente al umbral de U18.
5. Pilas NiMH recién cargadas por encima de 5,8 V: medir, o añadir una inhibición.
6. SW1 en corriente continua; portapilas polarizado y tapa con bloqueo.
7. Fallo de U15 hacia el ADS1299.
8. Revisión por un ingeniero con experiencia en equipos médicos.
