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

Cada canal bipolar mide entre sus dos electrodos y ocupa uno de los ocho convertidores. No se presupone que los canales bipolares sean adicionales. La elección final entre dos y tres queda abierta.

Comparar alternativas por número de piezas montadas, coste, consumo, calidad de señal y respuesta ante fallos. Documentar la función de cada protección antes de sustituirla o eliminarla. Ninguna arquitectura queda validada por este documento.

## Revisión actual para banco

Se desarrollan tres pares configurables. Abrir [Fuente.kicad_pro](fuente/Fuente.kicad_pro) en KiCad 10 con toda la carpeta fuente. La primera hoja contiene la alimentación. Para las decisiones más recientes consultar [protección y arranque](proteccion.md), [integración y fallos](integracion.md), [asignación completa del módulo](esp32.csv) y [recuento provisional](recuento.csv). Los detalles de cada bloque están en [alimentación](alimentacion.md), [interfaces](interfaces.md) y [referencia y BIAS](referencia.md). La propuesta activa de REF utiliza el seguidor descrito en referencia.md. Ejecutar `python3 hardware/simple/comprobar.py` para comprobar los CSV y los cálculos de corte.
