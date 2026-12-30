# PinaEEG v0.81: respuesta al contraste de la v0.8

30-12-2026. Rama `v0.81`. Responde a [`contraste_v08_y_encargo_v081.md`](contraste_v08_y_encargo_v081.md).

**No apta para fabricar ni para pasar todavía a la placa.** Nada está medido. La PCB y `fabricacion/` no se han tocado: siguen en la v0.2.

Clases de prueba usadas abajo:

- **[F]** dato garantizado por ficha.
- **[C]** cálculo con datos de ficha.
- **[S]** simulación con modelos propios, no del fabricante. Sirve para comparar, no como garantía.
- **[H]** hipótesis sin respaldo suficiente.
- **[M]** falta medirlo.

## 1. Resultado

La v0.8 tenía fallos que la invalidan. ChatGPT acertó en los puntos principales y yo no los había visto. Al revisar han salido otros que tampoco estaban en su informe.

| Fallo de la v0.8 | Quién lo encontró | v0.81 |
|---|---|---|
| Se vuelve a encender sola al cambiar o mover una pila, y no arranca si la tensión sube despacio | ChatGPT | Corregido con un pulsador |
| Una sola avería de U4 o de R12 deja hasta 6,55 V **permanentes** en el ESP32 (máximo 3,6 V) | ChatGPT pidió el ensayo; el alcance es mío | **Solo en parte:** se corta en menos de 1,3 ms, pero el ESP32 puede dañarse |
| Corriente al poner las pilas al revés: 45 A en un transistor de 25 A | ChatGPT | Corregido en cálculo |
| U14 en corto: U7 y el permiso de U12 reciben hasta 6,19 V | Claude (los más expuestos no eran los reguladores filtrados) | Reducido; depende de retardos sin máximo de ficha |
| −1 V en una patilla del ESP32 | ChatGPT | Corregido en cálculo |
| R73 y R75, de 0,1 W, soportan 1,8 y 0,39 W en avería | Claude | Corregido: 1 W |
| Una resistencia de electrodo en corto, que nadie detecta, más el ADS1299 averiado: 57 µA | Claude | Corregido: 45 µA, sin añadir ruido |

## 2. Una fila por objeción

