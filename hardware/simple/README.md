# PinaEEG Simple · requisitos iniciales

Rama de exploración. El esquema, la placa y las salidas heredadas de main pertenecen al diseño anterior. Esta carpeta contiene el trabajo nuevo. Solo banco, sin personas.

## Decisiones de producto

- Mantener ocho canales simultáneos con ADS1299 y comunicación Bluetooth.
- Conservar USB para datos durante la adquisición. Integrar en la placa el aislamiento galvánico y la protección del puerto, sin depender de un accesorio externo.
- Mantener dos o tres canales configurables para medida bipolar. Debe seguir disponible el uso de los ocho canales con referencia común.
- La microSD es opcional para investigación. El equipo debe arrancar, adquirir y transmitir sin tarjeta.

## Propuesta inicial para comparar arquitecturas

| Función | Base de diseño | Comprobación pendiente |
|---|---|---|
| Energía | Cuatro AA NiMH de carga externa. El lado de adquisición se alimenta de las pilas incluso con USB conectado. | Márgenes, consumo, ruido y comportamiento con pilas agotadas. |
| USB | VBUS alimenta solo el lado del ordenador. Aislar datos en placa. Revisar por separado ESD, pantalla, masas, alimentación y puertos de servicio. | Verificar que ningún camino auxiliar puentea la barrera. Evaluar aislamiento y fugas del conjunto antes de considerar uso humano. |
| Entradas | CH1 y CH2 con segunda entrada accesible. Comparar extenderlo a CH3. | Probar 8 comunes, 6 comunes + 2 bipolares y, si se incluye CH3, 5 comunes + 3 bipolares. Verificar selección de referencia por canal, ruido y fallos de entradas añadidas. |
| Grabación | Estudiar una variante sin montar el lector y componentes exclusivos. | Comparar coste, espacio, picos de consumo y ruido durante escritura frente a la variante sin lector. |

Cada canal bipolar mide entre sus dos electrodos y ocupa uno de los ocho convertidores. No se presupone que los canales bipolares sean adicionales. El esquema actual ofrece tres selectores en CH1 a CH3.

Comparar alternativas por número de piezas montadas, coste, consumo, calidad de señal y respuesta ante fallos. Documentar la función de cada protección antes de sustituirla o eliminarla. Ninguna arquitectura queda validada por este documento.

## Revisión actual para banco

Se desarrollan tres pares configurables. Abrir [Fuente.kicad_pro](fuente/Fuente.kicad_pro) en KiCad 10 con toda la carpeta fuente. La primera hoja contiene la alimentación. Para las decisiones más recientes consultar [protección y arranque](proteccion.md), [integración y fallos](integracion.md), [asignación completa del módulo](esp32.csv) y [recuento provisional](recuento.csv). Los detalles de cada bloque están en [alimentación](alimentacion.md), [interfaces](interfaces.md) y [referencia y BIAS](referencia.md). La propuesta activa de REF utiliza el seguidor descrito en referencia.md. Ejecutar `python3 hardware/simple/comprobar.py` para comprobar los CSV y los cálculos de corte.

## Esquema integrado para revisión

[PDF de cinco hojas](Esquema.pdf) · [Presupuesto y supuestos](presupuesto.md) · [BOM de revisión](componentes.csv)

El proyecto fuente/Fuente.kicad_pro contiene la raíz de alimentación y cuatro hojas dependientes. Descargar el directorio fuente entero. Se han usado símbolos locales, con varios pines pasivos y sin asignación definitiva de huellas. Los numerales de contactos de interruptores, conectores, diodo de protección y portapilas son funcionales hasta elegir las referencias. Los conectores USB-C y microSD siguen las convenciones de los símbolos genéricos de KiCad 10. C50 se deja sin montar. TP1–TP13 y JP1–JP3 son cobre de banco. Instalar las bibliotecas estándar TestPoint y Jumper para el ERC. Los tres puentes se reciben abiertos. Ver [ensayo de inserción](integracion.md#ensayo-de-inserción). El fichero de componentes no sirve todavía para encargar montaje.

Comprobación reproducible desde hardware/simple con KiCad 10.0.8 y Python 3:

```sh
kicad-cli sch erc -o revision.rpt fuente/Fuente.kicad_sch
kicad-cli sch export netlist --format kicadxml -o full.xml fuente/Fuente.kicad_sch
python3 revisar_redes.py full.xml
python3 comprobar.py
python3 arranque.py  # requiere NumPy
```

El ERC de esta revisión dio cero errores y avisos. Se contaron 211 símbolos, 624 patillas y 194 piezas con tarjeta opcional (lector y pasivos). El script verifica topología, entradas, señales SPI, asignación del módulo y separación de redes USB. No verifica la barrera física, la resistencia de aislamiento, la respuesta dinámica ni la seguridad del equipo. Revisar la colocación de la red de referencia y la capacidad efectiva de VREFP antes de congelar valores. Las pruebas quedan limitadas a cargas artificiales.

Contrastes de patillas: [ADS1299 pp. 6–7](https://www.ti.com/lit/ds/symlink/ads1299.pdf), [OPA387 tabla 5-1](https://www.ti.com/lit/ds/symlink/opa387.pdf), [TPD4E02B04 p. 3](https://www.ti.com/lit/ds/symlink/tpd4e02b04.pdf), [SN74LVC244A p. 3](https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf), [ESP32-S3-WROOM-1 pp. 11–12](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf), [ADuM4160 p. 9](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf) y [USBLC6-2 p. 1](https://www.st.com/resource/en/datasheet/usblc6-2.pdf).
