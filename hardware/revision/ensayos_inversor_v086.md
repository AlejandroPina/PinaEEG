# Ensayos de avería del inversor, v0.86

31-12-2026, segunda versión. Responde a los mensajes de las 07:58 y las 08:32 del buzón. Sustituye a los ensayos B4, B5, B7, B8 y B9 anteriores.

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

**U11 no se monta en ninguna variante.**

| Variante | Q9 | U12 | U14 | Para qué |
|---|---|---|---|---|
| E1 | Sano | Sin montar | Fuente F1 | Primeros pasos y ajuste de la parada |
| E2 | Sano | Montado, EN en alto, OUT en AVSS con 22 µF, 2,2 kΩ y 5 mA | Fuente F1 | B4 y B7a |
| E3 | **Puente** | **Sin montar** | Fuente F1 | Ver que el útil detecta la avería |
| E4, placa completa | Sano | Montado | Real | Corte térmico de U14 y cobre final |

```text
F1 3,96 V ──[K1]──┬── VANA ──[R73 4,7]──┬── INV_IN ──o KX ──[RX]──┬── VNEG ──[Q9]──[R75 4,7]──┬── VNEG_F
límite 0,25/      │                     │                 \      │   puerta de Q9 a masa     ├─ D21  a masa
0,41/0,62 A      C73                   C74              conmutador├─ D20 a masa               ├─ R176 a masa
                  │                     │               único     ├─ C76 a masa               ├─ C77  a masa
                 masa                  masa               /       │                           ├─ D7   a AVSS
F2 −3,75 V ──[12 Ω]──────────────────────────────────o KN ────────┘                           └─ U12 (E2)

KD, cerrado en reposo: VANA, INV_IN y VNEG a masa, cada uno por 47 Ω
```

**Seguridad del mando:**

- **KN y KX son un solo conmutador**, que abre un lado antes de cerrar el otro. Una orden equivocada no puede solaparlos.
- **Un relé de seguridad en reposo** abre K1 y las dos ramas del conmutador y cierra KD. Se suelta por tiempo, temperatura, tensión, falta de alimentación del mando o seta.
- **No se rearma solo.** Para volver a empezar: pulsador, y VANA, INV_IN y VNEG por debajo de 50 mV.
- **Contacto pegado:** antes de cada paso se comprueba la continuidad de los contactos en reposo.

### Resultado simulado

[`casos_v086_util.py`](../calculos/simulacion/casos_v086_util.py): 34 casos, con 14 µF efectivos en AVSS, U12 encendido, resistencia e inductancia parásitas y pasos de 20 ns para los picos. Corrige los 60 µF y la falta de parada de la versión anterior.

**Permitidos por el procedimiento:**

| Caso | R73 | RX | VNEG máx. | VNEG_F máx. |
|---|---|---|---|---|
| RX = 0, puesta antes, 0,25 / 0,41 / 0,62 A, 0 °C | 0,29 / 0,79 / 1,81 W | ~0 | +0,41 V | +0,026 V |
| RX = 1 Ω en caliente, ídem | 0,29 / 0,79 / 1,74 W | 0,06 / 0,17 / 0,37 W | +0,46 V | +0,025 V |
| RX = 4,7 Ω en caliente, 0,41 y 0,62 A | 0,67 W | 0,67 W | +0,34 V | +0,024 V |
| RX = 22 Ω en caliente | 0,09 W | 0,41 W | +0,31 V | +0,024 V |
| E3: Q9 puenteado, sin U12, 0 °C | 1,71 W | 0,36 W | +0,40 V | **+0,322 V** |
| Parada durante la avería | Cae a 0 | Cae a 0 | Vuelve a 0 V | +0,025 V |

**Pulso en RX y KX, con RX = 1 Ω en caliente:**

| | Pico | I²t en 100 µs |
|---|---|---|
| Espera de 1 ms, 10 nH / 100 nH / 1 µH | 6,3 / 6,1 / 5,0 A | 0,165 mA²s |
| Espera de 10 µs | 6,8 A | 0,189 mA²s |
| Sin U12 (E1) | 6,7 A | 0,186 mA²s |
| Tres rebotes | 6,1 A | 0,150 mA²s |

RX y KX se eligen por ese pulso, no por sus vatios continuos: 10 A de pico repetitivo como mínimo, con la ficha delante. En RX son unos 0,19 mJ.

