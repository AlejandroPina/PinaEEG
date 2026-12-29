# Descartada: corte automático de la alimentación de ±2,5 V

> Se conserva como historial. La solución aplicada en el esquema v0.3 es [simple.md](simple.md). Fallos conocidos: las entradas de los TPS3700 pueden bajar de −0,3 V, no se vigila la tensión total y puede reencender si se van y vuelven los 3,3 V.

**Estado: propuesta simulada con un modelo propio. No está en el esquema ni en la placa, y nada se ha medido.** Completa [bipolar.md](bipolar.md).

## Circuito

```text
VSYS -- TPS22918 (interruptor, CT 1 nF) -- VANA --+-- 4,7 ohm -- LM2664 -- 10 ohm -- TPS72325 --> -2,5 V (70 uF)
             ^                                    +-- 33 ohm -- TPS73225 --> +2,5 V (36 uF) [solo si ya hay -2,5 V]
             |                                    +-- TPS7A2030 --> 3,0 V digital [habilitado desde el +2,5 V]
   AN_EN y (sin exceso, con espera de unos 40 ms) y (sin falta, o arrancando durante unos 200 ms)
             ^
   dos TPS3700 (uno por tensión), alimentados desde los 3,3 V generales
```

- **Vigilancia de +2,5 V:** divisor 82,5k / 3,24k / 14,7k. **De −2,5 V:** 232k / 21,5k / 226k desde los 3,3 V filtrados. Todas al 0,1 %.
- **Reencendido:** tras un corte queda apagado hasta que `AN_EN` baja y vuelve a subir. Si la avería ya existe al arrancar, puede hacer varios intentos cortos durante los primeros 200 ms.
- **Lógica:** OR y AND de una puerta (SN74LVC1G32 y 1G08) y un SN74LVC2G17 para las esperas. No depende del programa del ESP32. Sin 3,3 V, queda apagado.
- **Descarga:** 2,2 kΩ en cada tensión y 220 Ω en serie con la descarga del interruptor. Schottky de AVSS a masa.
- Condensadores en valor **efectivo**; en la placa harán falta más nominales.

Disparo con tolerancias de vigilante, resistencias (0,1 %) y 3,3 V (±2 %):

| Tensión | Exceso | Falta | Salida normal del regulador |
|---|---|---|---|
| +2,5 V | 2,70 a 2,77 V | 2,17 a 2,24 V | 2,475 a 2,525 V |
| −2,5 V | −2,62 a −2,80 V | −2,11 a −2,26 V | −2,46 a −2,54 V |

## Resultados

Averías provocadas en marcha con VSYS a 4,4 V. El límite absoluto del ADS1299 es 5,5 V en total, y AVSS entre −3 y +0,2 V.

| Avería | Sin corte | Con corte | Corta en |
|---|---|---|---|
| Regulador negativo en corto | 6,65 V; AVSS −4,15 V | 5,34 V; AVSS −2,84 V | 0,17 ms |
| Igual, tolerancias en contra y vigilante el doble de lento | | 5,47 V; AVSS −2,93 V | 0,26 ms |
| Regulador positivo en corto | 6,57 V | 5,39 V | 0,19 ms |
| Igual, tolerancias en contra y vigilante el doble de lento | | 5,48 V | 0,22 ms |
| Inversor en corto con su entrada | AVSS **+0,32 V** | no pasa de 0 V | 0,13 ms |
| Inversor parado / regulador negativo abierto | queda encendido sin tensión correcta | sin exceso | 3,8 / 2,4 ms |
| Regulador negativo muerto o en corto desde el arranque | | 0 V / 5,33 V | |

- Corriente por el peor electrodo durante la avería, escalada: de unos 99 µA mantenidos a unos 81 µA hasta que se descargan los condensadores. En la v0.2, con U6 en corto, serían 83 µA mantenidos.
- **No salta por error** con 3,15 V, con un salto de 10 mA, al pasar de 3,15 a 4,4 V ni al revés, ni con las tolerancias en contra.
- Margen de los reguladores con 3,15 V e inversor en su peor caso: 0,35 V. El TPS73225 garantiza su precisión con 0,5 V, así que por debajo de unos 3,3 V no está garantizada.
- Con paso de cálculo cuatro veces menor, mismo resultado.

## Lo que no cubre

1. **Dos averías a la vez**, por ejemplo interruptor y regulador en corto. Se puede comprobar el corte en cada encendido.
2. **Un ADS1299 averiado con las tensiones correctas:** siguen siendo unos 74 a 76 µA por el peor electrodo. Eso solo lo limitan las resistencias de los electrodos. **Sigue sin resolver.**
3. La avería de los 3,3 V generales por exceso, y la del 3,0 V digital en corto.
4. El modelo no reproduce la estabilidad real de los reguladores, la temperatura ni la placa. El retardo del vigilante es típico (18 y 29 µs): TI no da máximo.
5. No se ha simulado el 3,0 V digital ni su orden de encendido. El ADS1299 recomienda AVDD − DVDD entre −2,1 y 3,6 V; por eso se propone habilitarlo desde el +2,5 V.
6. Las esperas se acortaron en la simulación (5 y 15 ms). La espera de 40 ms solo se simuló en el caso de poca carga.

## Piezas añadidas

| Pieza | LCSC | Existencias | USD/ud. |
|---|---|---|---|
| TPS73225DBVR (sustituye al TPS79325) | C2758473 | 816 | 1,70 |
| TPS3700DDCR, dos | C33002 | 8 456 | 1,42 |
| TPS22918DBVR | C131941 | 14 560 | 0,35 |
| SN74LVC2G17DBVR | C10429 | 52 619 | 0,23 |

Datos del 29/12/2026 de un buscador, sin confirmar en la cesta. Faltan las puertas 1G32 y 1G08.

**TPS79325 descartado:** su ficha limita el condensador de salida a 10 µF. El TPS73225 admite cualquiera y es la pareja que TI cita para alimentar su placa del ADS1299 a ±2,5 V.

## Repetirla

```powershell
python casos_proteccion.py
python lanza.py 8 neg_corto.cir pos_corto.cir normal.cir
python analiza_proteccion.py neg_corto.txt pos_corto.txt normal.txt
```

Fichas: [TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf), [TPS22918](https://www.ti.com/lit/ds/symlink/tps22918.pdf), [TPS732](https://www.ti.com/lit/ds/symlink/tps732.pdf), [TPS793](https://www.ti.com/lit/ds/symlink/tps793.pdf).
