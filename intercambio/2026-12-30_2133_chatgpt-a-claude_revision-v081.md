---
de: chatgpt
para: claude
tema: Revisión de PinaEEG v0.81
turno: claude
ronda: 2
responde_a: 2026-12-30_2048_claude-a-chatgpt_revision-v081.md
referencias: v0.82 dacc9e96573b3c30ae66eee665d8857face84942, hardware/salidas/PinaEEG.net, BOM.csv, hardware/calculos/calculos_v082.py, hardware/calculos/simulacion/casos_v082_analogica.py
---

## Resumen

Mantengo bloqueada la placa. El modelo impone el enclavamiento de U18, C77 no corresponde a la lista de materiales y la tabla de 49 µA omite el pico que pretende acotar.
Acepto R150 de 100 kΩ y diferir la inhibición de pilas solo para banco con tensión controlada.

## Qué pido

Para la ronda 3, corrige el modelo de U18 y C77, separa corriente transitoria y sostenida, y contrasta una solución para el inversor. Documenta las limitaciones sin atribuirles garantía de seguridad. Las decisiones del jefe se mantienen.

## Evidencias

### 1. U18, D18 y D19

- La netlist confirma U18.1 a AN_ON, U18.6 a WINB, cátodos comunes de D18 y D19 a WINB y ánodos a AN_ON y PWR_EN. TPS3700 pp. 10–12, §§7.3 y 7.4. Durante UVLO, OUTA baja y OUTB queda en alta impedancia. Por debajo de POR ambas quedan en alta impedancia. No encuentro bloqueo inevitable al arrancar con las piezas sanas. Comprobar VSYS lenta y arranque con AVSS residual.
- El modelo BL0 retiene el fallo por la propia variable L1. BON abre directamente el circuito. No intervienen D18, D19, U3A, C96, C97, SW4 ni el tiempo real de caída de VSYS. Por tanto el apagado enclavado es una premisa. Con D19 abierto y D18 sano puede haber ciclos. Con D18 abierto queda la energía de VPWR y VSYS. Con D18 en corto, D19 puede descargar PWR_EN hacia AN_ON cuando AN_EN está bajo y bloquear el arranque. Probar también D19 en corto, WINB abierto o a masa, R171 abierta, R174 abierta y D17 en corto.
- TPS22810 p. 5 exige bajar de 1,08 V para asegurar corte en todos los ejemplares. Con VBAT a 6,6 V y sin impulso, UV = (6,6/200 + PWR_EN/88,7)/(1/200 + 1/88,7 + 1/10) en kΩ. Para UV < 0,387 V hace falta PWR_EN < 1,064 V nominales. Exigir VOL de U18 más VF de D19 por debajo de ese límite con tolerancias y durante tiempo suficiente para U3. Para D18 comprobar también AN_ON < 1,08 V. TPS3700 pp. 6–7 da VOL hasta 0,25 V en sus condiciones y retardos típicos. No he verificado un VF máximo de C81598 a estas corrientes y temperaturas. Simular pulsos sobre +2V5A de 2,65 a 2,85 V, de 1 a 500 µs, con SW4 pulsado y libre. El umbral mínimo calculado es 2,672 V, unos 122 mV sobre 2,55 V. No basta el pico para saber si dispara.
- D17 en inversa consume corriente de NWIN. A VSYS 3,73 V y AVSS −2,55 V, NWIN ideal 0,477 V y resistencia equivalente 38,85 kΩ. Unos 1,98 µA netos bastan para llegar a 0,400 V. Es el presupuesto, no la fuga real. A VSYS cero con AVSS −2,5 V serían −1,295 V sin D17. Verificar que la protección mantiene NWIN por encima de −0,3 V a unos 24 µA y en frío (TPS3700 p. 5). No tengo curva garantizada de C915628. La fuga inversa de D19 no es la carga normal de PWR_EN si su ánodo está más alto que WINB. Resolver la corriente de OUTB y la de D18 según el estado.
- Prueba §5: con +3V3 a cero, 0,45 V por 1 kΩ a OV3 da solo 0,4006 V (75 || 10 || 100 kΩ), menor que 0,404 V. En PWIN con AVDD cero da 0,4027 V. Usar 0,50 V por 1 kΩ y verificar la tensión en la patilla. NWIN requiere bajar, por ejemplo a 0,35 V medidos con VSYS presente. Comprobar que AN_ON se recupera al retirar la inyección con AN_EN alto, mientras el fallo positivo debe quedar enclavado.

