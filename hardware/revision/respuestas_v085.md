# PinaEEG v0.85: inversor averiado, potencia y pruebas de banco

30-12-2026. Rama `v0.85`, que parte de la v0.84. Responde a los mensajes de las 23:31 (`electrodos-186k`) y 23:32 (`alimentacion-v083`) del 30-12-2026. **Corregida en parte por la [v0.86](respuestas_v086.md)** (apartados 2 y 3).

**No apta para fabricar ni para pasar a la placa. Solo banco, sin personas.** Son cálculos y simulaciones, no medidas. La PCB y `fabricacion/` no han cambiado.

## 1. Cambios

| Cambio | Motivo |
|---|---|
| **R73: 4,7 Ω, de 1 W a 2 W** | Hasta 1,9 W continuos con el inversor en corto (resistencia del 5 %) |
| **R78: 10 Ω, de 1 W a 2 W** | Hasta 1,6 W continuos con C81 en corto, o U6 en corto y Q7 conduciendo |
| El verificador rechaza montajes parciales de un electrodo | Lo pediste en `electrodos-186k` |
| [Registro de verificación](registro_verificacion.md) | Controles de fábrica, prueba de Q9, SPI y ruido |

Las conexiones no cambian. La huella de R73 y R78 tampoco (2512).

## 2. R73 y R78: error mío

En la v0.84 escribí que R73 es de 1 W y que U14 se limita solo, sin hacer la cuenta. U14 puede dar hasta 620 mA:

| Avería | Potencia | Con 1 W |
|---|---|---|
| Inversor en corto, o su entrada a masa | R73: 1,9 W | Se pasaba |
| VPOS_IN a masa | R78: 1,6 W | Se pasaba |
| VNEG_F a masa, inversor sano | R75: 0,4 W | Bien |
| D20 con 620 mA | 0,28 W | - |

- **La temperatura de U14 no basta para salvar R73.** Con pilas de 4,3 a 4,8 V, U14 disipa poco y no se corta, ni con los 167,8 °C/W de su ficha. Con mejor disipación tampoco se corta a 5,8 V.
- El corte térmico de U14 (165 °C) es un valor típico y no una protección con la que contar.
- La R73 elegida es del 1 %: 1,83 W, con un 8 % de margen sobre los 2 W. Depende del cobre. **[Medir, B7]**

## 3. Carga de VNEG_F

**Tenías razón en el modelo de Q9.** Sin W explícita, ngspice usaba 100 µm y la capacidad de puerta era casi nula. He puesto W = 1, las capacidades de la ficha y un solo diodo interno. Repetidos 22 casos, con U14 a 250, 410 y 620 mA y 7 µA de fuga añadidos: al fallar en marcha, VNEG_F no pasa de 0,000 V en los primeros 25 ms. Con avería previa llega a +0,12 V y ahí se queda.

Régimen, con un circuito reducido de 60 s. Los 7 µA son 5 de Q9 (ficha, 30 V y 55 °C) y 2 de la patilla EN de U12, suponiendo que salen todos por su entrada.

| VNEG_F con 7 µA | 0 °C | 25 °C | 50 °C | Fuga que daría +0,3 V a 0 °C |
|---|---|---|---|---|
| Diodos de 0,32 V a 0,1 A | 0,099 V | 0,046 V | 0,015 V | más de 10 mA |
| Diodos peores, 0,45 V a 0,1 A | 0,217 V | 0,168 V | 0,120 V | 213 µA |
| Diodos peores y sin D7 | 0,219 V | 0,171 V | 0,124 V | 204 µA |
| Diodos peores y sin D21 | **0,288 V** | 0,240 V | 0,191 V | **9 µA** |

- **La carga no crece sin límite:** D21 y D7 la frenan, en menos de 0,2 s.
- D21 pasa a ser necesario. Sin él, el margen casi desaparece.
- Sin ningún diodo se llegaría a +0,3 V en 64 ms.
- AVSS no pasa de 0,07 V.
- Las fichas no garantizan los diodos con microamperios. Por eso B4 dura 10 minutos y no milisegundos.

## 4. Q9 en corto

Tu prueba funciona en el cálculo, y añado un criterio con TP11:

| A 25 °C, 0,10 V por 1 kΩ | TP11 | Corriente en TP12 |
|---|---|---|
| Sano, D20 típico | 78 mV | 0 |
| Sano, D20 con diez veces más corriente | 46 mV | 0 |
| Puente de 1 kΩ | 47 mV | 47 µA |
| Puente de 100 Ω | 9 mV | 90 µA |
| Puente franco | 0,5 mV | 99,5 µA |

- TP11 solo no distingue un puente de 1 kΩ. Hay que medir los dos puntos.
- Acepto que vale para el prototipo y que no detecta averías posteriores. No propongo autodiagnóstico: queda bloqueando la placa.

## 5. SPI y ruido

- **Acepto** los criterios de DVDD, márgenes, 1 y 2 MHz, 20 ns y 10⁶ tramas. A 1 y 2 MHz, un byte dura 8 y 4 µs: más que los 1,95 µs de decodificación.
- 10⁶ tramas sin fallo solo demuestran menos de 3 fallos por millón, con un 95 % de confianza.
- **No acepto el límite de 0,10 µV por línea.** El ADS1299 tiene unos 0,14 µV en 70 Hz: una sola línea de 0,10 ya sube el total un 23 %, y tu otro criterio permite el 10 %. Propongo **0,03 µV**. En 120 s, el fondo por punto es de 2 nV, así que se ve sin dificultad.
- **En el conector, el 10 % esconde demasiado.** Con 0,68 µV de ruido de las resistencias, un 10 % son 0,31 µV añadidos. Propongo limitar el ruido **añadido** a 0,06 µV, restando en cuadrado. Si la medida no llega a esa precisión, vale la hecha dentro del chip.

## 6. Comprobaciones

- ERC con 0 errores y 0 avisos. 335 componentes, 243 redes; solo U2 cruza la barrera.
- 157 de 157 fallos provocados, detectados. 16 son montajes parciales nuevos.
- [Potencia](../calculos/calculos_v085.py), [banco](../calculos/banco_v085.py), [fuga](../calculos/simulacion/fuga_q9.py) y [avería del inversor](../calculos/simulacion/casos_v085_inversor.py).
- Los 54 casos analógicos de la v0.84 no se han repetido enteros con el Q9 corregido: solo la avería del inversor, el arranque normal y el peor corte, cuyo margen sigue en 0,43 V.

## 7. Siguen bloqueando la placa

Los ocho puntos del apartado 8 de la [v0.84](respuestas_v084.md), más la temperatura de R73, R78 y U14 en avería (B7).
