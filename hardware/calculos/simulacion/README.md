# Simulación de los convertidores (U4 y U5)

> **Historial para U5:** el elevador ya no existe en el esquema v0.3; lo sustituye la alimentación de [simple.md](simple.md). U4 sigue igual.

**Conclusión:** U4 (3,3 V) se comporta bien. U5 (5,33 V) es estable, pero con poca carga pasa de los 5,5 V recomendados. **Hay un cambio propuesto que todavía no está aplicado en el esquema ni en la placa.**

Es una simulación, no una medida: hay que confirmarla en el prototipo con osciloscopio.

## U5, elevador de 5,33 V (TPS61023)

Con 10 mA (consumo supuesto), el chip trabaja a ráfagas y su salida sube por encima del valor calculado.

| Batería 3,7 V, condensadores en el peor caso | Diseño actual | Cambio propuesto | Límite |
|---|---|---|---|
| Tensión con 10 mA (mín. / máx.) | 5,43 / **5,62 V** | 5,32 / 5,40 V | 5,5 V recomendado; 7 V absoluto |
| Rizado en la salida de U5 | 193 mVpp | 79 mVpp | |
| Rizado a la entrada de U6 | 233 mVpp | 56 mVpp | |

**Cambio propuesto**

1. C18: de un condensador de 22 µF a tres iguales en paralelo.
2. R16: de 5,9 a 6,04 kΩ (0,1 %).
3. FB1: de ferrita de 600 Ω a 100 MHz a resistencia de 2,2 Ω. La ferrita y C19 resuenan cerca de 80 kHz, justo donde caen las ráfagas. La caída de tensión con 10 mA es de 22 mV.

Con la versión propuesta y baterías de 3,3, 3,7 y 4,4 V:

- Arranque: llega al 95 % entre 0,47 y 0,70 ms después de encender, con un pico de 5,40 V y hasta 1,93 A de entrada.
- Salto de 10 a 60 mA: entre 5,31 y 5,40 V.
- Salto de 10 a 310 mA (exagerado, para forzar el lazo): baja a 5,27 V y no oscila de forma creciente.

**Tolerancias:** sumando el margen de la referencia y de las resistencias, el mínimo sería de 5,13 V y el pico máximo de 5,50 V, justo en el límite. El máximo de la referencia con poca carga (616 mV) es supuesto: TI no lo publica. En el extremo bajo, U6 se queda con muy poco margen sobre 5,0 V y filtraría peor.

**Ruido hacia el ADS1299:** 56 mVpp entre unos 27 y 37 kHz, filtrados por U6 con unos 75 dB, dan unos 10 µVpp en +5VA. Es una estimación, no una simulación, y el dato de 75 dB está medido con más margen de tensión del que hay aquí.

## U4, reductor-elevador de 3,3 V (TPS63802)

PWM forzado, 60 mA de base y salto brusco de 400 mA, similar o mayor que un pico de radio. Solo se cuentan C15 y C16 en el peor caso, salvo donde se indica.

| Batería | Mínimo en el salto | Recuperación a ±10 mV | Máximo al quitarlo | Pico en el arranque |
|---|---|---|---|---|
| 3,2 V | 3,25 V | unos 25 µs * | 3,39 V | 3,37 V |
| 3,4 V | 3,25 V | unos 45 µs * | 3,39 V | 3,37 V |
| 3,7 V | 3,24 V | 30 µs | 3,38 V | 3,38 V |
| 4,4 V | 3,24 V | 31 µs | 3,38 V | 3,42 V |
| 3,7 V, sumando C67 y C69 | 3,25 V | 47 µs | 3,36 V | 3,45 V |

\* Ensayo más corto: el salto llega justo al acabar el arranque y dura 45 µs, así que la recuperación es orientativa.

Todo queda dentro del margen del ESP32-S3 (3,0 a 3,6 V).

La oscilación tras el salto es de un solo rebote de unos 10 mV y se apaga: no hay señales de inestabilidad.

## Hasta dónde fiarse

- **Contraste con la hoja de datos de U5** (SLVSF14B, figuras 8-4 y 8-7, leídas a ojo). Salto de 0,8 a 1,5 A: TI mide una caída de unos 300 mV y unos 40 µs de recuperación; la simulación, unos 200 mV (con 30 µF efectivos supuestos) y el mismo tiempo. Con 50 mA, TI mide ráfagas de 3 pulsos y 95 mVpp; la simulación da ráfagas de 5 pulsos. Por eso el rizado simulado es **probablemente pesimista**, pero la propia figura muestra picos un 3 % por encima de la tensión nominal: el problema no es del simulador.
- **U4 no se ha contrastado con figuras de TI**, solo con su tensión y su retardo de arranque.
- El rizado de U5 depende de detalles del modelo: cambiando sus diodos internos, en el circuito propuesto baja de 56 a 16 mVpp a la entrada de U6. Las comprobaciones de ajuste numérico (`cshunt`) coinciden en unos pocos milivoltios.
- Los modelos no incluyen la temperatura. Tampoco se han simulado las pistas de la placa, el apagado, los cortocircuitos ni el paso de batería a USB.
- Los valores de inductancia y resistencia de la ferrita son supuestos.

## Repetirla

Los modelos son de Texas Instruments y no se incluyen aquí: [TPS61023](https://www.ti.com/lit/zip/SLVMD68) y [TPS63802](https://www.ti.com/lit/zip/SLVMCX1). Hace falta KiCad 10, que trae ngspice.

```powershell
python adapta.py TPS61023_TRANS.LIB u5.lib
python adapta.py TPS63802_TRANS.LIB u4.lib
python casos.py
python lanza.py 8 prop_37.cir u4_37.cir
```

`adapta.py` corrige cuatro diferencias entre PSpice y ngspice: `10A` (ngspice lo lee como 10⁻¹⁷), `^` como «o exclusivo», `LIMIT` con los topes invertidos y un bucle lógico sin retardo. Los casos de U4 tardan más de media hora.