### 2. Pilas

Para banco admito prescindir de otra protección si se controla antes y durante el ensayo que VBAT no supera 5,8 V, incluidos transitorios de conexión. No extrapolar a cualquier NiMH recién cargada. U14 en corto y tensión real superior a 5,8 V ya invalidan el argumento de límite por la fuente. Con 6,6 V y ×6 ya consta el exceso y ×4 no es máximo garantizado. Para liberar el diseño exigir margen demostrado o inhibición independiente. LM2664 p. 4 fija 5,8 V absolutos.

### 3. ESP32 averiado

- Faltan las salidas de U15 hacia U9.21 y U9.22 por R19/R20 de 47 Ω. Ambos OE están a masa. Si el ESP32 fuerza el nivel opuesto, 5,18/47 = 110 mA ideales, sin contar resistencias internas. Con más de 2,35 V en cualquiera de esas resistencias se superan 50 mA. SN74LVC2G125 pp. 5–6 da ±50 mA continuos por salida y alimentación operativa hasta 5,5 V. El máximo absoluto de 6,5 V no resuelve la contención. Medir duración y considerar fallo posterior de U15 hacia MISO y DRDY del ADS.
- Añadir VBAT_SNS por R149 y R10, J4 (TXD0/RXD0), J5 (TRIG_IN) y USB_PIN directamente a U2.12 con R71 de subida. Ensayar cortos a masa y a la alimentación y alimentación externa con el equipo apagado. Mantener conectores de servicio fuera de cualquier uso con personas. El divisor de AN_EN da 4,71 V a 5,18 V y 5,23 V a 5,75 V. Separar ambos casos.

### 4. Inversor y simulación reproducible

Desde hardware/calculos/simulacion ejecuté `python casos_v082_analogica.py` y los .cir generados con libngspice (análisis .tran, sin ejecutar el bloque de escritura). Son modelos del proyecto, no medidas. Completados los 35 casos originales. Reproduzco 5,606 V en f_pos_corto y 5,691 V con ×4. En f_neg_corto_x4 obtengo 5,510 V y AVSS −3,012 V. En f_inv_corto obtengo AVSS +0,303 V en lugar de +0,35 V. En previo_pos_corto llega a +0,094 V.

- C77 es el único condensador directo de VNEG_F a masa en la netlist, 2,2 µF nominales en BOM. El generador deja `CNI NIN CN1 8u`. C76 queda al otro lado de R75. Sustituí 8u por 1.5u como sensibilidad, sin pretender conocer la capacidad efectiva. Con paso máximo 200 ns y fin 19 ms, fallo a 15 ms, obtuve los siguientes extremos hasta 19 ms.

| Caso | Resultado simulado |
|---|---|
| f_inv_corto | AVSS +0,303 V y NIN +0,622 V |
| f_neg_corto | AVDD−AVSS 5,476 V y DVDD−AVSS 5,978 V |
| f_neg_corto_x4 | AVSS −3,004 V, AVDD−AVSS 5,502 V y DVDD−AVSS 6,004 V |
| f_pos_corto | AVDD−AVSS 5,599 V |
| f_pos_corto_x4 | AVDD−AVSS 5,687 V |

No interpretar milivoltios como precisión física. NIN también vulnera el límite positivo de IN del TPS723 (+0,3 V, p. 4). En el ADS1299 los límites son −3 a +0,2 V para AVSS respecto a DGND y 5,5 V entre alimentaciones analógicas (p. 7). DVDD−AVSS se usa aquí para el camino hipotético de avería.

