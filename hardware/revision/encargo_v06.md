# Revisión independiente del esquema v0.6 de un EEG de 8 canales

## Tu encargo

Eres ingeniero de hardware con experiencia en EEG, electrónica analógica de bajo ruido y seguridad eléctrica. **Busca errores: no confirmes el diseño.** El autor no puede permitirse repetir la placa y el diseño lo ha hecho otra IA, que ya cometió fallos importantes. No des nada por bueno porque lo afirme este texto.

Reglas:

1. Comprueba las conexiones del anexo B **patilla a patilla con las fichas de los fabricantes**. Empieza por U8, U2, U3, U4, U5, U6, U7, U11, U12, U13, PS1, U14, Q2 a Q6 y los diodos.
2. Para cada fallo da: gravedad (impide fabricar, importante, menor), componente y patilla, por qué falla con cálculo o página de la ficha, y el cambio mínimo.
3. Separa **comprobado en ficha**, **calculado** y **opinión**. Si no puedes abrir una ficha, dilo. No inventes datos ni patillas.
4. No propongas rediseños por preferencia. Solo si lo actual no funciona o no es seguro.
5. Termina con un veredicto: pasar a placa, pasar tras corregir (lista) o rediseñar; y con lo que no has podido comprobar.

## Qué es

- EEG de mesa, código abierto, 8 canales, sin uso médico (neurofeedback e investigación). También potenciales corticales lentos, ERP y EMG.
- Se usará con personas, pero solo después de las pruebas de banco. La venta inicial sería con marcado CE, sin certificación médica.
- No hay placa de esta versión, ni firmware, ni medidas. Todo lo que sigue es cálculo o simulación con un modelo propio.

## Reglas de alimentación, fijadas por el autor

- Se mide siempre con batería (LiPo de 1 celda, con protección y NTC de 10 kΩ).
- **USB de datos (J1):** aislado por U2. No alimenta ni carga el equipo.
- **USB de carga (J7):** otro conector, aislado por PS1. **Con tensión en él, el equipo no puede funcionar.**
- Bloqueo por circuito: U14 (optoacoplador) mira `VBUS_CHG` antes de F2 y baja `PWR_EN`, que apaga U4 (3,3 V). Desde `V_ISO`, Q4 hace lo mismo y Q5 baja `AN_ON`, que apaga U5 (toda la parte analógica).
- La carga sigue aislada porque el bloqueo no desconecta los electrodos.
- Tres zonas: PC (`GND_USB`), cargador (`GND_CHG`) y paciente (`GND`, `GNDA`). `GND` y `GNDA` se unen en NT1.
- **Batería propuesta:** pack LP503759 2P de LiPol, 2400 mAh, con protección, NTC 10 kΩ B3435 y conector JST PHR-3. Se cambia abriendo una tapa. La polaridad del conector no está confirmada por el vendedor.
- **Batería al revés:** Q6 (AO3401A) entre J2 y `VBAT`, R101 en puerta, R102 descarga `VBAT` y D11 protege TS. Simulado: protege si `VBAT` ha bajado de 0,5 V. **No protege** si se conecta al revés con `VBAT` aún cargado. Se confía en que U3 deja de cargar sin NTC; no está confirmado si aun así inyecta la corriente de detección de cortocircuito.

## Alimentación del ADS1299

VSYS -> U5 (interruptor) -> VANA -> U11 (inversor) -> U12 (-2,5 V = AVSS); VANA -> U6 (+2,5 V = AVDD); VANA -> U7 (3,0 V = DVDD y U10).

- Orden por circuito: -2,5 V, luego +2,5 V (permiso con Q2 y Q3) y por último 3,0 V (divisor R87/R88).
- Simulado: margen de U12 de 0,54 V con VSYS de 3,5 V en el peor caso supuesto del inversor. Por debajo de 3,5 V el programa debe parar la medida.
- Punto justo: AVDD baja a -0,29 V al encender; U6 admite -0,3 V.
- Con U6 o U12 en corto, el ADS1299 supera sus límites (unos 6,7 V). Se acepta que se estropee: a la persona la protegen las resistencias.

