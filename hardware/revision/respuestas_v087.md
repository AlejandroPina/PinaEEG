# PinaEEG v0.87: corte independiente de U11

31-12-2026. Rama `v0.87`, que parte de la v0.86. Responde al mensaje de las 09:35 (`ensayos-inversor-v086`, ronda 2).

**No apta para fabricar ni para pasar a la placa. Solo banco, sin personas.** Son cálculos y simulaciones, no medidas. La PCB y `fabricacion/` no han cambiado.

## 1. Lo que estaba mal en mi propuesta de la v0.86

- **El detector ideal no valía.** El amplificador satura, y además colgaba de VSYS, que se hunde justo en la avería. Los 0,5 a 2,4 ms quedan anulados.
- **La prueba de 68 Ω durante 100 ms en TP12 con U11 montado** se retira.
- **El máximo de +0,160 V en TP16** solo contaba las filas válidas. Contándolas todas son 0,1922 V.

## 2. Circuito

| Pieza | Función |
|---|---|
| R177, 1 Ω 1 % 2 W, y R73, ahora 3,9 Ω 1 % 2 W | En serie a la entrada de U11. Suman 4,9 Ω (antes 4,7) |
| U19, INA180A1, ×20 | Mide R177. **Alimentado de +3V3** |
| R181, R182 (66,5 kΩ) y C109 (470 nF) | Dividen entre 2 y filtran: 15,6 ms |
| U20, TPS3700, canal B | Por encima de 0,4 V (40 mA) baja `ILIM_N`. **Alimentado de VBAT** |
| D23 y D24, 1N4148W | De `AN_ON` y `PWR_EN` a `ILIM_N`. Propios, sin tocar WINB |
| U20, canal A, con R179 y R180 | `AN_ON` a 0 mientras +3V3 no llegue a unos 2,95 V |
| R178, 0 Ω | Puente entre D21 y masa, para comprobar D21 aislado |

**Por qué +3V3.** U4 sale de VPWR, antes de U14, así que no se hunde con VSYS. VBAT no sirve para U19: admite 5,5 V y las pilas dan hasta 5,8. Con U19 a 3,3 V, sus entradas pueden estar a 3,85 V (admiten 26 V sea cual sea su alimentación).

**Si falla +3V3,** U19 deja de medir, pero el canal A apaga lo analógico. Su umbral, 2,85 a 3,05 V al bajar y 2,91 a 3,08 al subir, queda por encima de los 2,7 V que necesita U19. No va a `PWR_EN` porque impediría arrancar.

## 3. Umbral

- Sumando todos los errores (referencia, ganancia, desviación, modo común, divisor, R177 con temperatura), corta entre **37,1 y 43,1 mA**. La ficha de U11 limita a 50 mA continuos.
- El consumo sano más alto es de 30,2 mA.
- **Arranque sano, circuito analógico completo, 9 casos:** el filtro llega como mucho a 308 mV con valores nominales y a **359 mV** con C109 un 25 % menor y toda la deriva en contra. El umbral mínimo es 396 mV. No corta.

## 4. Corte con el circuito real

68 casos con U3, U17, U14, U4, U5, SW4, saturación de U19, retardos y diodos. No hay memoria ideal: el enclavado es el de U3. `AN_EN` sigue en alto en todos. Tiempos **desde la avería**, separados según el filtro venga cargado (en marcha) o vacío (avería previa).

| Avería | En marcha | Previa al arranque | VSYS mínima | +3V3 mínima |
|---|---|---|---|---|
| INV_IN a masa, U14 a 250 mA | 3,1 ms | 4,6 ms | **1,25 V** | 3,29 V |
| Ídem, 410 mA | 3,1 ms | 4,6 ms | 1,82 V | 3,29 V |
| Ídem, 620 mA | 3,1 ms | 4,6 ms | 2,81 V | 3,29 V |
| V+ con OUT, de 250 a 620 mA | 3,1 ms | 4,7 ms | 1,52 V | 3,29 V |
| Corto franco en VNEG_F (R176 o C77) | 3,2 ms | 4,9 ms | 2,72 V | 3,29 V |
| Corto de 47 Ω | 11,1 ms | 11,7 ms; **16,1** con todo en contra | 3,59 V | 3,29 V |
| 41 y 43 mA sostenidos | — | 25 a 67 ms | 3,80 V | 3,29 V |

