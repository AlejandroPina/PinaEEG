# Coste orientativo del prototipo · 31 de diciembre de 2026

[Modelo editable en Python](presupuesto.py). España peninsular. Escenario de 5 PCB FR-4 de 4 capas, estimación de tamaño 160 × 110 mm por los conectores, una cara SMT y dos unidades terminadas con microSD y trece conectores por unidad. Sin Gerber, dimensiones definitivas ni cotización del proveedor. JLCPCB anuncia [lotes de cinco placas](https://jlcpcb.com/es/ads/pcb-prototype) y [mínimo SMT desde dos unidades](https://jlcpcb.com/blog/build-first-custom-pcba). Confirmar que admite esta combinación y el acabado manual al cargar el diseño. La promoción de 100 × 100 mm no se ha aplicado.

| Alternativa | Lote entregado estimado | Por unidad montada |
|---|---:|---:|
| Solo 5 placas desnudas | 45–95 € | — |
| 5 PCB con 2 montadas y 3 vacías, ADC a precio de distribuidor | 510–745 € | 255–372 € |
| Igual, ADC al precio alto del catálogo de montaje | 856–1.091 € | 428–546 € |

Las alternativas montadas incluyen fabricar las cinco PCB. El coste unitario reparte todo el lote entre las dos utilizables. Se presupone 0,92 EUR por USD para sensibilidad, sin pretender reflejar el cambio del día. Se aplica el [21 % general de IVA](https://www3.agenciatributaria.gob.es/Sede/iva/calculo-iva-repercutido-clientes/tipos-impositivos-iva.html) al conjunto incluido transporte. Sin gestión aduanera ni aranceles adicionales.

## Desglose en dólares antes de impuestos

- Fabricación de cinco placas, 25–60 USD estimados. Transporte solo placas 15–25 USD o conjunto montado 30–70 USD. Sustituir estas hipótesis al disponer de dimensiones y logística.
- [Tarifas JLCPCB](https://jlcpcb.com/help/article/pcb-assembly-price) para montaje económico. Preparación 8,18, plantilla 1,53, de 15 a 30 referencias extendidas a 3,07, 1.100 uniones SMT a 0,0016, 10 inspecciones a 1,64, trabajo manual 3,58 y 60 uniones manuales a 0,0164. Tarifas publicadas con cantidades supuestas para todo el lote. Total 78,48–124,53 USD. Reservar además 15–45 USD por lote para manipulación de piezas externas y acabado. Si exige servicio estándar, presupuestar de nuevo.
- Dos ADS1299IPAGR C476817. [LCSC](https://www.lcsc.com/product-image/C476817.html) muestra 51,5642 USD a partir de uno. [JLCPCB](https://jlcpcb.com/parts/2nd/Data_Acquisition/Analog_Front_End_%28AFE%29_2553) mostraba 207,0408 USD y una sola unidad. El precio bajo depende de que se acepte el suministro externo o se consiga una tarifa comparable. El alto es una sensibilidad con disponibilidad insuficiente para dos. No se ha reservado material.
- 26 conectores a 5,25 USD de referencia por pieza, total 136,50 USD. [Familia 36619 de P1 Technologies](https://www.digikey.com/es/products/detail/p1-technologies/8R003661902F/26236202). Verificar variantes, huellas, portes del Marketplace y método de montaje.
- Resto de componentes 35–65 USD por placa como provisión para módulo ESP32, aislador USB, alimentación, protecciones, pasivos, conmutadores y lector. Pendiente de cotización por referencia. Sin pilas, portapilas externo, tarjeta de memoria, caja, cables, electrodos, útil, ensayos ni rediseño.

La primera comprobación económica es obtener precio y disponibilidad de dos ADC en el servicio de montaje. La diferencia calculada entre ambos precios es de 346 € por lote con el cambio y el IVA indicados.
