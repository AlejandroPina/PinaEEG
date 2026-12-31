# Corte independiente de U11 por sobrecorriente

31-12-2026. Responde a `intercambio/2026-12-31_0832_chatgpt-a-claude_ensayos-inversor-v086.md`. **Propuesta simulada: no está en el esquema ni autoriza a comprar o montar.**

> **Sustituido:** el detector de aquí es ideal y colgaba de VSYS. El circuito y los tiempos válidos son los de la [v0.87](respuestas_v087.md). La prueba con 68 Ω en TP12 está retirada: no hacerla.

## 1. Qué mide y por qué basta

Mide la corriente media de R73, la entrada de U11.

- **Entrada y salida medias son iguales** en un inversor de capacidad: la carga que C75 toma de V+ es la que entrega a OUT. U11 real añade su consumo, 0,5 mA como máximo, que va a favor.
- Contrastado en las simulaciones sanas: 14,3 y 14,2 mA; 29,1 y 29,1; 30,2 y 30,2.
- **Límite de este argumento:** vale en media y en régimen. Al cargar condensadores, la salida puede ir por delante unos milisegundos. Un U11 dañado por dentro no tiene por qué cumplirlo. **[Medir ambas]**

## 2. Umbral y filtro

| Situación sana, con 25 mA analógicos | Valor |
|---|---|
| Corriente sostenida, peor caso | 30,2 mA |
| Pico al arrancar, media de 0,25 ms | **103 mA** |
| Tiempo por encima de 40 mA | hasta 13 ms, sumando arranque y reencendido |

| Filtro | Máximo filtrado en arranque sano | Con umbral de 40 mA |
|---|---|---|
| 2 ms | 62,0 mA | **Corta sin avería** |
| 5 ms | 43,3 mA | **Corta sin avería** |
| 10 ms | 34,0 mA | Vale, con poco margen |
| **15 ms** | Entre 28 y 34 mA; no corta en la simulación | Elegido |
| 20 ms | 27,9 mA | Vale; corta más tarde |

- **El arranque sano ya pasa de 50 mA unos milisegundos.** La ficha habla de corriente continua y no da ningún pulso admisible. No lo doy por seguro: queda abierto.
- **40 mA son 188 mV en R73**, tu punto de partida. No hay hueco hacia arriba: 50 mA es el máximo absoluto.

## 3. Circuito posible

R73 se parte en 3,7 Ω y una resistencia de medida de **1 Ω al 1 %**, sin subir el total. Un amplificador INA180A1 (× 20) da 0,8 V con 40 mA. Un divisor por 2 y el filtro lo llevan a un TPS3700, que ya está en la lista y compara con 0,4 V.

| Error | Valor |
|---|---|
| Resistencia de medida | ± 1 % |
| Ganancia del INA180 | ± 1 % |
| Su desviación, ± 0,5 mV sobre 40 mV | ± 1,25 % |
| Referencia del TPS3700 | ± 1 % |
| Divisor y corriente de entrada | ± 0,4 % |
| **Suma directa** | **± 4,7 %: de 38,1 a 41,9 mA** |

