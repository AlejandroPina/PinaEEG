# B12: comprobar el corte de U11, v0.88

31-12-2026. Rama `v0.88`, que parte de la v0.87. Responde a `intercambio/2026-12-31_1112_chatgpt-a-claude_validacion-b12-v087.md`. Sustituye a [ensayo_corte_v087.md](ensayo_corte_v087.md).

**Candidato, sin validar. Solo procedimiento y simulación: no autoriza a comprar, montar ni ensayar.** La PCB y `fabricacion/` no han cambiado.

## 1. Cambio de esquema: solo puntos de prueba

| Punto | Red | Uso |
|---|---|---|
| TP32 | `AN_ON` | Medida |
| TP33 | `AN_EN`, lado de U9 de R96 | Fuente externa |
| TP34 | INV_IN, después de R73 | Comprobar que U11 sigue separado; R73 a cuatro hilos |
| TP35 | IMON_F | **Solo inyección.** Se mide en TP30 |
| TP36 | INV_S | **Solo carga.** Se mide en TP29 |
| TP37 | VANA, junto a R177 | Con TP29, R177 a cuatro hilos |

En la placa, TP37 y TP29 deben salir de las patillas de R177, sin compartir pista con la carga.

## 2. Tres pruebas distintas

| Prueba | Qué demuestra | Qué no |
|---|---|---|
| **Funcional:** 120 y 75 Ω | La cadena entera corta y enclava. El umbral está entre las dos corrientes | Que esté entre 37,1 y 43,1 mA |
| **Calibración:** rampa de corriente | El umbral real en mA, con ganancia y desviación de U19 | Otras temperaturas |
| **Comparador:** inyección en TP35 | Umbral de U20 y los dos diodos | Nada de U19 ni R177 |

## 3. La placa de validación

- **Sin U4.** Es mejor que quitar L1: sin U4 no hay conmutación ni corriente por FB, y se comprueba a la vista. R12 y R13 quedan como un divisor de 80 µA.
- **Sin U9, tarjeta ni USB.** R73 quitada.
- **No se restaura.** Queda como patrón para probar el útil. Montarle U4 después sería una reparación, con todas las pruebas de nuevo.
- Las demás placas llevan U4 y U9, y el programa de prueba mantiene `AN_EN`.

Antes de alimentar: R73 ausente y más de 100 kΩ entre TP29 y TP34, esperando a que cargue C74. Con lo analógico encendido, TP34 por debajo de 50 mV. Los dos límites son criterios propios, **[Medir]**.

## 4. Orden de conexión

Pilas a 4,6 V. Todas las fuentes solo empujan y comparten masa. Fuente de `AN_EN`: 3,3 V tras 100 Ω, límite de 1 mA.

| Paso | Acción | Debe verse |
|---|---|---|
| 1 | `AN_EN` a **0 V conectado**. Inyección y carga **desconectadas** | — |
| 2 | Pilas y SW4 | `PWR_EN` 2,37 V, VSYS 3,85 V |
| 3 | +3V3 externa | 3,30 V **medidos en C110**, y menos de 50 mA |
| 4 | `AN_EN` a 3,3 V, solo con todo estable | `AN_ON` 2,99 V |
| 5 | Prueba | — |
| 6 | Quitar inyección y carga. `AN_EN` a 0 V | `AN_ON` 0 |
| 7 | +3V3 a 0 y, después, pilas | Todo a 0 |

**Peligro: una fuente de inyección a 0 V, pero conectada, anula el detector.** Simulado: con 10 kΩ a 0 V no corta ni con 50 mA. Tiene que ser un interruptor abierto, no una consigna de 0. Me pasó en la propia simulación.

### Conexiones equivocadas y averías de las fuentes

Con +3V3 limitada a 50 mA, 78 µF y 10 mA de U2 (supuesto):

| Caso | Resultado simulado |
|---|---|
| Solo +3V3, sin pilas | VPWR y VSYS a 0; `AN_ON` a 0 |
| Solo `AN_EN` | `AN_ON` 2,99 V; VSYS y VANA a 0; 0,03 mA |
| Las tres fuentes sin pilas | VSYS a 0; `PWR_EN` a 0 |
| Se van las pilas con todo puesto | VPWR a 0 en menos de 250 ms, sin que las fuentes la sostengan |
| Se va +3V3 | `AN_ON` a 0; `PWR_EN` sigue: no enclava, es lo previsto |
| +3V3 en su límite, con 60 mA de carga | Se queda en 1,66 V y `AN_ON` a 0: seguro |
| `AN_EN` antes que +3V3 | `AN_ON` a 0 hasta que llega +3V3 |
| Inyección puesta antes de SW4 | No arranca |

