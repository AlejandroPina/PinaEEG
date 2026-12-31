# Ensayos de avería del inversor, v0.86

31-12-2026. Responde a `intercambio/2026-12-31_0758_chatgpt-a-claude_ensayos-inversor-v086.md`. Sustituye a los ensayos B4, B5, B7, B8 y B9 anteriores.

**Solo procedimiento y simulación. No hay útil, placa ni medidas, y este documento no autoriza a comprar, montar ni ensayar.** El esquema del equipo no cambia.

## 1. Lo que estaba mal

| Ensayo | Error |
|---|---|
| B4, B7a | Pedían poner el inversor en corto sin decir cómo. Con U11 montado, unir OUT y V+ puede dañarlo (ficha LM2664, 6.1, nota 3) |
| B5, Q9 | +0,55 V en TP11 polariza D20 en directa y fuerza la salida de U11 |
| B5, U12 | Restar solo R176 no vale. A +0,1 V, D21 y D7 se llevan entre 0,4 y 1245 µA según el diodo y la temperatura; se buscan 2 µA |
| B8 | Un D21 abierto (106 a 745 µA) se confunde con uno sano (179 µA o más). Llegar al límite de la fuente también podía ser un corto |
| B9 | Una R176 abierta (hasta 177 µA, por los diodos) se confunde con una sana (15 a 200 µA) |

Los márgenes de los diodos son hipótesis: 0,28 a 0,45 V a 0,1 A, de 15 a 35 °C ([`patrones_v086.py`](../calculos/simulacion/patrones_v086.py)).

## 2. Tres cosas distintas

| | Qué demuestra | Qué no demuestra |
|---|---|---|
| **E. Emular la avería** (B4, B7) | Que las protecciones aguantan una impedancia conocida entre INV_IN y VNEG | Cómo falla de verdad un LM2664 |
| **F. Medir fugas** (B5) | La fuga de piezas sueltas del mismo lote | La fuga de la pieza montada en cada placa |
| **V. Verificar el equipo** (B1, B8, B9) | Que las piezas montadas están y no están en corto | Que lo seguirán estando después |

## 3. Útil de emulación (E)

Cupón con las piezas reales del circuito. **U11 no se monta.** U14 tampoco en la primera fase: lo sustituye una fuente con límite ajustable.

```text
F1 3,96 V ──[K1]──┬── VANA ──[R73 4,7]──┬── INV_IN ──[KX]──[RX]──┬── VNEG ──[Q9]──[R75 4,7]──┬── VNEG_F
límite 0,25/      │                     │                        │   puerta de Q9 a masa     ├─ D21  a masa
0,41/0,62 A      10u                   C74                       ├─ D20 a masa               ├─ R176 a masa
                  │                     │                        ├─ C76 a masa               ├─ C77  a masa
                 masa                  masa                      │                           ├─ D7   a AVSS
                                                                 │                           └─ U12
F2 −3,75 V ──[RN 12 Ω]──[KN]─────────────────────────────────────┘        AVSS ── R77 2,2k y 22 µF a masa
```

- **KN y KX, con enclavamiento:** nunca cerrados a la vez. KN carga VNEG a −3,75 V, como si U11 funcionara; se abre, y KX conecta la avería.
- **RX:** 0 (solo con KX cerrado antes de dar tensión), 1, 4,7 y 22 Ω. En el paso en caliente, 1 Ω como mínimo: con 0,1 Ω el pico simulado es de unos 50 A, con condensadores ideales. RX, de 5 W.
- **F1 y F2:** limitadas en corriente. F2 a 0,4 A.
- **K1 corta F1** por tiempo, por temperatura o si VNEG_F pasa de +0,25 V, sin depender de una persona.
- **Energía:** registrar tensión y corriente de RX y R73 y calcular la integral. El paso en caliente descarga unos 0,13 mJ desde C74 y C76.
- **Sondas:** 10 MΩ o más en VNEG_F, porque R176 es de 2,2 kΩ.

### Resultado simulado del útil

Límite de 0,62 A salvo que se indique; 5 µA de Q9 y 7 µA hacia VNEG_F ([`casos_v086_util.py`](../calculos/simulacion/casos_v086_util.py), 22 casos).

| Caso | Corriente en RX | RX | R73 | D20 | VNEG máx. | VNEG_F máx. |
|---|---|---|---|---|---|---|
| 0,1 Ω, puesta antes, 0 °C | 620 mA | 0,04 W | 1,81 W | 0,25 W | +0,41 V | +0,026 V |
| 1 Ω, en caliente | 614 mA | 0,38 W | 1,77 W | 0,23 W | +0,41 V | +0,024 V |
| 4,7 Ω, en caliente | 379 mA | 0,67 W | 0,67 W | 0,13 W | +0,35 V | +0,024 V |
| 22 Ω, en caliente | 136 mA | 0,41 W | 0,09 W | 0,04 W | +0,31 V | +0,024 V |
| 0,1 Ω, límite de 0,25 A | 250 mA | 0,01 W | 0,29 W | 0,08 W | +0,64 V | +0,024 V |
| D20 abierto | 0 | 0 | 0 | 0 | **+3,96 V** | +0,024 V |
| Q9 en corto, 0 °C | 620 mA | 0,04 W | 1,81 W | 0,25 W | +0,65 V | **+0,322 V** |