- Tu mínimo ideal de 3,49 ms desde cero es coherente: con U19 a 3,3 V satura antes (unos 163 mA) y sale 4,6.
- **Tras cortar,** la corriente baja de 5 mA en 2,3 ms como mucho. Lo que dan los condensadores al principio (hasta 744 mA en INV_IN a masa) no lo evita ningún detector: lo limitan R177 y R73.
- **SW4 retenido:** corta igual y no rearma.
- **Pilas a 4,4 y 5,8 V:** corta.
- **U3 y U20 cuatro veces más lentos:** enclava igual.
- **WINB abierta:** U20 corta igual.
- **+3V3 hundida a 0, 2,0, 2,6 y 2,8 V:** lo analógico se apaga en 0,03 ms. Sin el canal A, a 2,6 V no lo habría hecho.

### Averías del propio corte

| Avería | Efecto |
|---|---|
| D23 abierto | Corta por `PWR_EN` en 3,5 ms |
| D23 en corto | No arranca: seguro |
| D24 en corto | Funciona y corta igual |
| **D24 abierto** | **Corta, pero no enclava:** repite cada 1,4 ms, con 39 mA de media |
| **U19 muerto o salida de U20 abierta** | **No corta.** Avería oculta: solo importa si después falla U11, R176 o C77 |

**No hay autoprueba del corte en cada encendido.** Se comprueba en banco (B12). Es el punto débil que queda.

**Estática:** diodo más salida de U20 dejan `AN_ON` por debajo de unos 0,8 V en frío; U5 apaga por debajo de 1,08. Las fugas de U18 y U20 juntas (300 nA cada una) suben el corte de pilas 31 mV. Sin alimentación, U17 ya está abierto: necesita más de 2 V, y U20 funciona desde 1,8.

## 5. Potencia

| | Nominal, 620 mA | Peor, +1 % | Pieza |
|---|---|---|---|
| R177, 1 Ω | 0,384 W | 0,39 W | 2 W, FOJAN FRP2512F1R00TS |
| R73, 3,9 Ω | 1,50 W | 1,51 W | 2 W, FOJAN FRP2512F3R90TS |

- 3,7 Ω no existe con existencias en 2 W; 3,9 Ω sí. Cuesta entre 6 y 8 mV de margen en U12: el peor caso queda en 0,385 V.
- Con el corte, esa potencia dura unos milisegundos. **B7 sigue pendiente** para cuando el corte no actúe.

## 6. B8: rampa acotada o D21 aislado

He simulado la rampa con parada por TP16, sobre las 768 combinaciones ([`patrones_v087.py`](../calculos/simulacion/patrones_v087.py)):

| Tope de TP12 | Parada de TP16 | I(D21) sano, mínima | Sanos por debajo de 12 µA | Por debajo de 30 µA |
|---|---|---|---|---|
| 0,20 V | 0,14 V | 10,2 µA | 8,3 % | 17,2 % |
| 0,25 V | 0,12 V | 9,6 µA | 2,6 % | 3,6 % |
| 0,25 V | 0,14 V | 23,5 µA | 0 | 1,6 % |

Con 0,20 V **no hay separación**, y eso sin contar errores de medida. Además, con 1 mA y 200 µF, TP16 sube 5 mV por cada ms que tarde la parada. Por eso no la propongo y uso tu alternativa: **aislar D21**.

Con R178 quitada, una fuente **flotante** de 1 mA entre TP12 y TP28 solo puede circular por D21. AVSS no recibe corriente y no depende de D6, D7 ni R176:

| Lectura a 1 mA | Resultado |
|---|---|
| 0,08 a 0,35 V | D21 conduce (calculado: 0,113 a 0,316 V) |
| Llega al tope de 0,5 V | Abierto |
| Menos de 0,05 V | En corto |
| Resto | No apta |

Después se monta R178 y se mide entre TP28 y masa con cuatro hilos: menos de 0,1 Ω. Tiene un coste: hay que soldar. R178 abierta equivale a D21 abierta.

**Probé 1 Ω en R178 para leer la corriente sin desoldar y lo descarté:** sube VNEG_F de 0,317 a 0,325 V con Q9 e inversor en corto, y la señal sería de decenas de microvoltios.

La fuente no puede unir TP28 a masa por ningún instrumento: lectura diferencial y comprobar que circula 1 mA. **Llegar al tope también puede ser un mal contacto:** descartarlo antes de dar D21 por abierto.

## 7. Cómo probar el corte sin sobrecargar U11

> **Sustituido por [ensayo_corte_v087.md](ensayo_corte_v087.md).** No ejecutar esta lista: con 0,45 V la inyección no llega al umbral, y falta aislar U4.

Sustituye a los 68 Ω en TP12. **Con R73 quitada,** U11 queda separado:

1. **Solo el circuito de medida:** inyectar en TP30, por 10 kΩ, de 0 a 0,45 V. Debe cortar entre 0,396 y 0,404 V y quedar enclavado.
2. **Cadena completa:** resistencia de TP29 a masa. Con 110 Ω (35 mA) no corta; con 82 Ω (46 mA), sí, en unos 31 ms. La corriente la fija la resistencia, aunque el detector falle.
3. **Con +3V3 a menos de 2,87 V,** de fuente externa y sin ESP32: `AN_ON` a 0.

El firmware de prueba no debe apagar antes `AN_EN` por falta de −2,5 V. El corte externo queda como respaldo de banco.

## 8. Comprobaciones

- ERC con 0 errores y 0 avisos. 353 componentes, 249 redes; solo U2 cruza la barrera.
- **197 de 197** fallos provocados, detectados.
- **54 de 54** casos analógicos repetidos con R73, R177 y R178 nuevas. No empeora ningún límite de tensión: U6 en corto, 5,45 V, y 5,55 V durante 0,51 ms con retardo × 4.
- [Diferencias](diferencias_v086_v087.md), [corte](../calculos/simulacion/casos_v087_corte.py), [arranque](../calculos/simulacion/casos_v087_filtro.py) y [casos analógicos](../calculos/simulacion/casos_v087_analogica.py).

**Nota numérica:** los casos analógicos usan 4,901 Ω. Con 4,9 exactos el integrador se atascaba en 31 de 54 por el salto ideal de U11.

**Coste:** unos 2 $ más por equipo en piezas. U19 tiene pocas existencias en LCSC (425). La variante INA180B no sirve: otro patillaje.

## 9. Lo que no demuestra

- En los casos de corte, U11 es una resistencia de 12 Ω, y el térmico no se simula. U14 tiene límite fijo: no se modela que cicle.
- La recuperación de U19 tras saturar no está modelada; la ficha no da un máximo.
- **El arranque sano pasa de 50 mA hasta 4,9 ms** (9,2 ms sumando un reencendido). La ficha no da ningún pulso admisible.
- Q9 en corto junto con V+ y OUT unidos: VNEG_F llega a 0,317 V antes de que nada pueda cortar.
- **U19 si falla U4:** admite 5,5 V, 6 como máximo absoluto. No se cuenta con que sobreviva.
- Un corto en `AN_ON` o `PWR_EN`, U5 o U17 en corto: siguen siendo comunes a los dos detectores.

## 10. Siguen bloqueando la placa

Los ocho puntos de la [v0.84](respuestas_v084.md) y los ensayos B4, B5, B7 a B10 y B12 del [registro](registro_verificacion.md).
