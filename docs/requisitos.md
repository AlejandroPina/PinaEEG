# Requisitos de PinaEEG

**Borrador, pendiente de aprobación.** Origen: **[A]** indicado por el autor, **[P]** propuesta sin confirmar.

## 1. Objetivo

- [A] Prototipo propio que después se pueda compartir o vender como proyecto abierto.
- [A] Que no cierre la puerta a una certificación clínica futura.
- [A] Coste orientativo de 300 a 400 € y venta en torno a 600 €. Falta decidir qué incluye el coste.

## 2. Señal

- [A] 8 canales con referencia común y masa (BIAS).
- [A] De 2 a 4 canales configurables como bipolares. [P] Cuatro.
- [A] Además de EEG, potenciales corticales lentos, ERP y EMG si apenas encarecen el equipo.
- [P] Acoplamiento en continua, sin filtro paso alto en el hardware.
- [P] 250, 500 y 1000 Hz; más frecuencia solo si la radio lo permite.
- [P] ADC ADS1299 y medida de impedancia.
- [P] Entrada de marcas externas aislada para ERP.

## 3. Conexión

- [A] Bluetooth como vía principal.
- [A] USB posible con aislador externo o fibra. [P] Aislamiento integrado, o captura por USB bloqueada de fábrica.
- [A] Compatible con BrainFlow si es viable; otros programas no son prioritarios. El dongle queda aplazado.
- [A] Protocolo propio que aproveche el microcontrolador.
- [P] Dos modos: Cyton (250 Hz, 33 bytes) y Pina (contador amplio, marca de tiempo, CRC, impedancias, batería y eventos).
- [P] ESP32-S3 con BLE.

## 4. Conectores

- [A] *Touchproof* para los 8 canales, la referencia, la masa y el segundo polo de los bipolares. [P] DIN 42802 de 1,5 mm: 14 en total con 4 bipolares.
- [P] Expansión y depuración en conector interno, no accesible con el equipo cerrado.

## 5. Alimentación y seguridad

- [P] Batería LiPo. Sin captura mientras se carga.
- [P] Diseñar teniendo en cuenta IEC 60601-1 e IEC 80601-2-26.

## 6. Licencia

- [A] Reutilizable, con obligación de compartir las mejoras. [P] CERN-OHL-S en hardware y GPL-3.0 en firmware. Por decidir.

## 7. Fuera de la primera versión

- [P] 16 canales, dongle y certificación.