El útil distingue las protecciones sanas de Q9 en corto, y lo peor para R73 y D20 es RX cercana a 0. **Q9 en corto no se ensaya con U12 montado:** supera su límite de +0,3 V.

### Orden

1. Sin alimentar, pasar la verificación del apartado 5 en el cupón.
2. RX = 22 Ω y F1 a 0,25 A. Bajar RX y subir el límite paso a paso, solo si el paso anterior cumple.
3. 0, 25 y 50 °C. Cada paso, hasta que se estabilice la temperatura o salte K1; 10 minutos como máximo.
4. **Criterio:** VNEG_F < +0,25 V, sin que ninguna pieza llegue a su temperatura de parada. Estas temperaturas se fijan antes, con las fichas: sin ellas, no se empieza.
5. Repetir la verificación del apartado 5 al acabar.

Después, en una placa completa **con U11 sin montar** y RX entre sus patillas 5 y 2, se comprueba lo que el cupón no tiene: U14 real, su corte térmico y el cobre final. B7b (INV_IN a masa) y B7c (VPOS_IN a masa) también se hacen sin U11.

### Diferencias con la avería real

- Un LM2664 averiado puede quedarse en una impedancia variable, seguir conmutando o unir otras patillas. RX no lo reproduce.
- Su calor aparece en su propio encapsulado, no en RX.
- U14 real puede dar más o menos de los 620 mA de ficha, y cicla al calentarse.
- **Destruir LM2664 en un útil para ver cómo fallan** sería otro ensayo, con piezas de sacrificio. No lo propongo ahora.

## 4. Fugas con piezas sueltas (F)

| | Q9 | U12 |
|---|---|---|
| Montaje | AO3400A solo, puerta y surtidor a 0 V | TPS72325 solo: EN a +2,65 V, OUT a masa por 2,2 kΩ y 22 µF |
| Se aplica | VDS de 0,1, 0,55 y 1,0 V | IN a 0, +0,1 y +0,2 V |
| Límites | Tope de 1,1 V y 1 mA | Tope de **+0,25 V** y 1 mA |
| Temperatura | 25, 55 y 85 °C en la pieza, estabilizada | 0, 25, 55 y 85 °C |
| Se mide | Corriente de drenador, con el sentido anotado | Corriente que sale de IN, con el sentido anotado |

- Medir antes el útil vacío a cada temperatura y restarlo. Repetir con una resistencia de 100 kΩ conocida.
- **Criterio propio:** Q9 a 0,55 V más U12 a +0,1 V, sumando las incertidumbres, < 60 µA. Con 2222 Ω dan +0,133 V.
- Si el instrumento llega al tope o al límite, el resultado es **indeterminado**, nunca «apto».
- Vale para el lote medido. No sustituye a B1, que mira la pieza montada.

## 5. Verificación en la placa (V)

Sin pilas, sin USB y con todo descargado, de 15 a 35 °C. Dos fuentes con medida de corriente y tensión, limitadas a 1 mA.

**Paso 1: TP12 y TP16 a −0,25 V.** Los diodos quedan en inversa y D7 no tiene tensión: casi todo lo que pasa es por R176.

| Corriente de TP12 | Resultado |
|---|---|
| 100 a 145 µA | R176 presente. Pasar al paso 2 |
| Menos de 40 µA | R176 abierta |
| Más de 145 µA, o límite de 1 mA | Corto o fuga en R176, C77, D21 o U12: no apta |
| 40 a 100 µA | Indeterminado: no apta |

**Paso 2: 1 mA hacia TP12 con tope de +0,25 V, y TP16 a +0,18 V.** Solo si el paso 1 ha salido bien.

| Tensión de TP12 | Resultado |
|---|---|
| 0,10 a 0,20 V, con 1 mA | D21 conduce |
| Menos de 0,10 V | Corto o fuga: no apta |
| Más de 0,20 V, o tope alcanzado | **Indeterminado.** Puede ser D21 abierto o un diodo de caída alta |

El caso indeterminado se compara con un D21 del mismo carrete medido suelto a la misma temperatura. Si tampoco se separa, la placa no se acepta.

**Predicción, a falta de validar:**

