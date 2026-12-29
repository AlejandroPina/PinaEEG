# Primer estudio de la alimentación analógica de ±2,5 V

> Elección de piezas y primera simulación. La solución aplicada en el esquema v0.3 es [simple.md](simple.md).

**Estado: propuesta simulada. No está aplicada al esquema ni a la placa, y nada se ha medido.** La protección frente a averías, y los valores que cambian con ella, están en [proteccion.md](proteccion.md).

Sustituye al elevador de 5,33 V (U5), a su bobina y filtro, y a los reguladores U6 y U7. Es la misma idea que usan OpenBCI Cyton (LM2664 + TPS72325 + LP5907) y HackEEG.

## Circuito

```text
VSYS (3,3-4,4 V) --+-- 4,7 ohm -- LM2664 (inversor) -- 4,7 ohm -- TPS72325 --> -2,5 V (AVSS)
                   +-- 2,2 ohm -- TPS73225 --> +2,5 V (AVDD)      [solo si ya hay -2,5 V]
                   +------------- TPS7A2030 --> 3,0 V (ADS_DVDD: ADS1299 digital y U10)
AN_EN enciende el conjunto. Los electrodos trabajan alrededor de 0 V.
```

| Pieza | LCSC | Existencias | USD/ud. | Nota |
|---|---|---|---|---|
| LM2664M6X/NOPB | C108573 | 50 000 o más | desde 0,18 (6 000 uds.) | 40 mA; conmuta siempre, sin modo a ráfagas documentado |
| TPS72325DBVR | C69932 | 14 116 | 0,97 | −2,5 V |
| TPS73225DBVR | C2758473 | 816 | 1,70 | +2,5 V. Sustituye al TPS79325, que solo admite 10 µF a la salida |
| TPS7A2030PDBVR | C963429 | 27 951 | 0,26 | 3,0 V, porque 3,3 V no cabe con VSYS a 3,3 V |

Datos del 29/12/2026 de buscadores, no de la cesta de LCSC. Hay copias de otras marcas con nombres casi iguales (`-TP`, `-HXY`, `(MS)`): no sirven.

**LM27762 descartado**, aunque lo reúne todo en un chip: con poca carga salta pulsos y su frecuencia puede bajar de 2 kHz, cerca de la banda de medida. Es el mismo tipo de problema que tenía U5.

## Resultados

Consumo supuesto de 8 mA. «Peor caso»: inversor a 40 kHz, 8 Ω de interruptores y condensadores de 5 µF efectivos.

| Caso | Margen del regulador de −2,5 V | Rizado antes de él | AVDD − AVSS |
|---|---|---|---|
| VSYS 3,7 V | 1,05 V | 0,35 mVpp | 4,997 V |
| VSYS 4,4 V | 1,75 V | 0,35 mVpp | 4,997 V |
| VSYS 3,15 V, peor caso | 0,43 V | 2,7 mVpp | 4,997 V |

- Con 40 dB de rechazo en el regulador, el peor rizado quedaría en unos 27 µVpp en AVSS, a 40 kHz o más: lejos de la banda EEG y antes del rechazo del propio ADS1299.
- La resistencia de salida máxima de la ficha del LM2664 (25 Ω) es algo mayor que la simulada; quita unos 0,06 V más de margen.
- Un salto de 10 mA mueve las salidas unos 2 mV. El modelo simplifica los reguladores: su respuesta real será peor.
- Pico de entrada al arrancar: 1,4 A sin resistencia; 0,35-0,39 A con 4,7 Ω. Por eso se añade.
- Repetido con un paso de cálculo cuatro veces menor: mismo resultado.

## Averías

- **Falta la tensión negativa.** Si el regulador de +2,5 V arranca solo, AVSS sube a unos +2 V; el máximo absoluto del ADS1299 es +0,2 V. Un diodo Schottky lo deja en +0,29 V: tampoco basta. **Solución:** dos transistores que no dejan encender el +2,5 V hasta que existe el −2,5 V. Con ellos todo queda a 0 V. La pérdida de la tensión negativa en marcha se trata en [proteccion.md](proteccion.md).
- **Regulador negativo en corto.** AVSS bajaría hasta unos −4,4 V. Supera los límites del ADS1299 (−3 V frente a masa y 5,5 V en total) y la corriente por los electrodos sube con la tensión:

| Caso | Tensión | Dos patillas | Peor electrodo | Total |
|---|---|---|---|---|
| Máximo por tolerancias | 5,09 V | 42 µA | 76 µA | 238 µA |
| v0.2, con U6 en corto | 5,62 V | 46 µA | 83 µA | 263 µA |
| Regulador negativo en corto, VSYS 4,4 V | 6,94 V | 57 µA | 103 µA | 325 µA |

En esa avería la propuesta es **peor que la v0.2**. Lo resuelve el corte de [proteccion.md](proteccion.md).

## Hasta dónde fiarse

- El modelo es **propio**, hecho con datos de las fichas; no es de TI. Sirve para márgenes, orden de encendido y rizado del inversor. **No demuestra** la estabilidad de los reguladores, su ruido ni el acoplamiento por la placa.
- El rechazo se aplica a mano. La información de TI para 100 kHz es contradictoria (40 y 48 dB); se usa 40.
- Las averías de corriente se escalan desde el cálculo de `proteccion_electrodos.py`, no se han simulado.
- Los tiempos de arranque de los reguladores son supuestos. TI da 1 u 8 ms para el TPS723, según la versión del chip.

## Pendiente al pasarlo al esquema

1. Separar AVSS (−2,5 V) de la masa analógica en todos los condensadores y patillas; revisar uno a uno con la figura 78 del ADS1299.
2. Cambiar los protectores de electrodo (hoy unidireccionales a masa) por bidireccionales.
3. Incorporar el corte automático y simular el 3,0 V digital.
4. Repetir la estabilidad de BIAS, y añadir puntos de medida de cada tensión con masa al lado.
5. Confirmar precios y existencias en la cesta.

## Repetirla

```powershell
python casos_bipolar.py
python lanza.py 8 final_peor.cir rin4.7.cir averia_perm.cir
python analiza_bipolar.py final_peor.txt rin4.7.txt averia_perm.txt
```

Fuentes: [ADS1299](https://www.ti.com/lit/ds/symlink/ads1299.pdf), [LM2664](https://www.ti.com/lit/ds/symlink/lm2664.pdf), [TPS723](https://www.ti.com/lit/ds/symlink/tps723.pdf), [LM27762](https://www.ti.com/product/LM27762), [Cyton](https://github.com/OpenBCI/V3_Hardware_Design_Files), [HackEEG](https://github.com/starcat-io/hackeeg-shield).
