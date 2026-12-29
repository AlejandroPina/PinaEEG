# Solicitud de presupuesto para la revisión

**Asunto:** Presupuesto para revisar una placa de EEG de 8 canales antes de fabricarla

Hola:

Busco a una persona con experiencia en electrónica de EEG, biopotenciales o equipos médicos para revisar el diseño de una placa **antes de fabricar el primer prototipo**.

**El equipo**

- EEG de 8 canales, de mesa, con ADS1299 y ESP32-S3. Uso no clínico: investigación y neurofeedback.
- Bluetooth, USB aislado (ADuM4160 y convertidor Traco THM 3-0511WI), batería y microSD.
- Placa de 4 capas, 146 × 90 mm, unos 175 componentes, hecha en KiCad 10.

**Situación actual**

- No se ha fabricado ni medido nada. El diseño y parte de las comprobaciones se han hecho con ayuda de inteligencia artificial, y el trazado es automático. Por eso busco una revisión humana independiente.
- Pasa las comprobaciones de KiCad sin errores, pero ya hemos encontrado fallos que KiCad no detecta, como señales digitales sobre la masa analógica (corregido).
- El primer prototipo será solo de banco: **no se conectará a personas**.

**Qué necesito que revise**

1. **Seguridad de los electrodos.** Según nuestros cálculos, si falla el ADS1299 pueden circular 43 µA (dos patillas) o hasta 78 µA por un electrodo y 246 µA en total (muchas patillas). ¿Qué límite se aplica y cómo se cumple?
2. **Barrera de aislamiento** del USB: 8 mm, componentes y distancias.
3. **Entradas y BIAS:** protección de 62 kΩ, ruido, y estabilidad del lazo con 120 kΩ y 47 nF.
4. **Alimentación y masas:** TPS61023, TPS63802, BQ24074, separación de masas y ruido hacia el EEG.
5. **Trazado y fabricación:** convertidores, entradas, antena, huellas y montaje.
6. **Plan de medidas** del prototipo antes de plantear cualquier uso con personas.

**Qué espero recibir**

- Un informe breve con los fallos ordenados por gravedad y el cambio propuesto para cada uno.
- Una conclusión: fabricar, fabricar tras corregir o no fabricar.
- Una llamada para resolver dudas. No soy ingeniero electrónico: agradezco un lenguaje claro.

**Para el presupuesto, indíqueme por favor**

- Precio cerrado y plazo; si puede, por separado: (a) solo seguridad y aislamiento, (b) revisión completa.
- Precio de una segunda revisión tras las correcciones.
- Su experiencia con EEG, ADS1299 o la norma IEC 60601-1, con algún ejemplo.
- Qué archivos necesita. Puedo enviar esquema, placa en KiCad, lista de piezas y cálculos.

Le pido que no comparta los archivos con terceros sin consultarme.

Gracias. Un saludo,

[Nombre]

---

## Notas para ti (no enviar)

- **Perfil:** ingeniero electrónico con placas de EEG, ECG o EMG ya fabricadas. Saber de placas en general no basta para el punto 1.
- **Dónde buscar:** laboratorios de ensayo IEC 60601, grupos universitarios de bioingeniería, consultoras de producto sanitario y comunidades de EEG abierto.
- **Pide al menos 2 o 3 presupuestos** y pregunta qué fallos concretos encontró en revisiones anteriores.
- **Envía primero solo este texto.** Los archivos, cuando hayas elegido a la persona.
- Desconfía de quien garantice seguridad para personas solo mirando el esquema: hacen falta medidas.
