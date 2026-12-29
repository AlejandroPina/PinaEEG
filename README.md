# PinaEEG

EEG de 8 canales, inalámbrico, abierto y asequible, para investigación y uso no clínico. Se está diseñando desde cero.

> **Estado: esquema y placa v0.2 en KiCad, sin revisar ni fabricar.** No hay firmware ni prototipo. No es un producto sanitario: no conectar a personas.

- [`docs/requisitos.md`](docs/requisitos.md): requisitos.
- [`docs/arquitectura.md`](docs/arquitectura.md): bloques, aislamiento y seguridad.
- [`docs/componentes.md`](docs/componentes.md): componentes, coste y cableado de electrodos.
- [`docs/seguridad_electrodos.md`](docs/seguridad_electrodos.md): corriente de fallo, opciones y decisión.
- [`docs/certificacion.md`](docs/certificacion.md): qué implicaría una certificación médica futura.
- [`hardware/`](hardware/README.md): proyecto KiCad 10. [Esquema en PDF](hardware/salidas/PinaEEG_esquema.pdf), [imagen de la placa](hardware/salidas/PinaEEG_placa_superior.png) y [lista de materiales](hardware/salidas/BOM.csv).
- [`referencia/`](referencia/LEEME.md): respaldo temporal de material previo; se eliminará.

| Fase | Estado |
|---|---|
| Requisitos y arquitectura | Propuesta; aislamiento y protección de electrodos aprobados |
| Esquema y lista de materiales | Borrador v0.2; ERC sin avisos |
| Placa | Borrador v0.2 trazado; DRC sin errores |
| Lista de compra y presupuesto | [Estimación](hardware/fabricacion/PRESUPUESTO.md): 252 a 304 USD por placa sin IVA, para 5 |
| Revisión externa del diseño | Siguiente ([dossier](hardware/revision/PinaEEG_revision.md)) |
| Firmware, pruebas de banco e integración con PinaBioNeuro | Sin empezar |

Licencia: por decidir. Hasta entonces, todos los derechos reservados.
