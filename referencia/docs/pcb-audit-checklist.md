# Lista de comprobación de la PCB

Nada está verificado todavía. Marcar cada punto solo con evidencia (cálculo, informe o medida). Las referencias `Dn` están en [`decisiones-abiertas.md`](decisiones-abiertas.md).

## 1. Antes del esquema

- [ ] Decisiones D1, D2, D4, D5 y D6 cerradas.
- [ ] Valores contrastados con los datasheets vigentes.

## 2. Seguridad del paciente

- [ ] Sin continuidad entre `GND_USB` y `AGND`/`DGND`.
- [ ] Ninguna pista, plano, blindaje ni conector puentea la barrera de aislamiento.
- [ ] Distancias de fuga y separación definidas según la norma aplicable y respetadas en la PCB.
- [ ] Encapsulado del aislador elegido según la tensión de aislamiento necesaria.
- [ ] Comportamiento seguro durante la carga (D4).
- [ ] Corriente por electrodo calculada en fallo único, incluida la salida BIAS. Con 1 kΩ en serie y 5 V, el límite teórico es de 5 mA: revisar la resistencia.

## 3. Alimentación

- [ ] AVDD – AVSS entre 4,75 y 5,25 V en todo el rango de descarga de la LiPo.
- [ ] DVDD entre 1,8 y 3,6 V, y secuencia de encendido conforme al datasheet.
- [ ] Margen de los LDO con batería baja y picos de WiFi del ESP32.
- [ ] Ruido del elevador filtrado antes del rail analógico.
- [ ] Desacoplos junto a los pines y Net Tie AGND/DGND en un único punto.

## 4. Front-end

- [ ] Conexión del electrodo y de SRB2 comprobada en ambos modos (D6).
- [ ] TVS de baja fuga y baja capacidad junto al conector.
- [ ] Condensadores de entrada C0G/NP0.

## 5. Digital

- [ ] Resistencias serie en SCLK y MOSI.
- [ ] Pines de arranque del ESP32 sin conflictos; RESET y BOOT accesibles.
- [ ] UART cruzada correctamente a través del ISO7721 (TX→RX en ambos sentidos).
- [ ] USB-C con 5,1 kΩ en CC1 y CC2, y protección ESD en D+/D−.

## 6. ERC / DRC y trazado

- [ ] ERC sin errores; exclusiones justificadas.
- [ ] DRC con las reglas del fabricante.
- [ ] Zona libre de cobre bajo la antena, y ESP32 alejado del front-end.
- [ ] Plano de GND continuo bajo las entradas EEG.

## 7. Antes de encargar el montaje

- [ ] BOM con referencias exactas, stock comprobado y fecha.
- [ ] Huellas contrastadas con los datasheets.
- [ ] Orientación y pin 1 revisados en el fichero de posiciones.
- [ ] Gerber revisados en un visor independiente.

## 8. Pruebas de banco (sin personas)

- [ ] Raíles medidos antes de montar o alimentar el ADS1299.
- [ ] Lectura del registro ID del ADS1299.
- [ ] Ruido con entradas en cortocircuito y señal de test interna.
- [ ] Aislamiento medido.
- [ ] Transmisión prolongada sin pérdida de tramas.
