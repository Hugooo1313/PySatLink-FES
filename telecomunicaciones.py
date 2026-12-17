import math


class EnlaceRF:
    def __init__(self, frecuencia, pt, ruido_fondo, umbral_snr, umbral_qpsk, ganancia_tx=0.0):
        if frecuencia <= 0:
            raise ValueError("La frecuencia debe ser mayor que cero")
        if umbral_qpsk < umbral_snr:
            raise ValueError("El umbral QPSK no puede ser menor que el umbral minimo de SNR")

        self.frecuencia = float(frecuencia)    # MHz
        self.pt = float(pt)                    # dBm
        self.ruido_fondo = float(ruido_fondo)  # dBm
        self.umbral_snr = float(umbral_snr)    # dB
        self.umbral_qpsk = float(umbral_qpsk)  # dB
        self.ganancia_tx = float(ganancia_tx)  # dBi

    def calcular_fspl(self, distancia_km):
        if distancia_km < 0:
            raise ValueError("La distancia no puede ser negativa")

        # Minimo de 1 m (0.001 km) para evitar log10(0) cuando el cohete esta en la rampa
        if distancia_km < 0.001:
            distancia_km = 0.001

        return 20 * math.log10(distancia_km) + 20 * math.log10(self.frecuencia) + 32.44

    def calcular_snr(self, distancia_km, ganancia_rx):
        fspl = self.calcular_fspl(distancia_km)
        return self.pt + self.ganancia_tx + ganancia_rx - fspl - self.ruido_fondo

    def seleccionar_modulacion(self, snr):
        if snr < self.umbral_snr:
            return "Sin conexión"
        elif snr < self.umbral_qpsk:
            return "BPSK"
        else:
            return "QPSK"
