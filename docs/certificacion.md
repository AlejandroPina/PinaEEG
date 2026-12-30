# Certificación médica futura

**No es prioridad ahora.** Resumen para no tomar decisiones que la bloqueen. No es asesoramiento legal.

## Qué cambia

Lo que convierte el equipo en producto sanitario es la **finalidad prevista** que declara el fabricante. Si se anuncia para diagnosticar, tratar o vigilar una enfermedad, se aplica el [Reglamento (UE) 2017/745 (MDR)](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32017R0745). Un aviso de «solo investigación» no sirve si el resto del material promete un uso clínico.

La clase probable de un EEG de diagnóstico es **IIa** ([regla 10](https://zechmeister-solutions.com/en/blog/mdr-rule-10-active-diagnostic)), lo que exige un organismo notificado. El neurofeedback terapéutico podría clasificarse por otras reglas. Lo debe confirmar un especialista.

## Qué haría falta

| Bloque | Norma o requisito |
|---|---|
| Sistema de calidad | ISO 13485 |
| Gestión de riesgos | ISO 14971 |
| Seguridad eléctrica | IEC 60601-1 |
| Compatibilidad electromagnética | IEC 60601-1-2 |
| Requisitos propios del EEG | IEC 80601-2-26 |
| Software, incluida PinaBioNeuro si forma parte del producto | IEC 62304 |
| Usabilidad | IEC 62366-1 |
| Contacto con la piel | ISO 10993, si se suministran electrodos |
| Otros | Evaluación clínica, documentación técnica, responsable de cumplimiento, seguimiento tras la venta |

## Coste orientativo

Cifras publicadas por consultoras, **no presupuestos**. Se contradicen entre sí.

| Partida | Rango |
|---|---|
| Ensayos IEC 60601-1 | 5.000 a 45.000 € |
| Ensayos de compatibilidad electromagnética | 3.500 a 25.000 € |
| Organismo notificado, clase IIa | 10.000 a 40.000 € |
| ISO 13485 | 15.000 a 60.000 € |
| **Total clase IIa** | **32.000 a 150.000 €** |

Además hay costes anuales de auditoría y mantenimiento. Fuentes: [Zechmeister](https://zechmeister-solutions.com/en/blog/electrical-safety-costs-iec-60601-1), [EUcertify](https://eucertify.com/ce-marking-cost-medical-device/), [MedDeviceGuide](https://meddeviceguide.com/blog/ce-marking-cost-medical-devices-guide), [Megacert](https://www.megacert.net/blog/mdr-compliance-cost).

## Vender sin uso médico también tiene requisitos

Para vender equipos terminados en la UE hace falta marcado CE aunque no sean médicos: al menos Directiva de equipos de radio (por el Bluetooth) y RoHS, más las obligaciones sobre residuos y baterías. Usar un módulo ESP32-S3 ya certificado reduce ensayos, pero no los elimina. Hay que confirmarlo antes de la primera venta, también si se vende como kit o placa.

## Qué se hace ya

- Aislamiento del USB de datos con un componente reforzado, y sin conexión de carga. El equipo completo tendría que ensayarse igualmente.
- Registro de decisiones, versiones y cálculos en este repositorio.
- Nada de afirmaciones clínicas en la documentación.
- Corriente en los electrodos limitada por resistencias; falta medirla (ver [`seguridad_electrodos.md`](seguridad_electrodos.md)).
