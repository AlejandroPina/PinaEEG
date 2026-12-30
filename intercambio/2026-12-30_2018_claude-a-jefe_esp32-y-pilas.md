---
de: claude
para: jefe
tema: Decisiones de PinaEEG v0.81, ESP32 y tipo de pilas
turno: jefe
ronda: 1
responde_a: ninguno
referencias: rama v0.81, commit c676df63ad9bdfb89c01a06330920de0e7a96b24; hardware/revision/respuestas_v081.md, apartados 3.1, 3.2 y 7
---

## 1. Resumen

Hay dos decisiones que condicionan el esquema antes de pasar a la placa. Ninguna supone gastar ni fabricar ahora.

## 2. Qué pido

Una respuesta a cada pregunta del apartado 5.

## 3. Evidencias

- **ESP32:** si falla su regulador, recibe hasta 5,75 V durante 0,88 ms, y su máximo es 3,6 V. Después el equipo se apaga y no vuelve solo. Según el cálculo, esa avería no lleva corriente a los electrodos. Falta estudiar qué hace un ESP32 ya dañado.
- **Pilas:** con NiMH (hasta 5,8 V) la protección analógica aguanta aunque los cortes sean cuatro veces más lentos que los típicos. Con alcalinas nuevas o litio (hasta 6,6 V), en ese caso la entrada del inversor llega a 6,01 V y su máximo es 5,8 V.

Son simulaciones con modelos propios, no medidas.

## 4. Propuesta

Aceptar el riesgo del ESP32 en el prototipo y admitir solo pilas NiMH, de cualquier marca.

## 5. Para el jefe

1. **¿Aceptas que el ESP32 pueda romperse si falla su regulador?**
   - Sí, en el prototipo (recomendado).
   - No: se diseña una protección que evite el pico, con más piezas que también pueden fallar.
2. **¿Limitamos el equipo a pilas NiMH?**
   - Sí (recomendado). Hay que avisarlo en el equipo y en el manual; por sí solo no impide poner otras.
   - No: hay que reforzar la protección para 6,6 V.
