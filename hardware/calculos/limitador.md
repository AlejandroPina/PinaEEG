# Limitador de corriente con JFET: estudio

**Estado: solo simulado. No está en el esquema.** Busca menos ruido que con 150 kΩ por electrodo sin superar 50 µA si se avería el ADS1299.

```text
electrodo -- 10k -- JFET1 -- 18k -- JFET2 -- ADS1299
             (la puerta de cada JFET va, con 1 Mohm, al otro lado de los 18k)
```

Transistor MMBF4117, con los extremos de su [ficha](https://www.onsemi.com/download/data-sheet/pdf/mmbf4117-d.pdf): IDSS 30 a 90 µA, VGS(off) −0,6 a −1,8 V y gfs 70 a 210 µS. BIAS seguiría con 150 kΩ.

| | 150 kΩ (v0.8) | Limitador |
|---|---|---|
| Ruido, 70 Hz, electrodo + referencia + ADS1299 | 0,61 µV eficaces | 0,33 a 0,38 µV |
| ADS1299 averiado (5,1 V) | 34 µA | 37 µA |
| Además, reguladores y corte averiados (11,6 V) | 78 µA | 39 µA |
| ADS1299 averiado **y** un JFET en corto | no aplica | **164 µA** |

Sin las resistencias de 1 MΩ, un JFET en corto deja solo los 10 kΩ útiles y pasan 445 µA.

**Límites:** modelo ideal, con un 10 % de margen de temperatura supuesto. No incluye fugas, radio, descargas electrostáticas ni medidas reales. Tampoco incluye el ruido lento del JFET, la deriva ni la rectificación de radio, así que el ruido calculado es optimista.

**Avería oculta:** un JFET en corto solo se distingue en un sentido de la corriente y con ±1 V ([`limitador_deteccion.py`](simulacion/limitador_deteccion.py)): 25 a 32 µA frente a 11 a 21 sano. En el otro se confunde (11 a 23). Esa prueba supera 10 µA y no se puede hacer con una persona conectada. Mientras no haya otra forma de detectarlo, no es aceptable.

Repetir: `python limitador.py` en `simulacion`.
