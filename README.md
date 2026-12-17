# PySatLink

Simulador en Python de lanzamiento orbital y enlace de comunicaciones para un CubeSat (Entrega L3, Fundamentos de Ingenieria de Software - UAB).

## Integrantes

- Hugo Jimenez Silva (NIU: 1794688)
- Alejandro García Henche (NIU: 1789394)
- Marko Chukino Oliynyk (NIU: 1757219)

## Archivos del proyecto

- `main.py`: menu principal por consola y ejecucion de la Fase 1 y Fase 2.
- `entidades.py`: clases `Cohete`, `Satelite` y `EstacionTerrena`.
- `telecomunicaciones.py`: clase `EnlaceRF` (calculo de FSPL, SNR y modulacion).
- `persistencia.py`: clase `GestorFicheros` para leer el JSON y guardar los CSV.
- `mision.json`: datos iniciales de la simulacion.
- `test_pysatlink.py`: pruebas unitarias con `unittest`.
- `resultados_fase1.csv` y `resultados_fase2.csv`: salidas generadas al ejecutar las simulaciones.

## Ejecucion

Para iniciar el programa:

```bash
python main.py
```

Para lanzar las pruebas unitarias:

```bash
python -m unittest test_pysatlink.py
```