## Entradas, referencia y BIAS

- En cada electrodo, REF y BIAS: 75 kΩ (1206), protector D1 a D4 y otros 75 kΩ.
- Electrodo activo en INxN; segundo polo en INxP; referencia común por SRB2 a través de U13 (seguidor). El programa invierte el signo.
- Ruido calculado con dos resistencias de 150 kΩ, seguidor y ADC: 0,60 µVrms en 65 Hz. Rechazo de 50 Hz sin BIAS, con electrodos de 5 a 50 kΩ: mediana de 70 dB y 61 dB en el 5 % peor. Simulación del autor.
- BIAS: 150 kΩ en serie, 100 nF y 1 MΩ. Margen de fase calculado: 62° en uso previsto, 30° en casos extremos.

## Corriente por la persona

- Con el ADS1299 averiado (5,6 V entre patillas), 35 µA como máximo por un electrodo; si además hay un regulador en corto, 46 µA. Cuerpo de 0 Ω.
- Con un protector en corto y el ADS1299 averiado, 32 µA.
- Sumando seis electrodos contra seis, 113 y 149 µA.
- Interpretación del autor: la tabla 3 de IEC 60601-1:2005 fija para la corriente auxiliar 10 µA en uso normal y 50 µA con una avería, en continua, medidos entre una conexión y todas las demás juntas (8.7.4.8). Por eso compara 35 y 46 µA con 50. **Comprueba esa lectura y si la edición vigente la cambia.**

## Preguntas concretas

1. ¿El bloqueo de carga cumple su función en todos los casos: arranque, cable flojo, `V_ISO` lenta, batería agotada, los dos USB puestos, y F2, PS1, U14, Q4 o Q5 averiados? ¿Hay algún camino que alimente el equipo mientras carga?
2. ¿Es correcto U2 con su lado paciente a 3,3 V de la batería (VBUS2 y V3P3V2 unidos) y `USB_PIN` con 10 kΩ a 3,3 V y a un GPIO en drenador abierto? ¿Qué pasa con el PC conectado y el equipo apagado, y al revés?
3. ¿Hay corriente que entre por patillas de piezas sin alimentar (U8, U9, U10, U2, U3) al apagar, al bloquear o al encender?
4. ¿U3 está bien configurado para una batería de 2400 mAh con 324 mA de entrada (R3 a R6, EN1, EN2, CE, TS)? ¿Basta PS1 con 4,5 V mínimos de entrada?
5. ¿Los 150 kΩ son una decisión razonable frente a los 2,2 kΩ de OpenBCI Cyton, contando ruido, rechazo de red, corrientes de polarización de U8 y U13 y fugas de D1 a D4 para potenciales lentos?
6. ¿Es estable U13 con R90 y la carga de SRB2? ¿Su conmutación interna puede ensuciar el EEG?
7. ¿El lazo de BIAS es estable con cuerpo, cables y 150 kΩ? ¿Es correcto dejar BIASREF sin conectar con la referencia interna?
8. ¿U11 o U4 pueden dejar mezclas dentro del EEG con el modulador del ADS1299 a 1,024 MHz?
9. ¿Unirías GND y GNDA en un solo plano o en NT1? Indica por dónde vuelve cada corriente.
10. ¿Funciona la protección contra batería al revés (Q6, R101, R102, D11) en todos los casos? Mira U3 sin batería, con el NTC desconectado y con cargador presente. ¿Hay una solución sencilla que proteja también con `VBAT` cargado? ¿Q6 permite recuperar una batería cuyo protector se ha abierto por descarga?
11. U3 permite cargar entre unos 0,5 y 51 °C con este NTC, y la ficha de la batería pide 10 a 45 °C. ¿Es aceptable a 0,14C o hay que cambiar algo?
12. ¿Qué falla para el marcado CE de un equipo no médico con Bluetooth y batería?
13. ¿Qué error grave crees que se nos ha pasado?