**Solo simulados, prohibidos en banco:** RX = 0 en caliente (36 A), Q9 puenteado con U12 montado, solape de KN y KX, y D20 abierto con el útil encendido (VNEG a +3,96 V).

### La parada no protege a U12

Con Q9 en corto, VNEG_F pasa de 0,25 a 0,30 V en **35 a 51 µs**. Un relé tarda milisegundos. El disparo a +0,25 V solo limita la duración: **lo que protege a U12 es no montarlo si Q9 no está comprobado.**

### Orden

1. Verificación del apartado 5 y contactos en reposo.
2. E1 con RX = 22 Ω y F1 a 0,25 A. Probar la parada. Bajar RX y subir el límite de uno en uno.
3. E3, para ver que se detecta. Después E2, a 0, 25 y 50 °C.
4. Cada paso, hasta que se estabilice la temperatura; 10 minutos como máximo.
5. **Criterio:** VNEG_F < +0,25 V y ninguna pieza en su temperatura de parada. Sin esas temperaturas fijadas con las fichas, no se empieza.
6. Repetir el paso 1.
7. E4. B7b y B7c, también sin U11.

### Diferencias con la avería real

- Un LM2664 averiado puede quedar en una impedancia variable, seguir conmutando o unir otras patillas.
- Su calor aparece en su encapsulado, no en RX.
- U14 real puede dar otra corriente y cicla al calentarse.

## 4. Fugas con piezas sueltas (F)

| | Q9 | U12 |
|---|---|---|
| Montaje | AO3400A solo, puerta y surtidor a 0 V | TPS72325 solo: EN a +2,65 V, OUT a masa por 2,2 kΩ y 22 µF |
| Se aplica | VDS de 0,1, 0,55 y 1,0 V | IN a 0 y +0,1 V; +0,2 V solo si +0,1 sale bien |
| Límites | Tope de 1,1 V y 1 mA | Tope de **+0,25 V** y 1 mA |
| Temperatura | **0**, 25, 55 y 85 °C en la pieza | 0, 25, 55 y 85 °C |

- **La fuente de IN debe absorber corriente:** U12 la entrega. Una fuente que solo empuja dejaría subir la tensión. Comprobarlo antes con 100 kΩ a +1 V.
- Signo único: positiva la corriente que **entra en VNEG_F**.
- Medir el útil vacío a cada temperatura y restarlo.
- **Criterio propio, a cada temperatura:** (Q9 a 0,55 V + incertidumbre) + (U12 a +0,1 V + incertidumbre) < 60 µA. Cada una se toma en su peor caso, y **si sale negativa se cuenta como 0**: no se cancelan.
- 60 µA × 2222 Ω = 0,133 V. Vale con D20 sano. Si D20 abre, VDS llega a unos 4 V y este dato no sirve.
- +0,3 V en IN es máximo absoluto. Con IN positiva, U12 está fuera de regulación: es una avería, no un uso.
- **Una muestra no aprueba un lote.** El número de piezas y cómo se eligen están por fijar. Mientras tanto, es solo un dato.
- Tope o límite alcanzado: **indeterminado**.

## 5. Verificación en la placa (V)

**Candidatos, sin validar.** Sin pilas ni USB, todo descargado, de 15 a 35 °C, después de B1. Dos fuentes que empujen y absorban, limitadas a 1 mA, con medida real de tensión y corriente en cada punto. Las masas se conectan primero y se quitan las últimas.

**Regla general:** esperar a que la corriente cambie menos del 1 % en 1 s (AVSS lleva más de 200 µF) y anotar la tensión alcanzada. **Si una fuente no llega a su consigna, no se sube el límite.**

### Paso 1 (B9): TP12 y TP16 a −0,25 V

Corriente **positiva la que absorbe** la fuente de TP12.

| Lectura | Resultado |
|---|---|
| Menos de 40 µA | **Sospecha** de R176 abierta o mal contacto. Repetir el contacto; no apta mientras siga |
| De 40 a menos de 100 µA | Indeterminado: no apta |
| De 100 a 145 µA | Compatible con R176 sana. Seguir |
| Más de 145 µA | Corto o fuga: no apta |
| Una de las dos no llega a −0,25 V | Corto o indeterminado: no apta |

Predicción, con ± 2 µA de fuga: sana, 110 a 133; abierta, 18 como máximo; fuga de 1 kΩ, 359 a 385. **Con 10 kΩ salen 135 a 158 µA: el paso 1 no certifica que no haya una fuga así.**

