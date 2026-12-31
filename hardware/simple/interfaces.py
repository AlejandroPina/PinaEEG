"""PinaEEG Simple. Estimaciones de diseño, sin medidas. Python 3."""
from math import sqrt

k = 1.380649e-23
bandwidth = 70 - 1
for temperature in (0, 25, 50):
    kelvin = temperature + 273.15
    for resistance in (100000, 150000, 204000):
        noise = 1e6 * sqrt(4*k*kelvin*bandwidth*2*resistance)
        print(temperature, resistance, "ruido par uV RMS", round(noise, 4))
print("R por rama para 0.5 uV sin ADC", (0.5e-6)**2/(8*k*298.15*bandwidth))
for n in (1, 2, 3):
    rmin = n * 68000 * 0.999
    print(n, "tramos, uA a 6.4 V con retorno ideal", round(6.4e6/rmin, 3))
for high in (1, 6):
    low = 13 - high
    total = 6.4e6 / (204000 * .999 * (1/high + 1/low))
    print(high, low, "corriente total uA", round(total, 3))
for avg_ma in (60, 120, 200):
    # Corriente media digital completa, incluida radio, USB local y tarjeta.
    watts = 3.3*avg_ma/1000/.85 + 5*.010/.70
    print(avg_ma, "mA digitales, horas", round(4*1.2*2*.8/watts, 2))
for effective_uf in (47, 82, 100):
    print(effective_uf, "uF, caida mV", round(1000*.4*10/effective_uf, 2))
print("Transferencia SPI us por trama", (3+8*3)*8/2)
