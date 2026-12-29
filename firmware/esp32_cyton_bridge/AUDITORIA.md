# Auditoría del firmware

Revisión estática del código recibido, que se conserva sin cambios. **No se ha compilado** (falta `config.h`) ni probado en placa. Los puntos sobre registros y tiempos del ADS1299 deben confirmarse con el [datasheet](https://www.ti.com/lit/gpn/ADS1299).

## Bloqueantes

1. **Falta `config.h`.** Debe definir pines, `ADS_SPI_HZ`, `CYTON_PACKET_SIZE`, `MODE_*`, `NVS_*` y `LOG_INFO`.
2. **`BluetoothSerial` no funciona en el ESP32-S3**, que no tiene Bluetooth clásico. Hay que usar un ESP32 clásico o pasar a BLE (D2).
3. **Sin referencia común ni BIAS realimentado.** `CHnSET = 0x60` deja SRB2 abierto y no se activa SRB1: los canales quedan en diferencial. `BIAS_SENSP` y `BIAS_SENSN` no se escriben, así que BIAS no deriva de los electrodos.
4. **Los comandos no son los de Cyton.** Usa `START`/`STOP`, no `b`/`s`/`v`. La trama sí tiene formato Cyton, pero un programa que espere una Cyton no podrá iniciar la captura (D9).

## Importantes

5. **Pérdidas invisibles.** `drdyFlag` es un booleano y el contador solo avanza al enviar: si se pierde una muestra, el receptor no lo detecta. Conviene contar en la interrupción.
6. **`valid_header` no se usa.** Se envían también las lecturas inválidas.
7. **`readStringUntil` puede bloquear hasta 1 s** (tiempo de espera por defecto) si llega una línea sin terminar: unas 250 muestras.
8. **Los comandos solo entran por USB.** En WiFi o Bluetooth no se puede iniciar ni parar la captura sin cable.
9. **Tiempos SPI.** CS sube justo tras el último bit, y los bytes de `WREG` van seguidos. Revisar los tiempos mínimos de CS y decodificación según `ADS_SPI_HZ`.
10. **No se comprueba el ADS1299.** Falta leer el registro ID y releer lo escrito; con el chip ausente, el arranque parece correcto.

## Menores

11. Tras activar la referencia interna no se espera a que se estabilice.
12. `startStream` usa a la vez el pin START y el comando START; elegir uno.
13. `SET_WIFI` no admite SSID con espacios ni redes abiertas.
14. No hay comando para cambiar `hostPort`, aunque se lee de NVS.
15. Si la WiFi se corta, los paquetes se descartan sin aviso.
16. La contraseña WiFi se guarda en NVS sin cifrado explícito.

## Correcto en la revisión

- Trama de 33 bytes: `0xA0`, contador, 24 bytes de canales (MSB primero), 6 AUX a cero y `0xC0`.
- `CONFIG1 = 0x96` (250 SPS), ganancia 24 y SPI en modo 1.
- `INFO` no muestra la contraseña.