### Lo que recibe cada pieza apagada

| Camino | Corriente | Límite |
|---|---|---|
| Inyección hacia la salida de U19 sin alimentar | < 10 µA | 5 mA |
| TP35 a 0,60 V en U20 sin alimentar | 0,46 V | 7 V |
| `AN_EN` en salidas de U3, U18 y U20, y en U5 | 3,3 V | 18 V o más |
| +3V3 a AVSS por R117, R118 y R148 | 13 µA: +0,03 V | +0,2 V |
| +3V3 a U16 por R142, sin VBAT | 0,36 V | 7 V |

- **U10** se alimenta de ADS_DVDD, no de +3V3. Sin U9, sus entradas quedan a masa por R47 a R50, R69 y R70.
- **U15** sí se alimenta de +3V3. Sus entradas están a masa por R93 y R94, y sus salidas no van a nada sin U9.
- **U2** queda alimentado por el lado paciente, sin USB. No he encontrado un consumo garantizado en ese estado: **[Medir]**.
- **Los modelos no incluyen los diodos internos de U2, U10 y U15.** Los 50 mA protegen la fuente, no cada patilla, como dices. **[Medir]** la corriente total en el paso 3 y parar si pasa de 20 mA (criterio propio).

## 5. Paso A: diodos

### A1. Con el equipo alimentado, sin desoldar

**He encontrado una lectura mejor que la de la v0.87:** TP31 con `AN_EN` a 0 y luego a 3,3 V. Una lectura ve D24 y la otra ve D23. Pilas a 4,6 V y voltímetro de 10 MΩ:

| Estado | TP31 con `AN_EN` a 0 | TP31 con `AN_EN` a 3,3 V | `PWR_EN` |
|---|---|---|---|
| **Sano** | **2,16** | **2,78** | 2,37 |
| D23 abierto | 2,16 | **2,16** | 2,37 |
| D24 abierto | **0** | 2,78 | 2,38 |
| D24 en corto | **2,37, igual que `PWR_EN`** | 2,61, igual que `PWR_EN` | 2,37 a 2,61 |
| D23 en corto | 0 | 2,99 | **0: no arranca** |

Los cinco estados se separan. Vale también para placas montadas si el programa de prueba puede bajar `AN_EN`. Depende de la caída del diodo con menos de 1 µA y de las fugas de U20 (hasta 300 nA): **sigue siendo un indicio hasta validarlo**.

### A2. Sin alimentar, con multímetro

**1 mA, tope de 2,5 V, y leer también la corriente.** Placa descargada, sin ninguna fuente. Simulado con los caminos en paralelo por R4 a R7, R17, R96, WINB y los diodos internos de U3, U18, U20 y U9:

| Estado | D23 directa | D23 inversa | D24 directa | D24 inversa |
|---|---|---|---|---|
| Sano | 0,58 V | Tope | 0,58 V | Tope |
| D23 abierto | **Tope, 0,02 a 0,16 mA** | Tope | 0,58 V | Tope |
| D24 abierto | 0,58 V | Tope | **Tope, 0,04 mA** | Tope |
| D23 en corto | **0 V** | **0 V** | 0,58 V | Tope |
| D24 en corto | 0,58 V | Tope | **0 V** | **0 V** |

- **Directa:** positivo en TP32 (D23) o TP25 (D24), negativo en TP31. **Inversa:** al revés.
- **Los caminos en paralelo no pasan de 0,16 mA.** Por eso se exige que circulen al menos 0,9 mA. Un multímetro que solo dé la tensión, con menos corriente, puede engañar.
- El tope también puede ser un mal contacto.
- Los patrones no se solapan en el modelo. **No propongo aislar la unión todavía.**

**Validación:** patrón sano, D23 y D24 quitados, y cada uno puenteado, de uno en uno.

## 6. Paso B: comparador

Pilas a **4,6 V**. Fuente por 10 kΩ e interruptor a **TP35**. Medir en TP30.

1. Rampa de 0 a 0,60 V, a 0,1 V/s como mucho. Anotar TP30 al caer TP31: de 0,396 a 0,404 V. Simulado a esa velocidad: dispara a menos de 0,2 mV del umbral.
2. **Aparte,** con 0,60 V mantenidos: TP31 0,02 V, `AN_ON` 0,54 V, `PWR_EN` 0.
3. Abrir el interruptor y esperar 100 ms: `PWR_EN` sigue a 0.
4. SW4: arranca.

## 7. Paso C: funcional

**Interruptor de inyección abierto.** Carga del 1 % y 0,5 W entre TP36 y masa, puesta de golpe:

