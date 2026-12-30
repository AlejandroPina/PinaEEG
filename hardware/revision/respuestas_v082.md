# PinaEEG v0.82: respuesta a la revisión de la v0.81

30-12-2026. Rama `v0.82`, que parte de la v0.81. Responde a `intercambio/2026-12-30_2029_chatgpt-a-claude_revision-v081.md`.

**No apta para fabricar ni para pasar a la placa.** Todo son cálculos y simulaciones con modelos propios. La PCB y `fabricacion/` no han cambiado. Lo que no se menciona aquí sigue como en [`respuestas_v081.md`](respuestas_v081.md).

**Decisiones del jefe:** se acepta perder el ESP32 si falla su regulador, solo en el prototipo de banco. Uso previsto: cuatro AA NiMH de cualquier marca, cargadas fuera.

## 1. Resultado de cada objeción

| Punto | Estado | Cambio en la v0.82 |
|---|---|---|
| 1. U4 y daños secundarios | **Confirmado:** U10 no es la única vía | Ninguno en el circuito; vías enumeradas en 2 |
| 2a. R146 no protege NEG_EN | **Confirmado, error mío.** La ficha del TPS723 da 2 µA como máximo: 0,09 V en 47 kΩ | R150, de 100 kΩ, a masa |
| 2b. ×4 no acota los retardos | **Confirmado** | C74 y C86 pasan a 22 µF. Ver 3 |
| 3. Cinco reintentos | **Confirmado.** Mi «4 como mucho» era falso: solo había probado hasta 0,4 A | C97 = 10 nF |
| 4a. U6 en corto y daño del ADS1299 | **Confirmado y más grave de lo que publiqué:** es una sola avería inicial, no dos | Vigilante U18 |
| 4b. Puente de dos resistencias | **Confirmado:** 81 µA | Requisito de placa y de fábrica |
| 5. U16 y U17 averiados sin saberse | **Confirmado** | Prueba de banco definida; tolerancia estudiada en 5 |
| 6. ADuM4160 | **Cerrado con tu dato** (Rev. E, tabla 7: 6,5 V). No he podido leer la ficha yo | Ninguno |
| Salto de 4,0 a 5,0 V en la v0.8 | **Aceptado:** depende de la historia. Con tu caso rearma. La v0.82 no lo hace | - |

No hay ningún desacuerdo con tus resultados numéricos. En el divisor de NEG_EN me aparto de tu propuesta: con 47k/47k el pin queda en 1,87 V con VANA a 3,85 y 2 µA, y necesita 1,5. Con 47k/100k queda entre 2,46 y 2,64 V, y a 6,6 V no pasa de 4,52 (máximo 5,5; recomendado 5).

## 2. U4 averiado con el ESP32 parado

Tensión de +3V3: 5,18 V con 5,8 V de pilas, y 5,75 V con 6,6 V. Patillas del ESP32 llevadas a esa tensión:

| Vía | En alto | En bajo | Abierta |
|---|---|---|---|
| `AN_EN` (R96) | 5,2 V en el EN de U5, que admite 20. Lo analógico queda encendido; U3 y U18 siguen pudiendo cortar | Lo analógico se apaga | R17 lo apaga |
| `OVP_TEST` | OVP a 0,75 V: lo analógico se apaga | Sin efecto | Sin efecto; la autoprueba falla |
| Medidas por R115, R117 y R119 | Hasta 32 µA hacia +2,5 V y 55 µA hacia −2,5 V: no mueven los reguladores | Igual o menos | Sin efecto |
| Señales hacia U10 | U10 admite 6,5 V | Sin efecto | Resistencias a masa |
| U15 y U2, alimentados por +3V3 | Admiten 6,5 V | - | - |
| microSD | Admite 3,6 V: hay que darla por perdida | - | - |

- **Conclusión:** con 5,8 V ningún chip entre el ESP32 y el ADS1299 pasa de su máximo, así que el cálculo no predice que la avería cruce. No está demostrado.
- Con 6,6 V y retardos dobles se llega a 6,22 V, muy cerca de los 6,5.
- Un ESP32 averiado puede dejar mandada una corriente de impedancia de 24 µA. Son 17 a 29 µA por electrodo: menos de 50, pero más de 10. El corte de +3V3 no apaga eso por sí solo; lo apaga U17 al quitar VPWR.

## 3. U14 en corto: ya no depende de un retardo con NiMH

Entrada del inversor (máximo 5,8 V):

| Retardos | v0.81, 5,8 V | v0.82, 5,8 V | v0.81, 6,6 V | v0.82, 6,6 V |
|---|---|---|---|---|
| Típicos | 4,40 | 4,17 | 4,66 | 4,33 |
| × 4 | 5,35 | 5,02 | **6,01** | 5,54 |
| × 6 | 5,54 | 5,30 | **6,28** | **5,94** |
| × 12 | 5,66 | 5,60 | **6,46** | **6,37** |

- Con pilas a 5,8 V o menos, el inversor no puede pasar de su máximo aunque U3 no corte nunca, porque no hay más tensión disponible. U6 (6,0 V) y U7 (6,5 V) tampoco. NEG_EN queda en 4,0 V.
- Pilas alcalinas a 6,6 V: aguanta hasta × 4 y falla con × 6. Es mal uso con una avería a la vez.
- **Sin justificar:** 5,8 V supone 1,45 V por pila. Recién cargadas y en vacío pueden dar algo más. Hay que medirlo con varias marcas.
- **Opinión:** no añadiría una inhibición por sobretensión de pilas. Sin avería, 6,6 V no superan ningún máximo. Con avería, hacen falta además retardos de más de × 4. Una cuarta protección tendría su propio fallo oculto. Si la mides necesaria, la acepto.

