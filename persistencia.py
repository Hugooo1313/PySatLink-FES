import csv
import json
from pathlib import Path


class GestorFicheros:
    @staticmethod
    def cargar_mision(ruta_json):
        ruta = Path(ruta_json)
        try:
            with open(ruta, "r", encoding="utf-8") as fichero:
                return json.load(fichero)
        except FileNotFoundError:
            raise FileNotFoundError(f"No se encuentra el fichero: {ruta}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Error al leer el JSON: {e}")

    @staticmethod
    def guardar_csv(ruta_csv, cabeceras, filas):
        ruta = Path(ruta_csv)
        with open(ruta, "w", encoding="utf-8", newline="") as fichero:
            escritor = csv.writer(fichero)
            escritor.writerow(cabeceras)
            for fila in filas:
                escritor.writerow(fila)
