# PinaEEG

EEG de 8 canales: ADS1299 + ESP32, con enlace USB aislado. Fase de diseño: aún no hay KiCad; la BOM es preliminar y el firmware está en saneamiento, sin compilar.

- Documentación en español. Arquitectura en `docs/architecture.md`; decisiones abiertas en `docs/decisiones-abiertas.md`; comprobaciones previas a fabricar en `docs/pcb-audit-checklist.md`.
- No dar por cerrada una decisión marcada como abierta (`D1`, `D2`…) sin que la confirme el autor. Al cerrarla, actualizar ambos documentos.
- No afirmar que algo está probado, verificado o disponible en stock sin evidencia. Contrastar los valores eléctricos con el datasheet vigente.
- Seguridad del paciente primero: ningún camino galvánico entre el dominio del paciente y el host o cargador.
- Firmware en `firmware/esp32_cyton_bridge/`; problemas conocidos en su `AUDITORIA.md`. Actualizarla al corregirlos.
- No subir credenciales WiFi, claves ni datos de EEG de personas.