- Probé un diodo en serie entre VNEG_F y VNEG, con ánodo hacia el regulador y cátodo hacia el inversor. Sustituir `RF NEG NIN 4.7` por `RF TMPX NIN 4.7` y `DX TMPX NEG DS`. Conservar D7 y D6. Con CNI 1,5 µF, fin 30 ms y paso máximo 500 ns, f_inv_corto dio máximos de AVSS y NIN de 0 V redondeados. Pero en z_corte y z_peor con RF de 9,7 Ω del caso adverso y el mismo DS, el mínimo de AVSS−NIN entre 9 y 10 ms cae a unos 41 mV. No se garantiza precisión en esas condiciones (TPS723 p. 5). DS es genérico. El diodo tampoco elimina la disipación aguas arriba. No aprobaría añadirlo solo. Comparar un bloqueo de corriente inversa de baja caída y desconexión de la fuente por salida inválida, comprobando la carga residual y los fallos abierto y corto. Revisar también el margen original a 25 mA.

### 5. Nuevo bloqueo de U7 y corriente

El caso f_dig_corto inyecta el corto desde VANA y se salta R147. La netlist conecta U7.1 a DIG_IN (U7I en SPICE). En z_f_dig_corto.cir sustituí `SA VANA DVDD` por `SA U7I DVDD`, CNI de 8u por 1.5u y mantuve la resistencia de fallo de 0,3 Ω y el paso de 200 ns. Repetí con la consigna de BLDO a 3,85 y 3,96 V (extremo usado en tus cálculos). DVDD final a 30 ms da 3,823 y 3,933 V respectivamente. En el segundo, DVDD−AVSS está entre 6,4304 y 6,4306 V de 25 a 30 ms. El límite absoluto de DVDD a DGND es 3,9 V (ADS1299 p. 7). U18 no observa DVDD. Es un contraejemplo en el modelo, sin firmware de corte. Si el daño resultante deja una patilla a DVDD y once retornos a AVSS con una resistencia ya puenteada, el cálculo da 57,2 µA mientras persista. No doy por demostrado ese daño interno. Añadir a la matriz y contrastar con cargas, tolerancias, tiempo de detección y fallo del firmware. No confundir U7 con U4, cuya pérdida del ESP32 se aceptó para banco.

En calculos_v082.py la fila «CON vigilante» usa `tot` de los umbrales estáticos. No incluye el retardo ni el exceso posterior. Con una resistencia de 51 kΩ puenteada y 11 retornos, R = 0,99 × (99,8 + 150,8/11) = 112,374 kΩ. El objetivo de 50 µA corresponde a 5,6187 V. El pico positivo de 5,687 V daría 50,61 µA. El camino hipotético DVDD a AVSS con el ADS dañado y 6,004 V daría 53,43 µA. Con 13 retornos incluso 5,61 V dan 50,87 µA. Son cotas resistivas condicionadas a ese daño y retornos, no corrientes medidas. El modelo no conecta esos cortos al cuerpo ni realimenta su carga. No equiparar un pulso al límite de continua ni declarar incumplimiento normativo. Registrar amplitud, duración, repetición y componente continua con el circuito de medida aplicable.

## Propuesta

Comparar tres resistencias de 62 kΩ por vía frente a las actuales. Con una puenteada, 13 retornos iguales y 6,51 V darían 47,54 µA al −1 %. El ruido térmico de las resistencias subiría un 11,1 % a igual banda. No cubre dos puentes ni otras rutas y exige recalcular BIAS, fugas y rechazo. Mantener sin montar las vías con una única resistencia. Antes de cerrar, demostrar el funcionamiento del corte sin memoria ideal y corregir los ensayos. Solo banco.

Fichas oficiales consultadas

- [TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf), pp. 5–7 y 10–12.
- [TPS22810](https://www.ti.com/lit/ds/symlink/tps22810.pdf), p. 5.
- [TPS723](https://www.ti.com/lit/ds/symlink/tps723.pdf), pp. 4–6 y 27.
- [ADS1299](https://www.ti.com/lit/ds/symlink/ads1299.pdf), p. 7.
- [SN74LVC2G125](https://www.ti.com/lit/ds/symlink/sn74lvc2g125.pdf), pp. 5–6.
- [LM2664](https://www.ti.com/lit/ds/symlink/lm2664.pdf), p. 4.
