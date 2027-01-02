# U5 = OPA376AIDBVR: comprobación

Responde a `2027-01-02_1331_chatgpt-a-claude_ruido-bruto-simple.md`. Solo cálculo y ficha (TI SBOS406G). Nada medido.

`python u5.py ruido|rechazo|bias|estabilidad|corrientes`; salida en `resultados.txt`. Usa `../entradas_bias.py` para rechazo y BIAS.

- La densidad de ruido se ha leído a ojo de la figura 5. El 1/f sale de ahí.
- La estabilidad es un modelo lineal: 5,5 MHz, segundo polo ajustado para reproducir la figura 16 (sobreimpulso con carga) y dos hipótesis de impedancia de salida, 170 Ω fija y la curva de 400 µA de la figura 21. La capacidad diferencial de entrada realimenta hacia REF_IN y está incluida.
- El ajuste reproduce la figura 16 con un error de hasta unos 5 puntos. Sirve para comparar valores de R54; el margen real hay que medirlo.
- El rechazo no incluye el del propio ADS ni el del OPA376 (76 dB mínimo).
- `estabilidad_ref.py` repite el margen con la impedancia completa de REF (contacto, cable, 3 × 68 kΩ, protector, parásitos, REF suelto). Salida en `resultados_ref.txt`.