| Estado | Paso 1 | Paso 2 |
|---|---|---|
| Sano | 105 a 138 µA | 0,11 a 0,25 V |
| R176 abierta | 0 a 23 µA | No se hace |
| D21 abierto | 105 a 122 µA | Tope |
| Fuga de 10 kΩ | 130 a 163 µA: **no siempre se ve** | Igual que sano |
| Fuga de 1 kΩ | 355 a 388 µA | No se hace |
| Corto parcial de 47 Ω | Límite de 1 mA | No se hace |
| Corto | Límite de 1 mA | No se hace |

**Validación antes de declarar cobertura:** probar los dos pasos con una placa sana, R176 retirada, D21 retirado, y 10 kΩ, 1 kΩ, 47 Ω y 0 Ω a masa, a 15, 25 y 35 °C. Los umbrales se ajustan con eso.

**Retorno por R75 y Q9:** en el paso 2, el diodo de Q9 queda en directa hacia VNEG y D20. Con 0,25 V repartidos, un diodo de silicio deja pasar nanoamperios. En el paso 1, Q9 tiene +0,25 V de puerta, por debajo de su umbral mínimo de 0,65 V. En ambos casos **[Medir]**, levantando R75 en la placa de validación. Con Q9 en corto sí habría camino por D20: por eso B1 va primero.

**Límites aplicados:** TP16 a +0,18 V, por debajo de los +0,2 V del ADS1299; TP12 a +0,25 V, por debajo de los +0,3 V de U12. Queda poco margen: usar fuentes con tope comprobado y conectar primero las masas.

## 6. R176 o C77 en corto

**No es un fallo tolerado sin firmware.** Simulado con el circuito completo y el firmware parado ([`casos_v086_corto.py`](../calculos/simulacion/casos_v086_corto.py), 13 casos). VNEG_F queda en 0 V y U11 carga contra R75 y Q9.

| Caso | Salida de U11 | U11 | Unión a 50 °C | R75 | ¿Se corta solo? |
|---|---|---|---|---|---|
| Corto ya presente al encender, U11 fuerte (6,4 Ω) | **247 mA** | 0,32 W | 117 °C | 0,30 W | **No** |
| Ídem, U11 típico (12 Ω) | **166 mA** | 0,30 W | 112 °C | 0,15 W | **No** |
| Ídem, U11 débil (25 Ω) | **93 mA** | 0,21 W | 93 °C | 0,04 W | **No** |
| Corto brusco en marcha, 6 combinaciones | Pico de 0,6 a 0,7 A | — | — | — | En la simulación, sí, por U18 |
| Corto parcial de 10 Ω | **126 mA** | 0,17 W | 86 °C | 0,08 W | **No** |
| Corto parcial de 47 Ω | **66 mA** | 0,05 W | 61 °C | 0,02 W | **No**, y −2,5 V sigue en −2,47 V |
| Fuga de 100 Ω | 43 mA | 0,02 W | 55 °C | 0,01 W | No; funciona |

- **La ficha limita V+ y OUT a 50 mA continuos y el corto de OUT a masa a 1 s.** Aquí OUT no está a 0 V, pero la corriente supera los 50 mA en todos los cortos francos. La potencia de R75 no es el criterio, como dices.
- **El corte por U18 no cuenta como protección.** Depende de que AVDD suba un instante a 2,75–2,81 V, muy cerca del umbral. Un corto lento o ya presente no lo provoca.
- **Los electrodos:** en el corto franco, +2,5 V y −2,5 V quedan apagados. AVSS no pasa de +0,02 V si el corto ya estaba.
- **Daño secundario:** si U11 acaba uniendo V+ y OUT, se entra en el caso de B4. Q9 sano lo cubre; Q9 en corto, no. No está demostrado que U11 falle así.
- **Hueco:** un corto parcial de unos 47 Ω que aparezca en marcha supera los 50 mA y no se nota en −2,5 V. El paso 1 lo encuentra solo con el equipo apagado.

**Condiciones nuevas para el firmware**, añadidas a [README](../README.md):

1. Si −2,5 V falla en el arranque o durante la medida, `AN_EN` abajo en menos de 200 ms. Deja margen frente al segundo de la ficha.
2. Un solo intento por encendido.
3. Perro guardián activo: con el ESP32 en reinicio, R96 apaga lo analógico.

Un ESP32 bloqueado con `AN_EN` en alto y sin perro guardián deja a U11 sobrecargado sin límite de tiempo. **Queda abierto.** La salida sería un corte por hardware si VNEG_F no baja de unos −2 V a los pocos milisegundos; tampoco vería el caso de 47 Ω. No lo añado sin tu decisión.

## 7. Sigue abierto

- Temperaturas de parada de R73, D20, RX y U14.
- Validar todos los umbrales del apartado 5.
- Detección periódica de Q9 en corto.
- Corte de U11 sobrecargado con el firmware parado.