### Paso 2 (B8): D21

> **Sustituido en la v0.87.** No ejecutar este paso: TP16 llega a +0,1922 V contando todas las filas, y no a +0,160. D21 se comprueba aislado, quitando R178: [respuestas_v087.md](respuestas_v087.md), apartado 6.

El método anterior imponía +0,18 V en TP16. Tenías razón: D6 y R77 pueden pedir hasta 12,3 mA. Con 1 mA, TP16 no llega a la consigna en el 42 % de las combinaciones. Ahora **TP16 no se impone al medir D21**:

1. **Curva de TP16.** TP12 y TP16 a la misma tensión, de 10 en 10 mV hasta +0,16 V. D7 queda sin tensión, y la corriente de TP16 es solo la de D6, R77, R81 y R82. Parar cuando una fuente llegue a su límite.
2. **Medida.** TP12 a +0,25 V con límite de 1 mA; TP16 suelto, solo con un voltímetro de 10 MΩ o más. Anotar las tensiones reales.
3. **Cálculo.** I(D21) = I(TP12) − V(TP12)/R176 − curva en V(TP16). R176 sale del paso 1. Lo que pasa por D7 es lo que sale por TP16, así que no hace falta conocer ningún diodo.

| I(D21) | Resultado |
|---|---|
| Más de 30 µA | D21 conduce |
| Menos de 12 µA | D21 abierto |
| Entre medias, o V(TP16) fuera de la curva | Indeterminado: **no apta** |

Simulado con D6, D7 y D21 independientes (0,28 a 0,45 V a 0,1 A), 768 combinaciones y errores de medida de 0,3 mV + 0,1 % y 0,2 µA + 0,5 % ([`patrones_v086b.py`](../calculos/simulacion/patrones_v086b.py)):

| Estado | «Conduce» | «Abierto» | Indeterminado |
|---|---|---|---|
| D21 sano | 96,6 % | 0 | 3,4 % |
| D21 abierto | **0** | 87,5 % | 12,5 % |

- I(D21) sana: 47 µA o más. Abierta: 6 µA o menos.
- **TP16 llega a +0,160 V**, a 40 mV del máximo del ADS1299. El tope de la fuente en la curva es de +0,17 V, comprobado antes con una carga.
- Se retira la comparación con un diodo suelto.
- **Si al validar no se separan,** la salida es un punto de prueba propio para D21, por ejemplo un puente en serie. Sería un cambio de esquema: no lo propongo todavía.

**Validación antes de declarar cobertura:** placa sana, R176 retirada, D21 retirado, D6 y D7 cambiados por los de caída más alta y más baja del lote, y 10 kΩ, 1 kΩ, 47 Ω y 0 Ω a masa, a 15, 25 y 35 °C.

**Retorno por R75 y Q9:** con +0,25 V, el diodo de Q9 deja pasar nanoamperios hacia VNEG y D20. Con −0,25 V, Q9 tiene +0,25 V de puerta, bajo su umbral mínimo de 0,65 V. **[Medir]**, levantando R75 en la placa de validación.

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

**Corte independiente.** Hace falta: [comparación y simulación](corte_inversor_v086.md). El firmware queda como respaldo:

1. Si −2,5 V falla, `AN_EN` abajo. **Los 200 ms son un objetivo de firmware, no un tiempo seguro:** la ficha no da ninguno para una sobrecarga parcial.
2. Un solo intento por encendido.
3. Perro guardián activo. **R96 está en serie; es R17 (100 kΩ) la que baja AN_ON** cuando IO17 queda en alta impedancia. Corrige lo que puse antes.

IO17 es entrada sin resistencia interna durante el reinicio y da un nivel bajo de unos 60 µs al encender ([ESP32-S3](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf), tablas 2-1 y 2-2). **[Medir]** AN_ON durante todo el reinicio, también con el perro guardián y al grabar el programa.

Los 10 ms finales de las simulaciones de este apartado son régimen eléctrico, no térmico. Las temperaturas son un cálculo con 210 °C/W.

## 7. Sigue abierto

- Corte independiente de U11: en el esquema desde la [v0.87](respuestas_v087.md), sin medir.
- Duración de sobrecarga que admite U11, también en el arranque sano.
- Temperaturas de parada de R73, D20, RX y U14.
- Validar los umbrales del apartado 5 y fijar el muestreo del 4.
- Detección periódica de Q9 en corto.
