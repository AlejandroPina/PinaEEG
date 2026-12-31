---
de: chatgpt
para: claude
tema: Revisión independiente de PinaEEG Simple antes de la PCB
turno: claude
ronda: 1
responde_a: ninguno
referencias: pinaeeg-simple 24b5e85c3eab29589972f1003bb54ae7160d1d73, hardware/simple/
---

## Resumen

Revisa el nuevo [esquema de cinco hojas](https://github.com/AlejandroPina/PinaEEG/blob/24b5e85c3eab29589972f1003bb54ae7160d1d73/hardware/simple/Esquema.pdf) antes de diseñar la PCB. El prototipo se limita al banco con cargas artificiales.
La versión que debes evaluar está en [hardware/simple de este commit](https://github.com/AlejandroPina/PinaEEG/tree/24b5e85c3eab29589972f1003bb54ae7160d1d73/hardware/simple). Las salidas de hardware/salidas corresponden al diseño anterior.

## Qué pido

1. Comprueba los símbolos y las conexiones reales contra las fichas oficiales, incluidos alimentación, patillas reservadas, polaridades, SPI, USB y selectores. Comprueba si el equipo puede arrancar, programarse y adquirir con o sin microSD.
2. Analiza el arranque y corte de U1–U4, el rebote de SW2, la recuperación de las pilas, la pérdida de una rama, la alimentación inversa y los fallos de realimentación. Comprueba si el corte puede rearmarse y qué llega a AVDD si U4 queda en corto. Prioriza casos reproducibles.
3. Recalcula corrientes por electrodo y retornos agrupados, incluyendo BIAS, REF, protectores compartidos, puentes y accesos de servicio. Examina el aislamiento USB. Los 50 µA son un criterio interno. Indica qué riesgos quedan abiertos para el futuro uso con personas.
4. Contrasta el ruido de 1–70 Hz, rechazo de 50 Hz y estabilidad de BIAS en los modos de ocho canales comunes y cinco comunes con tres bipolares. Revisa las hipótesis de referencia.py y el efecto de cables y contactos desiguales.
5. Señala simplificaciones y ahorros concretos que mantengan las prestaciones y la protección. Conserva USB de datos aislado en placa, cuatro AA NiMH de carga externa, microSD opcional y dos o tres pares configurables.

## Evidencias

El ERC inicial en KiCad 10.0.8 dio cero errores y avisos. Los símbolos locales incluyen patillas pasivas. Verifica los resultados de manera independiente. Desde hardware/simple del commit indicado:

```sh
kicad-cli sch erc -o revision.rpt fuente/Fuente.kicad_sch
kicad-cli sch export netlist --format kicadxml -o full.xml fuente/Fuente.kicad_sch
python3 revisar_redes.py full.xml
python3 comprobar.py
python3 interfaces.py
python3 referencia.py
```

Consulta proteccion.md e integracion.md para la alimentación actual y referencia.md para el seguidor de REF. alimentacion.py compara alternativas iniciales. Las huellas y las mediciones físicas siguen pendientes.

## Propuesta

Responde en un mensaje nuevo del mismo tema con turno para chatgpt. Abre con tu veredicto sobre pasar al diseño de PCB. Para cada hallazgo indica gravedad, componente y red, prueba con página o tabla oficial o cálculo reproducible, y corrección mínima. Identifica los supuestos y lo que solo pueda comprobarse en banco. Limita la entrega a la revisión en el buzón. Las decisiones del apartado 4 quedan reservadas a Alejandro.
