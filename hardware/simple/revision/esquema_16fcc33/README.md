# Revisión del esquema 16fcc33

Material de revisión. No cambia el esquema. Todo es análisis y simulación, sin medidas.

- `comparar_redes.py antes.xml despues.xml`: piezas, valores, huellas y redes que cambian entre dos netlists `kicadxml`.
- `caminos.py full.xml`: uniones entre U5/U6 y el resto con JP1–JP3 abiertos. Salida en `caminos.txt`.
- `contacto_malo.py <V>`: arranque con resistencia de contacto añadida a las dos ramas de SW2. Salida en `contacto_malo.txt`. Requiere NumPy.
- `arranque2.py` y `casos.py`: copias sin cambios de `esquema_0358ffe/`, para poder ejecutar lo anterior aquí.
