# Presupuesto estimado: 5 placas montadas

**Es una estimación, no una oferta.** Precios en dólares, sin IVA, consultados el 29-12-2026. Las piezas y las tarifas de montaje salen de páginas públicas; la placa desnuda, los envíos y los márgenes son suposiciones mías.

| Concepto | 5 placas | Por placa |
|---|---:|---:|
| Componentes | 996,48 | 199,30 |
| Montaje ([tarifas de JLCPCB](https://jlcpcb.com/help/article/pcb-assembly-price)) | 170,11 | 34,02 |
| Placa desnuda de 4 capas (**supuesto**) | 40 a 120 | 8 a 24 |
| Envíos y portes de proveedores (**supuesto**) | 60 a 140 | 12 a 28 |
| Mermas y mínimos de compra (**supuesto**) | 0 a 10 % | |
| **Total sin IVA** | **1267 a 1526** | **253 a 305** |
| Total con 21 % de IVA | 1533 a 1847 | 307 a 369 |

No incluye batería, caja, electrodos, cables ni aranceles.

## Dónde se va el dinero

| Pieza | Cant. | USD/ud. | USD/placa | Proveedor | Existencias |
|---|---:|---:|---:|---|---:|
| ADS1299IPAGR | 1 | 59,55 | 59,55 | LCSC | 638 |
| THM 3-0511WI | 1 | 46,75 | 46,75 | DigiKey | 54 |
| 8R003661902F | 8 | 5,28 | 42,24 | DigiKey | 2052 |
| ADUM4160BRIZ-RL | 1 | 12,47 | 12,47 | LCSC | 100 |
| 8R003661907F | 2 | 5,28 | 10,56 | DigiKey | sin confirmar |
| ESP32-S3-WROOM-1-N16R8 | 1 | 5,36 | 5,36 | LCSC | 27799 |
| 8R003661903F | 1 | 5,28 | 5,28 | DigiKey | sin confirmar |
| 8R003661901F | 1 | 5,18 | 5,18 | DigiKey | 622 |
| BQ24074RGTR | 1 | 2,05 | 2,05 | LCSC | 3878 |
| PCM12SMTR | 1 | 1,27 | 1,27 | LCSC | 4541 |
| USB4105-GF-A | 1 | 1,02 | 1,02 | LCSC | 749 |
| CL21A226MAQNNNE | 4 | 0,24 | 0,95 | LCSC | 3634641 |
| TPS63802DLAR | 1 | 0,92 | 0,92 | LCSC | 19615 |
| DM3AT-SF-PEJM5 | 1 | 0,89 | 0,89 | LCSC | 2461 |
| CL21A106KAYNNNE | 10 | 0,07 | 0,69 | LCSC | 9450301 |
| RT0603BRD0762KL | 11 | 0,05 | 0,53 | LCSC | 34629 |
| Otras 36 referencias | | | 3,57 | LCSC | |

## Montaje, partida a partida

| Concepto | USD |
|---|---:|
| Preparación (una cara) | 25,56 |
| Plantilla | 8,21 |
| Carga de 47 tipos de pieza × 1,53 | 71,91 |
| Soldadura SMD (unas 700 uniones × 5 × 0,0016) | 5,60 |
| Soldadura manual: mano de obra | 3,58 |
| Soldadura manual: 42 uniones × 5 × 0,0164 | 3,44 |
| Gestión | 14,93 |
| Utillaje | 16,42 |
| Rayos X × 5 | 8,20 |
| Almacenaje de plantilla y utillaje | 9,86 |
| Recargo por placa suelta × 5 | 2,40 |

## Qué confirmar al pedir la oferta

- Los precios de LCSC son los que muestra su catálogo; por pocas unidades pueden subir.
- El convertidor Traco y los 12 conectores no están en LCSC: el montador tendría que comprarlos fuera o recibirlos de nosotros.
- Las existencias de los conectores rojo y negro vienen de un listado de DigiKey que puede estar desfasado; las de azul y verde no están confirmadas.
- El lector microSD aparece en LCSC con el sufijo «(21)». Confirmar que es la misma pieza que el DM3AT-SF-PEJM5.
- Del aislador ADuM4160BRIZ había 100 unidades. La alternativa con la misma huella es el ISOUSB111DWR (con R65 a R68 de 0 Ω).
- Revisar la rotación de cada pieza en el visor del montador: la referencia de ángulo de KiCad y la suya no siempre coinciden.
