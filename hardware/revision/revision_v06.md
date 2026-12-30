# Revisión interna de la v0.6 (30-12-2026)

La ha hecho la misma IA que hizo el diseño: **no cuenta como revisión independiente.** Se ha releído la lista completa de conexiones (anexo B de `PinaEEG_revision_v06.md`) sin reabrir todas las fichas.

**No se ha encontrado ningún fallo que impida fabricar.**

| Hallazgo | Gravedad | Estado |
|---|---|---|
| Polaridad del conector de la batería sin confirmar: el dibujo de la ficha no numera las patillas | Importante | Pedir el plano al vendedor |
| La protección contra batería al revés no cubre un cambio inmediato: hasta -4 V en U3, que admite -0,3 V | Importante para U3; no afecta al aislamiento | Conector polarizado y espera de 10 s. Preguntado a los revisores |
| U3 deja de cargar sin NTC (ficha), pero no consta si sigue aplicando la corriente de detección de cortocircuito | Por comprobar | Medir `VBAT` sin batería y con cargador |
| Carga permitida de 0,5 a 51 °C; la batería pide 10 a 45 °C | Menor | Manual o cambio de batería |
| El USB de carga no tiene protección contra picos; C92 está previsto sin montar | Menor | Medir al enchufar |

Comprobaciones: ERC sin infracciones, verificador correcto y 23 de 23 fallos provocados detectados.

Siguen sin resolver: frecuencia de U4 y U11 cerca de la del modulador del ADS1299, conmutación de U13, fuga real de los protectores, AVDD a -0,29 V al encender y separación de masas.
