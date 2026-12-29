# Propuesta: seguidor de tensión en la referencia

**Estado: calculado con un modelo lineal y datos de ficha. No está en el esquema ni en la placa, y nada se ha medido.** Va con la alimentación de [simple.md](simulacion/simple.md).

## Problema

REF entra por SRB2 y carga con las ocho entradas del ADS1299 y sus condensadores de 47 pF. Cada electrodo carga con una. Con 150 kΩ, esa diferencia deja pasar los 50 Hz y mezcla un poco de cada canal en los demás.

## Circuito

```text
REF -- 150k --+-- +IN  OPA387 (SOT-23-5)  OUT --+-- 220 ohm -- SRB2 (patilla 18)
              |        -IN ---------------------+
           14 pF C0G a masa    alimentacion: AVDD / AVSS, con 100 nF
```

- **14 pF:** junto con los 3 pF del amplificador y la pista igualan los 20 pF de cada canal. Se ajusta al medir.
- **220 Ω:** evita que el amplificador oscile con la capacidad de las ocho entradas.
- **OPA387DBVR:** C4366709, 11 479 uds., 1,64 USD (buscador, 29/12/2026). El OPA376 en SOT-23 tiene el mismo patillaje y sirve de alternativa.

| | OPA387 | OPA376 |
|---|---|---|
| Ruido 0,1-10 Hz | 0,18 µVpp | 0,8 µVpp |
| Corriente de entrada máx. a 25 °C | 150 pA | 10 pA |
| Capacidad de entrada en modo común | 3 pF | 13 pF |
| Rechazo de modo común mínimo a 25 °C | 140 dB (130 en todo el rango) | 76 dB |
| Conmuta por dentro | sí, 100-150 kHz | no |

Se prefiere el OPA387 por su baja deriva, útil para los potenciales lentos, y su poca capacidad. Su conmutación es un riesgo que hay que medir.

## Resultados

Rechazo de 50 Hz sin BIAS, con 4 000 combinaciones de tolerancias y 50 pF de cable supuestos. Mediana / peor 5 % de los canales:

| Electrodos | Sin seguidor | OPA387 | OPA376 |
|---|---|---|---|
| 2 a 10 kΩ | 42 / 41 dB | **77 / 68 dB** | 74 / 67 dB |
| 5 a 50 kΩ | 41 / 39 dB | **69 / 61 dB** | 69 / 60 dB |

| | Sin seguidor | OPA387 |
|---|---|---|
| Mezcla de un canal en otro, 40 Hz / 100 Hz | 0,18 / 0,46 % | menos de 0,001 % |
| Ruido, 65 Hz / 100 Hz | 0,588 / 0,726 µV | 0,598 / 0,739 µV |

- **Estabilidad:** con 220 Ω, margen mínimo de 50° y sobrepico de hasta el 6 % en la simulación, variando la impedancia interna (100 a 600 Ω, supuesta) y la carga (50 pF a 1 nF). Sin resistencia, 10° y 71 %.
- A partir de aquí limitan los electrodos y los cables: buen contacto y electrodos parecidos importan más que otro cambio en la placa.

## BIAS

El seguidor apenas cambia su margen. Se propone subir C50 de 47 a **100 nF**:

| C50 | Ayuda a 50 Hz | Margen en uso previsto / extremo |
|---|---|---|
| 47 nF | 8 a 15 dB | 46° / 20° |
| **100 nF** | **5 a 10 dB** | **62° / 30°** |

Se cambian 3-5 dB de ayuda por estabilidad.

## Averías

- **Entrada del amplificador unida a una alimentación:** queda en serie con los 150 kΩ de REF. Contra BIAS saturado al otro extremo serían unos 17 µA, menos que la avería del ADS1299 ya contada.
- **Salida bloqueada:** los canales monopolares se saturan. No llega al electrodo.
- **Regulador en corto:** el amplificador puede estropearse, igual que el ADS1299 (los dos admiten 5,5 V).
- **Electrodo REF suelto:** la entrada se va hacia un extremo y los canales monopolares se saturan; el programa debe avisar.

## Lo que se pierde

La medida de impedancia del ADS1299 **deja de ver el electrodo REF**, porque queda detrás del amplificador; los demás se siguen midiendo. Propuesta sin simular: sustituir 1 pF de los 14 por un condensador de 1 pF desde un GPIO del ADS1299 e inyectar una onda pequeña solo durante la comprobación.

## Hasta dónde fiarse

Las capacidades de entrada son valores típicos: las dispersiones son supuestas. No incluye la fuga de los protectores, las interferencias de radio, la mezcla de la conmutación del OPA387 ni los efectos de la placa.

## Repetirlo

```powershell
python referencia.py
```

Fichas: [OPA387](https://www.ti.com/lit/ds/symlink/opa387.pdf), [OPA376](https://www.ti.com/lit/ds/symlink/opa376.pdf), [ADS1299](https://www.ti.com/lit/ds/symlink/ads1299.pdf).
