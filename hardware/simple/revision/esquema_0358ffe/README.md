# Comprobaciones sobre el esquema 0358ffe

Solo cálculos y simulación. No modifica el esquema. Python 3 y NumPy.

- `arranque2.py`: copia de `arranque.py` de 0358ffe con un estado más del contacto, 2 = NO y NC puenteados.
- `casos.py <arr|c49|puente|c57|fallo|pilas|largo>`: 400 sorteos por caso, semilla fija.
- `estatico.py`: umbrales en las esquinas con SW2 puenteado o C57 en corto.
- `insercion.py`: VBAT desde 0 V. `reinsercion.py` y `pilas64.py`: retirada y reposición.
- `resultados.txt`: salida obtenida.

Salidas del supervisor «ciegas» = abiertas durante los 450 µs máximos de arranque. Es una hipótesis desfavorable: TI solo dice que su estado no es correcto en ese tiempo. Los retardos restantes son típicos y el tope de U3 se supone en 12 V.
