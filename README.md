# PinaEEG

EEG de 8 canales, inalámbrico, abierto y asequible, para investigación y uso no clínico. Se está diseñando desde cero.

> **Estado: esquema v0.87 en KiCad (4 pilas AA, sin cargador), sin probar. Pendiente de revisión: [respuestas y límites](hardware/revision/respuestas_v087.md). La placa sigue en la v0.2 y NO corresponde al esquema: no fabricar.** No hay firmware ni prototipo. Está pensado para usarse con personas, sin fines médicos, pero el prototipo no se conecta a nadie hasta pasar las pruebas de banco.

- [`docs/requisitos.md`](docs/requisitos.md): requisitos.
- [`docs/arquitectura.md`](docs/arquitectura.md): bloques, aislamiento y seguridad.
- [`docs/componentes.md`](docs/componentes.md): componentes, coste y cableado de electrodos.
- [`docs/seguridad_electrodos.md`](docs/seguridad_electrodos.md): corriente de fallo, opciones y decisión.
- [`docs/certificacion.md`](docs/certificacion.md): qué implicaría una certificación médica futura.
- [`hardware/`](hardware/README.md): proyecto KiCad 10. [Esquema en PDF](hardware/salidas/PinaEEG_esquema.pdf), [conexiones](hardware/salidas/PinaEEG.net), [imagen de la placa](hardware/salidas/PinaEEG_placa_superior.png) y [lista de materiales](hardware/salidas/BOM.csv).
- [`referencia/`](referencia/LEEME.md): respaldo temporal de material previo; se eliminará.

| Fase | Estado |
|---|---|
| Requisitos y arquitectura | Propuesta; aislamiento y protección de electrodos aprobados |
| Esquema y lista de materiales | Borrador v0.87; ERC sin avisos |
| Placa | **Desfasada (v0.2)**: hay que rehacerla con el esquema definitivo |
| Lista de compra y presupuesto | [Estimación](hardware/fabricacion/PRESUPUESTO.md): 252 a 304 USD por placa sin IVA, para 5. Es de la v0.2 |
| Revisión externa del diseño | Pendiente. El [dossier](hardware/revision/PinaEEG_revision.md) es de la v0.2 |
| Firmware, pruebas de banco e integración con PinaBioNeuro | Sin empezar |

Licencia: por decidir. Hasta entonces, todos los derechos reservados.