| Nº | Objeción | Estado | Prueba | Fuente | Cambio | Riesgo que queda |
|---|---|---|---|---|---|---|
| 1a | Corte a 4,225 V, o 4,117 con la corriente de EN | **Confirmado** | [C] Extremos 4,02 a 4,30 V. El EN del TPS62933F da 0,7 + 1,4 µA típicos, sin máximo útil | TPS62933F p. 6; TPS3700 p. 6 | EN de U4 al aire (lo permite la ficha, p. 20); lo enciende y apaga U17 | 4,12 a 4,34 V, contando fugas de U3, U16 y U17 |
| 1b | No arranca con rampas lentas | **Confirmado** | [S] v0.8: arranca con 5 ms, no con 20, 50 ni 300 | - | SW4 da el impulso | Hay que pulsar siempre |
| 1c | Se rearma con un salto de tensión | **Confirmado y es físicamente posible** | [S] Saltos de 4,0 a 5,5, 5,8 y 6,6 V (no a 5,0), y al quitar y poner una pila en 20 ms. Un contacto con 12 Ω no lo provocó | - | El impulso ya no sale de las pilas | [M] Con pilas y portapilas reales |
| 1d | Celda débil | **Matizado** | [C] Para invertir una celda sin que U3 corte, las otras tres deben superar 1,37 V: raro en NiMH bajo carga, posible con alcalinas nuevas | - | Ninguno | U3 mide el total, no cada pila |
| 2a | Retardos típicos, no garantizados | **Confirmado** | [F] 18 µs y 3,3 µs son típicos y en otras condiciones | TPS3700 p. 7; TPS22810 p. 7 | R147 + C86 filtran U7; R146 limita U12 | Ver 3.2 |
| 2b | Un fallo de la propia protección | **Confirmado** | [S] Sin U3B, VANA queda en 5,76 o 6,56 V | - | Autoprueba en cada encendido (`OVP_TEST`) | Depende del firmware, que no existe |
| 3a | IO6 a −1 V | **Confirmado** | [C] −1,00 V en vacío; unos 7 µA por el diodo interno | ESP32-S3 pp. 64 y 65: mínimo −0,3 V | D16: unos −0,15 V | [M] Fuga de D16: 2 µA serían 0,3 V de error en AVSS |
| 3b | Dividir R118 no basta | **Confirmado** | [C] Baja la corriente, no la tensión | - | 2 × 75 kΩ **y** D16 | - |
| 3c | R10, R115, R117 y R119 averiadas | **Hecho** | [C] R10 en corto llevaba las pilas al ESP32. Las otras quedan por debajo de 3,6 V | ESP32-S3 p. 64 | R10 dividida en dos; 100 nF en cada medida (p. 66) | La lectura de pilas pasa de × 0,32 a × 0,333 |
| 4a | La protección de U4 mira FB | **Confirmado y grave** | [S] Con R12 abierta: 4,35, 5,75 y 6,55 V permanentes con pilas a 4,4, 5,8 y 6,6 V | TPS62933F §9.3.11 | U16 corta U17 si +3V3 pasa de 3,65 a 3,75 V, y queda apagado | **El pico no se evita.** Ver 3.1 |
| 4b | R78, Q7 y Q8 | **Hecho** | [C] R78: 0,185 W con Q7 en corto, 0,136 W con Q8 abierto | - | Ninguno: ya era de 1 W | [M] Temperatura |
| 4c | El ESP32 deja de ejecutar | **Confirmado** | Con el ESP32 parado y `AN_EN` alto, solo actúan U3 y U16 | - | Ninguno | Falta vigilante en el firmware |
| 4d | Corriente por electrodo | **Recalculada** | [C] Ver 3.3 | ADS1299 pp. 6 a 9; IEC 60601-1, tabla 3 | Tres resistencias por electrodo | [M] |
| 4e | Conectores de servicio | **Confirmado** | J4, J5 y J6 (sin montar) unidos a un PC saltan el aislamiento | - | Ninguno | Prohibidos con personas |
| 4f | Aislamiento USB | **Pendiente** | El verificador confirma que solo U2 cruza la barrera | No pude obtener la ficha del ADuM4160 | Ninguno | Comprobar sus máximos |
| 5a | Q6 supera su pulso máximo | **Confirmado; peor de lo dicho** | [S] Hasta 45 A, no 36, con 0,15 Ω y 6,6 V | AO3407A p. 1: 25 A | AO4407A: 60 A en pulso, avalancha 26 A repetitiva | [S] 55 A en el peor caso: margen del 8 % |
| 5b | SW1 en continua | **Pendiente** | [S] Unos 15 A durante microsegundos al encender | La ficha solo da corriente alterna | Ninguno | Preguntar al fabricante o ensayar |
| 5c | Protección mecánica | **Aceptado** | Una instrucción no basta | - | Requisitos de caja: portapilas polarizado y tapa bloqueada con SW1 encendido | Sin diseñar |
| 6a | Mantener 3,85 V, U12 y U14 | **Hecho** | [S] 23 arranques, apagados y averías. Margen mínimo de U12 en régimen: 0,33 V. AVSS no pasa de 0,00 V, salvo con el inversor en corto (+0,35 V, igual que en la v0.8) | TPS723 p. 5 | Ninguno | La avería del inversor sigue abierta |
| 6b | R14: 818,3 frente a 800,6 kHz | **Confirmado** | [C] Con 25,5 kΩ, el cruce 5 × 818 − 4 × 1024 cae a 5 kHz; con 26,1 kΩ, a 93 kHz | TPS62933F p. 20, ec. 2 | R14 = 26,1 kΩ | Con ±10 % de tolerancia [H] hay cruces a 768, 819 y 853 kHz: [M] |
| 6c | Rechazo a 1 kHz en toda la banda | **Confirmado** | [C] El ADS1299 da 96 dB típicos: 930 µV de ruido de U14 quedarían en unos 15 nV aunque U6 y U12 no filtraran nada | ADS1299, tabla de características | Ninguno | 96 dB es típico, no en toda la banda: [M] |
| 6d | C51 | **Confirmado** | [H] 72 a 90 µF efectivos | - | Hueco C103 de 100 µF | [M] Ruido lento |
| 7 | JFET con 18 kΩ | **Confirmado** | [S] 37 a 39 µA sano y 164 a 265 con uno en corto, de 5,1 a 13,2 V | MMBF4117 p. 1 | Ninguno: no está en el esquema | Ver 3.4 |