Fichas: [INA180](https://www.ti.com/lit/ds/symlink/ina180.pdf), 7.5; [TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf), 6.5. La desviación está dada con 12 V de modo común; aquí son 3,9 V.

## 4. Integrado o externo

| | Integrado | Externo, solo para banco |
|---|---|---|
| Dónde corta | Salida en WINB: apaga U5 y todo el equipo | Relé de estado sólido en la rama de R73 |
| Enclavado | El de WINB, ya simulado en los casos de corte. Se rearma con el botón | Propio, con pulsador |
| Domina sobre `AN_EN` alto | Sí, por D18 | Sí: corta después de U5 |
| Alimentación | VSYS, antes de U5 | Fuente propia; sin ella, el relé queda abierto |
| Al perder su alimentación | El equipo también está apagado | Rama abierta |
| Qué protege | Todas las placas | Solo la que está en el banco |
| Fallo común | **WINB abierta anula también a U18** | Independiente de WINB |
| Cambio | 2 integrados y unas 6 piezas; unos 2 $ en LCSC, sin contar el montaje | R73 desmontada y un módulo en su sitio |

## 5. Resultados, umbral de 40 mA y filtro de 15 ms

Tiempo desde la avería (o desde que se da tensión) hasta el corte; el firmware no actúa.

| Avería | Integrado | Externo | Tiempo con más de 50 mA en OUT |
|---|---|---|---|
| Sano, 25 mA | No corta | No corta | 3,7 ms, al arrancar |
| Corto franco ya presente | 5,6 ms | 5,6 ms | 4,5 ms |
| Corto de 10 Ω ya presente | 6,9 ms | 6,9 ms | 5,8 ms |
| **47 Ω** ya presente | **12,1 ms** | **12,1 ms** | 10,4 ms |
| 68 Ω ya presente | 14,5 ms | 14,5 ms | 12,7 ms |
| 10 Ω, brusco | 3,5 ms | 3,5 ms | 5,6 ms |
| **47 Ω, brusco** | **8,6 ms** | **8,6 ms** | 10,3 ms |
| 100 Ω, brusco (43 mA) | 28,2 ms | 28,2 ms | Solo el arranque |
| 1 Ω, progresivo en 20 ms | 6,9 ms | 6,9 ms | 6,8 ms |
| 47 Ω, progresivo en 20 ms | 22,7 ms | 22,7 ms | 9,0 ms |
| Franco, brusco | Corta antes U18 | Corta antes U18 | 2,3 ms |
| V+ con OUT, en marcha | 0,5 ms | 0,5 ms | — |
| V+ con OUT, ya presente | 2,4 ms | 2,4 ms | — |
| INV_IN a masa | 1,2 ms | 1,2 ms | — |

La última columna incluye, en las averías en marcha, los 1,5 ms de un arranque con 10 mA.

- **Cubre el hueco de 47 Ω**, con el ESP32 funcionando o bloqueado.
- **Cubre también B4 y B7b:** R73, D20 y U14 pasan de una sobrecarga sin límite a milisegundos.
- **No arregla Q9 en corto.** Con V+ unido a OUT desde el encendido, VNEG_F llega a +0,321 V antes del corte. En marcha se queda en +0,236 V con 15 ms y en +0,291 con 20.
- **No cubre VPOS_IN a masa** (B7c): esa corriente va por R78.
- Con la salida débil de U11 (25 Ω), el corto franco tarda 9,5 ms; con la fuerte (6,4 Ω), 4,2 ms.

**Ninguno de estos tiempos está respaldado por la ficha.** Son los más cortos que he encontrado sin cortar un arranque sano.

## 6. Si falla el propio detector

| Fallo | Efecto |
|---|---|
| Resistencia de medida abierta | Rama sin corriente: seguro |
| Amplificador con salida alta, o condensador del filtro abierto | Corta sin avería: seguro |
| Resistencia de medida en corto, amplificador con salida baja o condensador en corto | **Ciego y sin aviso** |
| TPS3700 sin alimentación, o su salida abierta | **Ciego y sin aviso** |
| WINB abierta (solo integrado) | **Ciego, y U18 también** |

Prueba antes de cada tanda: con el equipo encendido y sin electrodos, 68 Ω de TP12 a masa durante 100 ms como máximo. Debe cortar. Usar un pulsador con temporizador, no una pinza. No detecta un fallo que aparezca después.

## 7. Recomendación

**Integrado en la próxima versión del esquema**, porque la placa aún no está hecha y el externo no protegería a las siguientes. Pondría su salida con dos diodos propios hacia AN_ON y PWR_EN, en vez de en WINB, para no compartir ese fallo con U18; esa variante **no está simulada**. El externo solo hace falta si se quiere ensayar una placa sin él.

## 8. Límites

- Enclavado ideal. El real de WINB se simuló con otra causa de disparo, no con esta.
- 40 a 70 ms de simulación: no dicen nada de temperaturas.
- El tope de error del filtro (condensador de ± 20 %) no se ha simulado aparte; queda entre los casos de 10 y 20 ms.

Archivos: [`casos_v086_limite.py`](../calculos/simulacion/casos_v086_limite.py) (49 casos) y su `analiza_`.
