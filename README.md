# PinaEEG

Proyecto de hardware y firmware de código abierto en fase de diseño/prototipado para un sistema EEG de 8 canales inspirado en la arquitectura analógica de **OpenBCI Cyton** y en los criterios de aislamiento/ruido de **FreeEEG32**, sustituyendo el tándem PIC32 + RFDuino por un **ESP32** con aislamiento digital en el enlace USB.

> **Estado del proyecto:** Borrador conceptual y de firmware en auditoría. **No hay archivos KiCad (`.kicad_sch`/`.kicad_pcb`), Gerber, BOM verificada ni pruebas de banco cerradas en el repositorio todavía.**

> **Seguridad:** no es un producto sanitario ni está certificado. No conectar a personas mientras no se hayan cerrado las comprobaciones de [`docs/pcb-audit-checklist.md`](docs/pcb-audit-checklist.md).

## 1. Arquitectura prevista (alto nivel)

- **Front-end analógico (8 canales, 24 bits):** Texas Instruments **ADS1299** (referencia de diseño heredada de Cyton).
- **Procesamiento y transporte:** **ESP32** (objetivo: captura SPI sincronizada por `DRDY`, persistencia en NVS/Preferences y transporte por USB Serial, Bluetooth o WiFi/UDP según configuración).
- **Aislamiento galvánico USB:** Aislador digital **ISO7721** (o equivalente verificado) acoplado a puente USB-UART (**CP2102N**), manteniendo separado el dominio de tierra del host/carga respecto al dominio del paciente.
- **Alimentación:** Batería LiPo (rango nominal ~3,7 V; revisar margen exacto de carga y caída de LDOs antes de cerrar esquema) con carga separada de la línea de datos y segregación **AGND / DGND** con unión controlada (*Net Tie* / punto único).

El detalle está en [`docs/architecture.md`](docs/architecture.md) y las decisiones pendientes en [`docs/decisiones-abiertas.md`](docs/decisiones-abiertas.md).

## 2. Estructura prevista del repositorio

```text
PinaEEG/
├── README.md
├── CLAUDE.md
├── docs/
│   ├── architecture.md          # Dominios de tierra, alimentación y aislamiento
│   ├── decisiones-abiertas.md   # Contradicciones entre fuentes y decisiones pendientes
│   └── pcb-audit-checklist.md   # Verificaciones ERC/DRC y pre-PCBA
├── firmware/
│   └── esp32_cyton_bridge/      # Firmware ESP32 (en saneamiento, sin compilar)
├── hardware/                    # Proyecto KiCad (pendiente de crear)
└── bom/                         # Lista de materiales preliminar, sin verificar
```