Las réplicas `replica`, `modelo` y `latch` de ChatGPT dan lo mismo en Windows con el ngspice de KiCad.

## 3. Lo que puede invalidar el diseño

### 3.1 U4 averiado: el ESP32 no está salvado

| Pilas | +3V3 máximo, v0.8 | +3V3 máximo, v0.81 | Tiempo sobre 3,6 V |
|---|---|---|---|
| 4,4 V | 4,35 V, permanente | 4,14 V | 0,26 ms |
| 5,8 V | 5,75 V, permanente | 5,18 V | 0,66 ms |
| 6,6 V | 6,55 V, permanente | 5,75 V | 0,88 ms |

Con retardos dobles, 6,22 V y 1,24 ms. El máximo absoluto del ESP32 es 3,6 V, sin excepción por duración: hay que darlo por destruido. Lo que se gana es que la avería no se mantiene ni alimenta nada después.

Si la avería ya existe al pulsar SW4, mi primera versión reintentaba hasta **61 veces en 9 ms**. Con C96 = 1 nF y C97 = 22 nF son 4 como mucho, el pico no pasa de 3,96 V y acaba apagado.

Esta avería no mete corriente por los electrodos en el cálculo, porque la parte analógica tiene su propio regulador. No se ha estudiado qué hace un ESP32 dañado con sus salidas; U10 las separa del ADS1299.

### 3.2 U14 en corto: depende de retardos sin máximo

| Retardos | Pilas | VANA | Entrada del inversor (máx. 5,8 V) | Entrada de U7 (máx. 6,5 V) |
|---|---|---|---|---|
| Típicos | 5,8 V | 5,36 V | 4,40 V | 4,45 V |
| Típicos | 6,6 V | 5,99 V | 4,66 V | 4,71 V |
| × 2 | 6,6 V | 6,23 V | 5,33 V | 5,38 V |
| × 4 | 6,6 V | 6,41 V | **6,01 V: excede** | 6,07 V |

Con NiMH (5,8 V recién cargadas) aguanta incluso con × 4. Con alcalinas nuevas o litio (6,6 V), no. Hay que medir el retardo real.

### 3.3 Corriente por electrodo

Cuerpo de 0 Ω y resistencias al −1 %. Referencia: 10 µA en uso normal y 50 µA con la primera avería. **No es una declaración de conformidad.**

| Caso | µA |
|---|---|
| Uso normal, con impedancia a 6 nA | menos de 0,01 |
| Una entrada a un extremo y BIAS al contrario | 17 |
| ADS1299 roto en muchas patillas (una avería, con sus consecuencias) | 31 |
| Protector en corto, BIAS al máximo | 10 |
| Firmware que pide 24 µA de impedancia | 17; 29 con varios canales |
| Firmware que pide 6 µA | 7 |
| Regulador U6 en corto **y** ADS1299 roto | 40 |
| Una resistencia en corto sin detectar **y** ADS1299 roto | v0.8: **57**; v0.81: **45** |

- La norma trata una avería que no se detecta como parte del uso normal. Por eso importa la última fila.
- Cambio: 51k + 49,9k + protector + 49,9k, en vez de 75k + protector + 75k. El total (150,8 kΩ) y el ruido son prácticamente los mismos.
- Coste: 12 resistencias más, y el protector ve más resistencia hacia el electrodo. Su fuga máxima de ficha (10 nA) desplazaría la medida 1,5 mV en vez de 1,25.
- El firmware debe bloquear 6 y 24 µA. Si no, se superan los 10 µA de uso normal sin que nada esté roto. No hay barrera física contra esto.
- Los segundos polos de los canales 5 a 8, sin montar, tienen una sola resistencia de 150 kΩ. **No montarlos así para personas.**

### 3.4 JFET: sigue siendo solo un estudio

- **La avería puede quedar oculta.** Con ±1 V, un JFET en corto da entre 25 y 32 µA en un sentido (sano: 11 a 21), pero en el contrario se confunde con uno sano (11 a 23). Hay que probar **los dos sentidos** y con ±1 V: con ±0,3 V los márgenes se solapan o casi.
- Esa prueba supera 10 µA. Vale para el banco, no con una persona conectada.
- Con uno en corto y el ADS1299 averiado: 164 µA o más. Son dos averías, pero la primera no se detecta en uso. **Así no es aceptable.**
- No está simulado: ruido lento del JFET por debajo de 1 Hz, corriente de puerta con la temperatura, deriva ni rectificación de radio. El ruido calculado (0,33 a 0,38 µV frente a 0,61) es por tanto optimista.

