# CLAUDE.md — Reglas de trabajo y auditoría para PinaEEG

## 1. Principio rector: verdad sobre el repositorio
- Trata el repo como **fuente única de verdad**. Si un archivo, pinout, huella, referencia LCSC o comportamiento de firmware no está verificado en el código, en un datasheet o en un informe de `ERC`/`DRC` del repo, márcalo explícitamente como **NO VERIFICADO** o **PENDIENTE**.
- **Nunca** inventes rutas de archivos, números de parte LCSC, rotaciones CPL, IDs de `BoardShim` ni compatibilidades de BrainFlow como hechos probados.

## 2. Reglas de auditoría de firmware (ESP32 + ADS1299)
- **Separación de canales:** Prohibido emitir `Serial.println` / logs de diagnóstico en el mismo UART binario que transmite tramas hacia hosts/parsers cuando el streaming esté activo.
- **Parser y NVS:** Nunca apliques `.toUpperCase()` a comandos que contengan `SSID`, `PASS` o rutas sensibles a mayúsculas/minúsculas. Respeta límites de claves NVS (`Preferences`) y cierra/valida cambios antes de reiniciar.
- **SPI y `DRDY`:** Exige interrupción/cola para `DRDY`, `SPI.beginTransaction()` / `endTransaction()` emparejados, control explícito de `CS`/`START`/`RESET` y comprobación de los bytes de `STATUS` en pruebas de banco.
- **Gestión de radio y modos:** Al cambiar entre USB, WiFi y Bluetooth, documenta y verifica el apagado/liberación de recursos y el manejo de reconexión o desconexión de cliente.
- **BrainFlow:** Distingue siempre entre *formato de paquete* (p. ej. 33 bytes) y *protocolo de transporte/control* del driver. Si propones emular Cyton WiFi o Serial, señala qué comandos o estados exige la versión objetivo.

## 3. Reglas de auditoría de hardware (KiCad + PCBA)
- **Seguridad y aislamiento:** Verifica siempre que el aislamiento galvánico (`ISO7721` o sustituto) no quede puenteado por planos de tierra, serigrafía, conectores compartidos o retornos de carga.
- **Tierras y energía:** Audita explícitamente la separación `AGND` / `DGND`, el punto único de unión (*Net Tie*), los márgenes de *dropout* de LDOs frente a la curva de descarga LiPo y el *keep-out* bajo la antena del ESP32.
- **Fabricación (JLCPCB / PCBA):** No des por válida una BOM sin comprobar disponibilidad real, encapsulado (`TQFP-64`, `QFN`, pasivos) y necesidad de *Global Sourcing*. Antes de recomendar pedido, exige revisar `ERC`, `DRC`, `BOM.csv`, `CPL.csv` y vista previa de rotación (Pin 1).
- **Alcance:** Mantén PinaEEG (8 canales, `ADS1299` + `ESP32` + `ISO7721`) separado de notas sobre `FreeEEG32 alpha2` o descartes como `MCP3208`.

## 4. Formato de respuesta esperado en revisiones
1. **Hallazgos críticos** (seguridad, pérdida de datos, cortocircuitos/ruido, incompatibilidad de protocolo).
2. **Supuestos no verificados** (qué falta comprobar en datasheet o banco).
3. **Cambios mínimos propuestos**

<!-- PENDIENTE: el texto recibido se corta en el punto 3 de la sección 4. -->

## Notas del repositorio
- Documentación en español. Arquitectura en `docs/architecture.md`; decisiones abiertas (`D1`, `D2`…) en `docs/decisiones-abiertas.md`; comprobaciones previas a fabricar en `docs/pcb-audit-checklist.md`.
- No dar por cerrada una decisión abierta sin que la confirme el autor.
- Problemas conocidos del firmware en `firmware/esp32_cyton_bridge/AUDITORIA.md`; actualizarla al corregirlos.
- No subir credenciales WiFi, claves ni datos de EEG de personas.
