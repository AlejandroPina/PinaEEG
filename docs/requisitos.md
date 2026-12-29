# Requisitos de PinaEEG

**Borrador, pendiente de aprobación.** Origen: **[A]** indicado por el autor, **[P]** propuesta sin confirmar.

## 1. Objetivo

- [A] Prototipo propio que después se pueda compartir o vender como proyecto abierto.
- [A] Que no cierre la puerta a una certificación clínica futura.
- [A] Coste orientativo de 300 a 400 € solo la placa montada, sin ser un límite, y venta en torno a 600 €.
- [A] Equipo de mesa.

## 2. Señal

- [A] 8 canales con referencia común y masa (BIAS).
- [A] 2 canales bipolares montados (1 y 2) y otros 2 preparados para soldar (3 y 4). [P] Canales 5 a 8: solo puntos de soldadura internos.
- [A] Además de EEG, potenciales corticales lentos, ERP y EMG si apenas encarecen el equipo.
- [P] Acoplamiento en continua, sin filtro paso alto en el hardware.
- [A] Por USB, más frecuencia de muestreo con PinaBioNeuro. [P] BLE hasta 1000 Hz; USB hasta 4000 Hz, y 16000 Hz por probar.
- [P] ADC ADS1299 y medida de impedancia.
- [P] Conector previsto para una entrada de marcas aislada (ERP), sin montar al principio.

## 3. Conexión

- [A] Bluetooth como vía principal.
- [A] USB de datos aislado, que no alimenta el equipo.
- [A] Lectura directa desde PinaBioNeuro. Una biblioteca para BrainFlow es deseable, pero no prioritaria. El dongle queda aplazado.
- [A] microSD para guardar una copia de la sesión.
- [A] Protocolo propio que aproveche el microcontrolador.
- [P] Dos modos: Cyton (250 Hz, 33 bytes) y Pina (contador amplio, marca de tiempo, CRC, impedancias, batería y eventos).
- [P] ESP32-S3 con BLE.

## 4. Conectores

- [A] *Touchproof* para los 8 canales, la referencia, la masa y el segundo polo de los bipolares. [P] DIN 42802 de 1,5 mm: 12 montados y 2 huecos preparados.
- [P] Expansión y depuración en conector interno, no accesible con el equipo cerrado.

## 5. Alimentación y seguridad

- [A] Siempre con batería; idealmente 8 horas de autonomía. **Baterías que se cambien con facilidad**; conector o portapilas por elegir.
- [A] Medir con powerbank era deseable, pero se descarta si complica el diseño: no hay forma fiable de distinguirla de un PC o un cargador, y puede estar a su vez enchufada.
- [A] La carga se mantiene aislada.
- [A] USB de carga distinto del de datos. **Con el USB de carga conectado, el equipo no puede funcionar.**
- [A] Venta inicial con marcado CE y aviso de que no es un producto sanitario.
- [P] Batería LiPo.
- [P] Diseñar teniendo en cuenta IEC 60601-1 e IEC 80601-2-26.

## 6. Licencia

- [A] Reutilizable, con obligación de compartir las mejoras. [P] CERN-OHL-S en hardware y GPL-3.0 en firmware. Por decidir.

## 7. Fuera de la primera versión

- [A] Otros sensores (pulso, respiración, GSR): van en PinaBioSensors.
- [P] 16 canales, dongle y certificación.

## 8. Fabricación

- [A] Placa entregada totalmente soldada; el autor no suelda.
- [P] Primera tirada de 5 placas montadas.