## 4. Desacuerdos con ChatGPT

1. **36 A en Q6 se queda corto.** Con 0,15 Ω y 6,6 V salen 45 A.
2. **164 µA del JFET no es un primer fallo.** Son dos averías. La conclusión de no usarlo es correcta, pero porque la primera queda oculta.
3. **No todo salto de tensión rearma la v0.8.** Uno de 4,0 a 5,0 V no lo hace, y el contacto oxidado que ensayé tampoco. Sí lo hace cambiar una pila, y eso basta para rechazarla.
4. **Los puntos más expuestos con U14 en corto son U7 y el permiso de U12.** El inversor y U6 ya tenían filtro. Una segunda protección independiente no hace falta si se confirma el retardo; si no se confirma, sí.
5. **El corte de 4,117 V** usa corrientes típicas. La ficha no permite dar un valor garantizado, así que lo correcto era quitar esa corriente del nudo, no recalcular las resistencias.

## 5. Problemas que introduce la v0.81

- **Un botón más:** encender con SW1 y pulsar ARRANQUE.
- **Microcortes de las pilas:** se apaga con cortes de 0,2 ms o más, igual que la v0.8. Además, con 300 mA ahora se apaga también con 0,1 ms, y la v0.8 aguantaba. Es el precio de evitar los reintentos. Un golpe en el portapilas puede cortar una grabación. [M]
- **U16 y U17 pueden fallar sin que se note.** U17 en corto deja U3 sin efecto sobre U4 y U14. U16 abierto quita la protección de +3V3. Hay que probarlos en fabricación; no hay autoprueba.
- Consumo ya cortado, con SW1 encendido: 126 µA. Hay que apagar SW1 para guardarlo.
- Coste: unos 3 USD más en piezas, estimado.

## 6. Comprobaciones

| Prueba | Resultado |
|---|---|
| ERC de KiCad | 0 errores, 0 avisos |
| `verificar.py` | Correcto: 318 componentes, 230 redes; solo U2 cruza la barrera |
| `pruebas_negativas.py` | 100 de 100 fallos provocados, detectados |
| `casos_v081.py` | 108 simulaciones: arranque, pilas, U14 en corto, U4 averiado, v0.8 frente a v0.81 |
| `casos_v081_analogica.py` | 23 secuencias |
| `casos_pilas_v081.py` | Pilas al revés, AO3407A frente a AO4407A |
| `calculos_v081.py`, `limitador.py`, `limitador_deteccion.py` | Ejecutados |
| Diferencias de redes | [`diferencias_v08_v081.md`](diferencias_v08_v081.md) |

`pruebas_negativas.py` prueba al verificador, no al circuito.

**Sin ejecutar:** modelos oficiales de U3, U14, U16 y U17; temperatura; radio y descargas electrostáticas; efecto de las pistas; fallos internos parciales de cada chip; cualquier medida real. No se ha contrastado el texto vigente de la norma, que es de pago.

Para repetir, desde `hardware`:

```powershell
bash herramientas/construir.sh
python herramientas/pruebas_negativas.py salidas/PinaEEG.net carpeta_temporal
python calculos/calculos_v081.py
```

Las simulaciones se lanzan desde una carpeta temporal con `casos_v081.py`, `ng.py`, `lanza.py` y `analiza_v081.py`.

## 7. Bloqueos antes de la placa

1. **Decidir si se acepta perder el ESP32** cuando falle U4. La alternativa es una limitación activa de +3V3, con más piezas y sus propios fallos.
2. Medir en una placa de pruebas el retardo de U3 y U5, y el de U16 y U17.
3. Decidir qué pilas se permiten. Con alcalinas o litio (hasta 6,6 V) no queda margen en 3.2.
4. Confirmar SW1 en continua.
5. Comprobar los máximos del ADuM4160.
6. Definir portapilas polarizado y tapa con bloqueo.
7. Revisión por un ingeniero humano con experiencia en equipos médicos.

**Condiciones que quedan en el firmware:** autoprueba con `OVP_TEST` antes de cada medida, vigilante, bloqueo de 6 y 24 µA, ventanas de las tres tensiones y factor de pilas × 1/3.