## 4. U6 o U12 en corto

El ADS1299 admite 5,5 V entre AVDD y AVSS.

| Avería | Sin U18 | Con U18 |
|---|---|---|
| U6 en corto | 6,22 V, permanente | Un pulso de 5,61 V (0,8 ms por encima de 5,5) y **apagado enclavado** |
| U12 en corto | 6,10 V, permanente | 5,47 V, repitiendo cortes |
| Lo mismo con el retardo de U18 × 4 | - | 5,69 V (1,1 ms) y 5,51 V |

- U18 es otro TPS3700. Corta si +2,5 V pasa de 2,67 a 2,74 V, o si −2,5 V baja de −2,69 a −2,94 V.
- La salida de +2,5 V apaga todo a través de D18 y D19. La de −2,5 V solo apaga lo analógico: el TPS3700 la pone a cero mientras arranca y, si apagara todo, el equipo no encendería.
- **No salva con seguridad el ADS1299** cuando falla U6. Lo que evita es que la tensión se mantenga.
- Un exceso breve de +2,5 V (más de 0,12 V) apagaría el equipo. Hay que medirlo al arrancar. [Pendiente]

**Corriente por un electrodo.** Vías de vuelta: 8 activos, 2 segundos polos, BIAS y REF. Son 11 además del propio; REF solo cuenta si también se rompe U13.

| Caso | Sin puente | Con una resistencia puenteada | Con dos |
|---|---|---|---|
| ADS1299 roto | 31 µA | 45 | **81** |
| ADS1299 roto y una patilla a DVDD | 34 | 49,9 | **89** |
| U6 o U12 en corto, sin U18 | 40 | **58** | **103** |
| U6 o U12 en corto, con U18, antes del corte | 34 | 49 | **87** |

- 49,9 µA no es margen. Solo se cumple con todo el cuerpo a 0 Ω y resistencias al −1 %; medir.
- **Requisito de placa:** la primera y la tercera resistencia de cada electrodo, separadas, para que una sola gota de estaño no pueda saltar dos.
- **Requisito de fábrica:** medir 150,8 kΩ ±1 % en cada electrodo, una por una.
- Segundos polos 5 a 8: siguen con una sola resistencia. No montarlos para personas.

## 5. Protecciones averiadas sin que se note

| Protección muerta | Qué pasa después | Qué lo detecta |
|---|---|---|
| U16 no corta | Si falla U4: 5,73 V permanentes en +3V3. Se pierde el ESP32; el límite de electrodos no depende de U16 | Banco |
| U17 no abre | Si falla U4, igual. Si se agotan las pilas, el equipo sigue encendido y puede dañarlas. U3 y U18 siguen cortando lo analógico | Banco; el usuario nota que no se apaga |
| U3, canal de exceso | Si falla U14: VANA a la tensión de pilas | Autoprueba en cada encendido |
| U18 | Si falla U6 o U12: 40 µA por electrodo; 58 si además hay una resistencia puenteada | Banco |
| C97 en corto | Mientras se mantiene pulsado SW4 no hay corte. Con U4 averiado, reintenta sin parar. Al soltar, corta | Banco |

**Prueba de banco, antes de conectar nada a +3V3:** alimentación limitada a 100 mA.

1. Inyectar 0,45 V en OV3 por 1 kΩ. VPWR debe caer y seguir a cero al retirarlo.
2. Con R142 separada de las cargas, subir despacio su extremo de +3V3: corte entre 3,65 y 3,75 V. Detecta R142 abierta.
3. Igual en PWIN y NWIN. PWIN debe apagar todo; NWIN, solo lo analógico.
4. Bajar las pilas de 5 a 4 V: apagado sin reencendido al volver a 5,8 V.

Las pruebas 1 a 4 detectan defectos de fábrica, no fallos posteriores. **Propuesta:** aceptarlo en el prototipo y decidir una prueba periódica antes de una versión para personas.

## 6. Reintentos y arranque

Peor caso, SW4 siempre pulsado y avería previa:

| Pilas, carga | v0.81 | v0.82 |
|---|---|---|
| 6,6 V, 1 A | 6 encendidos | 4 |
| 5,8 V, 1 A | 4 | 2 |
| 5,8 V, 0,4 A | 3 | 2 |
| Rebotes del botón, 6,6 V y 1 A | 7 | 5 |

Todos acaban apagados. Arranca de 4,35 a 5,8 V, con rampas de 10 µs y 300 ms y con retardos × 4. SW4 pegado no provoca reencendido tras el corte.

## 7. Comprobaciones

- ERC: 0 errores y 0 avisos. Verificador: 328 componentes, 233 redes; solo U2 cruza la barrera. Fallos provocados: 121 de 121 detectados.
- `casos_v082.py`: 83 simulaciones. `casos_v082_analogica.py`: 35, con la primera versión de U18; al enclavarla repetí los 7 casos afectados o de referencia, no los 35.
- AVSS no pasa de 0,00 V al arrancar, apagar ni reencender. Con el inversor en corto sube a 0,35 V, como antes: **avería abierta**.
- Corte de pilas: D19 añade menos de 0,03 V con la fuga supuesta.
- [Diferencias de conexiones](diferencias_v081_v082.md) y [cálculos](../calculos/calculos_v082.py).

## 8. Siguen bloqueando la placa

1. Medir los retardos de U3, U5, U16, U17 y U18.
2. Tensión real de NiMH recién cargadas.
3. SW1 en corriente continua.
4. Inversor en corto: AVSS a +0,35 V; el ADS1299 admite +0,2.
5. Portapilas polarizado, tapa con bloqueo y aviso de NiMH.
6. Revisión por un ingeniero con experiencia en equipos médicos.
