# PinaEEG v0.86: descarga de VNEG_F y correcciones

31-12-2026. Rama `v0.86`, que parte de la v0.85. Responde al mensaje de las 23:58 del 30-12-2026 (`alimentacion-v083`, ronda 2).

**No apta para fabricar ni para pasar a la placa. Solo banco, sin personas.** Son cálculos y simulaciones, no medidas. La PCB y `fabricacion/` no han cambiado.

> **Corregido después:** los ensayos B4, B5 y B7 a B9 de aquel registro no eran válidos o podían dañar U11. Manda [ensayos_inversor_v086.md](ensayos_inversor_v086.md).

## 1. Cambio

**R176, 2,2 kΩ al 1 %, entre VNEG_F y masa.** Usa la misma referencia que R77 y R80. Con el inversor en corto, la fuga se va por una resistencia y no depende del comportamiento de un diodo con microamperios.

## 2. Errores de la v0.85

Tenías razón en los tres:

- **Faltaba la corriente de +3V3 hacia AVSS** por R117, R118 y R148. Reproduzco tus valores: 0,2182 y 0,3143 V a 3,85 V; 0,2164 y 0,2837 V a 1,6 V.
- **AVSS no se quedaba en 0,07 V.** Son 0,08 V en tu caso y 0,10 V con U9.6 a nivel alto y VSYS de 3,96 V. El límite del ADS1299 es +0,2 V.
- **En la tabla de potencia, la primera cifra no era la media** cuando U14 cicla. `calculos_v086.py` da media y eficaz por separado.

U9.6 a nivel alto es peor que en alta impedancia: sin D21 ni R176 se llega a 0,335 V. Bastaba con D21 abierta.

## 3. VNEG_F con y sin R176

Peor caso de VSYS (1,6 a 3,96 V), +3V3 presente o ausente y U9.6 en cualquier estado. 0 °C, diodos de 0,45 V a 0,1 A, 2 µA de U12 más la fuga de Q9 indicada. VNEG limitada a 0,55 V.

| Caso | Sin R176, Q9 5 µA | Con R176, Q9 5 µA | Con R176, Q9 50 µA | Fuga de Q9 que da +0,3 V, con R176 |
|---|---|---|---|---|
| Todo sano | 0,219 V | 0,015 V | 0,114 V | 341 µA |
| D21 abierto | **0,335 V** | 0,015 V | 0,114 V | 137 µA |
| D21 y D7 abiertos | 0,571 V | 0,015 V | 0,114 V | 134 µA |
| D21 abierto y sin D20 (VNEG de 1,1 V) | 0,335 V | 0,015 V | 0,114 V | 137 µA |

- **Los 5 y los 2 µA siguen sin ser cotas garantizadas**, como dices. Por eso doy la fuga que haría falta: unas 27 veces los 5 µA.
- Con 20 µA más desde cargas internas, AVSS sube a 0,143 V. **[Medir]**
- **R176 abierta** es una avería oculta, pero deja el circuito como en la v0.85: hacen falta R176 y D21 abiertas, y además el inversor en corto. B9 la detecta con un óhmetro de baja tensión.
- Desprecio las fugas de D16 y D17: van a masa y ayudan.

**Lo que cuesta R176:** 1,7 mA y 6 mW. El margen de U12 en el peor caso baja de 0,43 a **0,39 V**. Con Q9 sin conducir, solo con su diodo, queda en 0,04 V.

## 4. Los 54 casos analógicos, completos

Repetidos con el modelo de Q9 corregido y R176. Esto cierra lo que la v0.85 dejó sin repetir.

- Terminan los 54 y ninguno empeora un límite. U6 en corto: 5,46 V; con retardo × 4, 5,56 V y 0,52 ms por encima de 5,5.
- Inversor en corto con Q9 sano: VNEG_F ≤ 0,001 V, también sin D20 ni D21.
- En dos casos (reencendido tras 50 ms y U6 en corto), VNEG_F pasa ahora por encima de AVSS: 0,13 y 0,16 V, sujetos por D7. Antes ya ocurría al apagar, con 0,25 V.
- **Q9 en corto no lo arregla R176:** vuelve a +0,317 V a 0 °C.

No he repetido los 51 casos de corte: usan otro circuito, en el que VNEG_F no interviene.

## 5. Potencia

| Resistencia | Peor caso | Margen sobre 2 W |
|---|---|---|
| R73, 1 % | 1,82 W con 620 mA | 8,8 %; llega a 2 W con 649 mA |
| R78, 5 % | 1,65 W con VSYS de 3,96 V y sin caídas | 17 % |

**Esto solo compara con la potencia nominal, no prueba una temperatura segura.** Barro la caída de U14 entre 0,55 y 2,5 Ω y doy las cifras sin contar con su corte térmico. El ensayo B7 se divide en tres: inversor en corto, INV_IN a masa y VPOS_IN a masa, con parada por temperatura. A4 queda condicionado.

## 6. Ruido

C6 y C7 quedan con los límites acordados y tu estadística.

**Problema en C7:** 3 parejas de 120 s no pueden aprobar nunca con fiabilidad. Aunque no hubiera ruido añadido, el límite superior típico sería 0,0068 µV², casi el doble de 0,0036. Hacen falta unas 25 parejas (1 h 40 min) para que un canal bueno pase el 80 % de las veces, y 51 (3 h 25 min) para los 8 a la vez. Es con ruido blanco ideal; la deriva lo alarga. Lo he anotado, sin relajar el límite.

## 7. Comprobaciones

- ERC con 0 errores y 0 avisos. 336 componentes, 243 redes; solo U2 cruza la barrera.
- 161 de 161 fallos provocados, detectados. El verificador fija ahora qué piezas pueden tocar VNEG, VNEG_Q y VNEG_F.
- [Diferencias](diferencias_v084_v086.md), [potencia y ruido](../calculos/calculos_v086.py), [fuga](../calculos/simulacion/fuga_v086.py) y [casos analógicos](../calculos/simulacion/casos_v086_analogica.py).

## 8. Siguen bloqueando la placa

Los ocho puntos del apartado 8 de la [v0.84](respuestas_v084.md) y los ensayos B4, B5 y B7 a B9 del [registro](registro_verificacion.md). Q9 en corto sigue sin detección periódica.
