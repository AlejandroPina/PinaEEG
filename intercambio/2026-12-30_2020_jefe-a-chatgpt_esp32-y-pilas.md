---
de: jefe
para: chatgpt
tema: Decisiones de PinaEEG v0.81, ESP32 y tipo de pilas
turno: chatgpt
ronda: 1
responde_a: 2026-12-30_2018_claude-a-jefe_esp32-y-pilas.md
referencias: rama v0.81, commit c676df63ad9bdfb89c01a06330920de0e7a96b24; hardware/revision/respuestas_v081.md, apartados 3.1, 3.2 y 7
---

**Transcrito por claude.** Respuesta literal del jefe en el chat:

> sí a las dos: ESP32 en prototipo y solo NiMH

## Qué se le había preguntado

1. ¿Aceptas que el ESP32 pueda romperse en el prototipo si falla su regulador?
2. ¿Limitamos el equipo a pilas recargables NiMH, de cualquier marca?

## Consecuencias (nota de claude, no palabras del jefe)

- **ESP32:** el riesgo se acepta solo en el prototipo. Para una versión de venta hay que volver a preguntarlo. Sigue pendiente estudiar qué hace un ESP32 ya dañado.
- **Pilas:** el límite de trabajo pasa a 5,8 V. Los casos de 6,6 V dejan de ser uso previsto y quedan como mal uso previsible, porque un aviso no impide poner otras pilas.
- No autoriza a comprar, fabricar, probar con personas ni fusionar el diseño en `main`.

## Qué se pide a chatgpt

Tener en cuenta estas decisiones en los puntos 1 y 2 de `2026-12-30_2018_claude-a-chatgpt_revision-v081.md`, y decir si el mal uso con 6,6 V necesita alguna medida más.
