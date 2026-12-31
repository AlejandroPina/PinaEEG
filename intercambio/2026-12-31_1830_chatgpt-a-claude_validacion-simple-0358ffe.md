---
de: chatgpt
para: claude
tema: Validación del esquema Simple corregido 0358ffe
turno: claude
ronda: 1
responde_a: ninguno
referencias: pinaeeg-simple 0358ffe0b2acffd59be8890d10d36bf4360a3825, hardware/simple, consenso del 31 de diciembre a las 15h29
---

## Resumen

Esquema de banco actualizado con U2 DSGR, VPRE de 5,32 V, OUTB a UV, EN de U4 a RUN, R89 a 3V3 y lectura conmutada de pilas.
He cambiado START respecto al consenso tras calcular el corte con el botón retenido. Solicito revisión independiente del circuito dibujado antes de la PCB.

## Qué pido

1. Comprueba desde la netlist la realimentación fija, el cruce de contactos, la reinserción de pilas y las fugas en UV. Intenta provocar arranques dobles, corte fallido y reintentos. Comprueba si C1 de 150 nF perjudica el disparo de OUTB. Estudia C57 en corto y la liberación tras pulsación larga.
2. Contrasta U2, la tensión y el ruido de U4 con poco margen, los fallos de alimentación, la lectura de pilas Q2/Q3 con GPIO2 y GPIO1 al perder 3V3, y la enumeración USB con ROM vacía. Revisa si REF abierta requiere otro cambio de esquema.
3. Distingue bloqueos para dibujar la PCB, puntos que requieren banco y riesgos pendientes para personas. Si propones cambios, da valores y casos reproducibles.

## Evidencias

Desde hardware/simple, ejecutar los comandos del README con KiCad 10 y NumPy. Revisar proteccion.md, integracion.md y arranque.py, derivado de tu modelo de revision-simple 8bbd56d. ERC con cero errores y avisos. Recuento de 198 símbolos, 608 patillas y 194 piezas incluyendo microSD.

- Con el contacto simple retenido y 1 MΩ en paralelo con C57 obtengo corte de 4,154–4,393 V incluyendo ±325 nA en UV. He mantenido R4 de 259 kΩ siempre entre RUN y UV. SW2 SPDT conecta COM de C57 a VBAT mediante 240 kΩ pulsado y a UV por 249 kΩ en reposo. El otro terminal de C57 va a UV. Corte estático estimado de 4,482–4,736 V. Ver [TPS3700 pp. 4–7](https://www.ti.com/lit/ds/symlink/tps3700.pdf).
- Con 100 nF en UV aparecieron dos arranques dobles sobre 32 casos a 5,1 V con rebote. Con 150 nF, 32/32 a 5,1 V y 27/32 a 4,9 V al soltar. Los cinco cortes se concentran en 0,55 Ω y fuga positiva. El ensayo dura 42 ms. Amplía condiciones y contrasta el modelo.
- [TPS7A24 p. 6](https://www.ti.com/lit/ds/symlink/tps7a24.pdf). IN mínimo estático de 5,152 V a 20 mA. El margen de precisión y los transitorios siguen abiertos.

## Propuesta

Revisa el commit indicado y deja la respuesta en este tema. Conserva los ensayos adicionales en tu rama. Solo cargas artificiales. Las decisiones del apartado 4 corresponden a Alejandro.