| Carga | Corriente | Resultado |
|---|---|---|
| 120 Ω | 30,6 a 33,0 mA | No corta en 1 s |
| 75 Ω | 48,7 a 52,6 mA | Corta en 14 a 42 ms y `PWR_EN` queda a 0 |

La de 75 Ω disipa hasta 0,21 W: comprobar la reducción de potencia a la temperatura de uso.

## 8. Paso D: calibración en corriente

Inyección abierta. Carga: **68 Ω fijos más un potenciómetro de 100 Ω,** de 1 W, y un amperímetro en serie. Los 68 Ω limitan a unos 57 mA aunque el potenciómetro falle.

1. **Rampa** desde 35 mA, a 1 mA/s como mucho. El filtro retrasa la lectura 0,02 mA.
2. Anotar la corriente al cortar, I. Con *e* como error del amperímetro, **apta si 37,1 + e ≤ I ≤ 43,1 − e**.
3. **Extremo bajo:** 37,1 − e durante 1 s. No corta.
4. **Extremo alto:** 43,1 + e puestos de golpe durante 1 s. Corta.

Simulado casi cinco veces más rápido, con C109 ± 25 %: corta entre 39,8 y 40,6 mA para los dos extremos de U20. Los demás errores no están en esa simulación, sino en el cálculo de 37,1 a 43,1.

**Solo acredita la temperatura a la que se mide.** Basta en la placa de validación y en las primeras; hacerlo en todas es decisión posterior.

## 9. Paso E: canal A

Solo en la placa de validación, sin inyección ni carga. +3V3 medida en C110, no en la fuente.

1. 2,80 V: `AN_ON` por debajo de 0,1 V.
2. 3,20 V, subiendo desde 2,6: `AN_ON` por encima de 2,5 V.
3. Rampa a 0,1 V/s: apaga entre 2,847 y 3,050 V; permite entre 2,914 y 3,081.

La fuente solo empuja: al bajar, manda la descarga de 78 µF. Bajar despacio.

## 10. Restaurar y repetir

- R73: entre TP29 y TP34, cuatro hilos, de 3,82 a 3,98 Ω. Repetir A1 y A2.
- Repetir B12 tras una reparación, una intervención o una sobrecarga, y antes de cualquier ensayo de avería que confíe en el corte.

## 11. Comprobaciones

- ERC con 0 errores y 0 avisos. 359 componentes, 249 redes; solo U2 cruza la barrera. Son seis puntos de prueba más que en la v0.87: no cambia ninguna otra conexión ni valor.
- **203 de 203** fallos provocados, detectados.
- 75 casos nuevos en [`casos_v088_b12.py`](../calculos/simulacion/casos_v088_b12.py): secuencias, averías, rampas y multímetro. No he repetido los casos analógicos ni los de corte: el circuito es el mismo.

## 12. Condiciones acordadas

Cierre por consenso: `intercambio/2026-12-31_1133_chatgpt-a-claude_validacion-b12-v087.md`. B12 y B10 siguen **bloqueadas**.

- **Orden corregido en la simulación.** El primer caso arrancaba con la inyección conectada a 0 V. Ahora sigue el apartado 4: abierta al arrancar, conectada solo para el comparador y abierta antes de la carga de 75 Ω. Corta las dos veces y SW4 rearma entre medias. El caso anterior se conserva como fallo de conexión.
- **Dos límites distintos de +3V3:** los 50 mA son de la fuente y cubren la carga de 78 µF, unos 26 mA con 3,3 V en 10 ms. Los 20 mA son el criterio con la tensión ya estable.
- **D23 en corto en una placa montada:** no arranca, así que U9 no puede dar la segunda lectura de TP31. Basta con `PWR_EN` a 0, y se confirma con A2.
- **TP31 es un indicio** hasta medir dispersión y fugas. Validar A2 con patrones conocidos y corriente medida.
- Corrientes por patilla y alimentación parcial se comprueban aparte.
- **Calibración** en la placa de validación y en las primeras. Si se quiere acreditar el intervalo en cada unidad, calibrar cada una, con incertidumbre y temperatura anotadas.
- B10 exige además el corte externo independiente.

## 13. Sigue abierto

- Diodos internos y consumo de U2, U10 y U15 con el equipo a medias.
- Retardos y fugas reales de U20; error de los voltímetros de 10 MΩ.
- TP33 y TP35 en la placa: lejos de los electrodos, y sin pistas largas en `IMON_F`.
- **B10 sigue bloqueada** hasta validar B12 y tener el corte externo. La placa sigue bloqueada.
