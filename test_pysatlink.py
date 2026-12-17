import csv
import unittest
from pathlib import Path

from entidades import Cohete, Satelite
from persistencia import GestorFicheros
from telecomunicaciones import EnlaceRF


class TestPySatLink(unittest.TestCase):
    def setUp(self):
        self.csv_prueba = Path("prueba_temporal.csv")

    def tearDown(self):
        if self.csv_prueba.exists():
            self.csv_prueba.unlink()

    def test_calcular_fspl(self):
        enlace = EnlaceRF(1000.0, 30.0, -110.0, 4.0, 8.0)
        # Para 100 km y 1000 MHz: 20*2 + 20*3 + 32.44 = 132.44 dB
        fspl = enlace.calcular_fspl(100.0)
        self.assertAlmostEqual(fspl, 132.44, places=2)

    def test_seleccionar_modulacion(self):
        enlace = EnlaceRF(2200.0, 30.0, -112.0, 4.0, 8.0)
        self.assertEqual(enlace.seleccionar_modulacion(3.9), "Sin conexión")
        self.assertEqual(enlace.seleccionar_modulacion(4.0), "BPSK")
        self.assertEqual(enlace.seleccionar_modulacion(7.9), "BPSK")
        self.assertEqual(enlace.seleccionar_modulacion(8.0), "QPSK")

    def test_bateria_no_supera_limites(self):
        sat = Satelite(10.0, 5.0, 20.0, 15.0, 5.0)
        sat.cargar_bateria(2.0)
        self.assertEqual(sat.bateria_actual, 10.0)

        sat.descargar_bateria(5.0, radio_encendida=True)
        self.assertEqual(sat.bateria_actual, 0.0)

    def test_modo_seguro_bateria(self):
        sat = Satelite(10.0, 2.5, 10.0, 2.0, 4.0)
        self.assertFalse(sat.modo_seguro)

        sat.descargar_bateria(0.5)
        self.assertLess(sat.porcentaje_bateria(), 20.0)
        self.assertTrue(sat.modo_seguro)

        sat.cargar_bateria(0.3)
        self.assertGreaterEqual(sat.porcentaje_bateria(), 30.0)
        self.assertFalse(sat.modo_seguro)

    def test_validacion_errores(self):
        with self.assertRaises(ValueError):
            Cohete(-500.0, 1000.0, 50000.0, 10.0)

        with self.assertRaises(ValueError):
            EnlaceRF(0.0, 30.0, -110.0, 4.0, 8.0)

    def test_cargar_mision_json(self):
        datos = GestorFicheros.cargar_mision("mision.json")
        self.assertIn("cohete", datos)
        self.assertIn("satelite", datos)
        self.assertIn("enlace_rf", datos)
        self.assertIn("estacion_terrena", datos)
        self.assertIn("simulacion", datos)

    def test_guardar_csv(self):
        GestorFicheros.guardar_csv(self.csv_prueba, ["ColA", "ColB"], [[1, "OK"], [2, "BPSK"]])
        self.assertTrue(self.csv_prueba.exists())

        with open(self.csv_prueba, "r", encoding="utf-8", newline="") as f:
            filas = list(csv.reader(f))

        self.assertEqual(filas[0], ["ColA", "ColB"])
        self.assertEqual(filas[1], ["1", "OK"])
        self.assertEqual(filas[2], ["2", "BPSK"])

    def test_actualizar_posicion_cohete(self):
        cohete = Cohete(1000.0, 500.0, 30000.0, 10.0)
        cohete.actualizar_posicion(1.0)
        self.assertGreater(cohete.altitud, 0.0)
        self.assertGreater(cohete.velocidad, 0.0)
        self.assertEqual(cohete.combustible, 490.0)


if __name__ == "__main__":
    unittest.main()
