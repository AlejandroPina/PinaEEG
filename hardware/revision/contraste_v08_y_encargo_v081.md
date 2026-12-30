# PinaEEG v0.8 · Contraste independiente y encargo para Claude

Base examinada: [e80c7de](https://github.com/AlejandroPina/PinaEEG/tree/e80c7de1707bf23d67e2ce4f907658cfb755f326). [Descargar ensayos](./PinaEEG_v08_contraste.zip). El esquema está en v0.8 y la PCB en v0.2. Solo banco, sin personas. Ningún resultado procede de una medición.

## Encargo

Actúa como revisor independiente. Contrasta los hallazgos de abajo y prepara una propuesta v0.81 en una rama nueva a partir de main. Conserva los cambios posteriores a e80c7de si los hay. No modifiques main, la PCB ni los archivos de fabricación. No autorices fabricación ni uso humano. Mantén cuatro AA NiMH comerciales con carga externa, USB de datos aislado, ocho canales y 75 kΩ + TVS + 75 kΩ por conexión, incluida REF y BIAS. El limitador JFET queda como estudio independiente.

Lee en orden hardware/revision/respuestas_v08.md, hardware/salidas/PinaEEG.net, hardware/salidas/PinaEEG_esquema.pdf, hardware/calculos/limitador.md, hardware/calculos/simulacion/limitador.py y docs/seguridad_electrodos.md. Examina los modelos de v0.8 y el generador del esquema cuando sea necesario. No uses la placa antigua como prueba del cableado actual.

## Reproducción del contraste

SHA-256 del ZIP: `9db4312bb03e1388a0357bed4d2a1e3bff8475b586629af126c79267560697fa`.

Extrae el ZIP en una carpeta temporal. Lee LEEME.md. En Linux con Python 3, NumPy y libngspice.so.0, ejecuta desde esa carpeta:

```sh
python3 replica.py > replica.nueva
python3 modelo.py > modelo.nuevo
python3 latch.py > rampas.nuevas
diff -u replica.txt replica.nueva
diff -u results modelo.nuevo
diff -u rampas.txt rampas.nuevas
```

Si difieren los números, identifica la versión del simulador, la hipótesis y el efecto sobre la conclusión. Ninguna simulación representa una garantía del fabricante. No reemplaces los resultados de referencia.

## Revisiones prioritarias

1. **U3 y enclavamiento.** Recalcula R4–R7, C96, C97, D13, D14, R112 y R113 con la corriente de EN del TPS62933F, los retardos de U3 y la carga real. El corte ideal es 4,225 V. Con 2,1 µA netos supuestos en EN se desplaza a 4,117 V. El modelo simplificado latch.py no arranca con rampas de 50 ms a 4,8 V y se rearma al pasar de 4,2 a 5,8 V en 10 µs. Distingue sensibilidad matemática y transiciones físicamente plausibles. Ensaya rebotes, carga residual, retirada parcial y una celda débil. Propón rearme físico si se confirma el fallo.
2. **U14 en corto.** Comprueba OUTB, AN_ON y U5 con C72 de 22 nF, cargas reales, retardo de arranque y tolerancias. Los 18 µs de U3 y 3,3 µs de U5 son típicos bajo condiciones distintas. Registra picos y duración en VANA y en cada pin de alimentación de U6, U7, U11, U12 y U8. Incluye fallo durante arranque y en régimen con 5,8 y 6,6 V. Si no queda margen, diseña una protección más rápida o independiente y verifica su propio fallo.
3. **Medidas del ESP32.** Con +3V3 a cero y AVSS a −2,5 V, IO6 ve −1 V en circuito abierto por R117/R118. Calcula la corriente real y la precisión del ADC. Estudia R118 abierta o en corto, R117 abierta y fallos de R10, R115 y R119. Evalúa dividir R118 en 2 × 75 kΩ y proteger la entrada. Dividir por sí solo no corrige la tensión en apagado normal.
4. **Fallos en cadena.** Simula R12 abierta, R13 en corto, interruptor superior de U4 en corto, U7 en corto y Q7 bloqueado. La protección de U4 observa FB. Comprueba sobrecarga de R78 y qué sucede si el ESP32 deja de ejecutar. No cuentes daños consecuentes como averías independientes. Recalcula corrientes por electrodo, retornos, cortos de TVS, resistencia puenteada, conectores de servicio y aislamiento. Separa 10 µA normales y 50 µA en primer fallo para corriente auxiliar continua de las demás comprobaciones de seguridad.
5. **Pilas y Q6.** El proyecto informa de 36 A frente a 25 A de pulso de AO3407A. Verifica energía, corriente y área segura, protección mecánica contra inversión individual, enclavamiento de tapa y capacidad de SW1 en continua. No des por suficiente una instrucción al usuario.
6. **Regulación y ruido.** Mantén provisionalmente 3,85 V. No extrapoles linealmente el dropout ni apliques el rechazo a 1 kHz a toda la banda. Evalúa U12 con batería baja, U14 y C98, arranques y apagados. Revisa C51 con capacidad efectiva y reserva un condensador opcional. Para U4, la ecuación 2 da 818,3 kHz con 25,5 kΩ y 800,6 kHz con 26,1 kΩ. Comprueba armónicos y mezclas antes de elegir.
7. **Estudio JFET.** Añade 18 kΩ al barrido del programa original. Con 5,1 V la réplica da 36,59 µA intacto y 164,03 µA con un canal en corto. El modelo independiente de sensibilidad supera 150 µA en corto. Estudia la avería latente, la detección en ambas polaridades, el ruido de puerta, la deriva sub-Hz y la rectificación. No incorpores los JFET al esquema v0.81.

## Entregables

- Escribe hardware/revision/respuestas_v081.md con una fila por objeción, estado confirmado/refutado/pendiente, prueba, fuente oficial y página, cambio y riesgo residual. Da prioridad a resultados que puedan invalidar el esquema. Distingue las mediciones pendientes de las garantías y de las hipótesis.
- Implementa en la rama únicamente las correcciones justificadas. Conserva referencias, sincroniza el generador y regenera esquema, PDF, netlist y BOM afectados. Repite ERC y verificador, aporta diferencias de redes y resultados reproducibles, incluidos fallos provocados. Si faltan herramientas, indica exactamente qué quedó sin ejecutar.
- Devuelve rama, commit, archivos cambiados, discrepancias con esta revisión y bloqueos para pasar al diseño de PCB. No fusiones la rama.

## Referencias para comprobar

- [TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf), pp. 4, 6–7. [TPS22810](https://www.ti.com/lit/ds/symlink/tps22810.pdf), pp. 3, 5 y 7.
- [TPS62933F](https://www.ti.com/lit/ds/symlink/tps62933.pdf), pp. 3–6, 20 y §9.3.11. [TPS7A24](https://www.ti.com/lit/ds/symlink/tps7a24.pdf), pp. 3–6. [TPS723](https://www.ti.com/lit/ds/symlink/tps723.pdf), pp. 5–6.
- [ADS1299](https://www.ti.com/lit/ds/symlink/ads1299.pdf), pp. 6–9. [AO3407A](https://www.aosmd.com/pdfs/datasheet/AO3407A.pdf), p. 1. [MMBF4117](https://www.onsemi.com/download/data-sheet/pdf/mmbf4117-d.pdf), p. 1.
- IEC 60601-1 edición 3.2, tabla 3, §8.7.4.8 y aclaración de §4.3 sobre fallos no detectados. Referencia de análisis, sin declaración de conformidad.
