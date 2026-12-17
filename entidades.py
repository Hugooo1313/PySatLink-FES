import math


class Cohete:
    def __init__(self, masa_seca, combustible, empuje, consumo_combustible, altitud=0.0, velocidad=0.0):
        if masa_seca <= 0:
            raise ValueError("La masa seca debe ser mayor que cero")
        if combustible < 0:
            raise ValueError("El combustible no puede ser negativo")
        if empuje < 0:
            raise ValueError("El empuje no puede ser negativo")
        if consumo_combustible < 0:
            raise ValueError("El consumo de combustible no puede ser negativo")
        if altitud < 0:
            raise ValueError("La altitud inicial no puede ser negativa")

        self.masa_seca = float(masa_seca)       # kg
        self.combustible = float(combustible)   # kg
        self.empuje = float(empuje)             # N
        self.consumo_combustible = float(consumo_combustible)  # kg/s
        self.altitud = float(altitud)           # m
        self.velocidad = float(velocidad)       # m/s

    def actualizar_posicion(self, dt):
        if dt <= 0:
            raise ValueError("dt debe ser mayor que cero")

        g = 9.81
        masa_total = self.masa_seca + self.combustible

        if self.combustible > 0:
            empuje_actual = self.empuje
            self.combustible -= self.consumo_combustible * dt
            if self.combustible < 0:
                self.combustible = 0.0
        else:
            empuje_actual = 0.0

        peso = masa_total * g
        aceleracion = (empuje_actual - peso) / masa_total
        self.velocidad += aceleracion * dt
        self.altitud += self.velocidad * dt

        if self.altitud < 0:
            self.altitud = 0.0
            if self.velocidad < 0:
                self.velocidad = 0.0


class Satelite:
    def __init__(self, capacidad_bateria, bateria_actual, potencia_solar, consumo_base, consumo_radio, modo_seguro=False):
        if capacidad_bateria <= 0:
            raise ValueError("La capacidad de la bateria debe ser mayor que cero")
        if bateria_actual < 0 or bateria_actual > capacidad_bateria:
            raise ValueError("La bateria actual debe estar entre 0 y la capacidad maxima")
        if potencia_solar < 0 or consumo_base < 0 or consumo_radio < 0:
            raise ValueError("La potencia solar y los consumos no pueden ser negativos")

        self.capacidad_bateria = float(capacidad_bateria)  # Wh
        self.bateria_actual = float(bateria_actual)        # Wh
        self.potencia_solar = float(potencia_solar)        # W
        self.consumo_base = float(consumo_base)            # W
        self.consumo_radio = float(consumo_radio)          # W
        self.modo_seguro = bool(modo_seguro)

        if self.porcentaje_bateria() < 20.0:
            self.modo_seguro = True

    def porcentaje_bateria(self):
        return (self.bateria_actual / self.capacidad_bateria) * 100.0

    def cargar_bateria(self, horas):
        if horas < 0:
            raise ValueError("Las horas no pueden ser negativas")

        self.bateria_actual += self.potencia_solar * horas
        if self.bateria_actual > self.capacidad_bateria:
            self.bateria_actual = self.capacidad_bateria

        # Sale de modo seguro al superar el 30%
        if self.porcentaje_bateria() >= 30.0:
            self.modo_seguro = False

    def descargar_bateria(self, horas, radio_encendida=False):
        if horas < 0:
            raise ValueError("Las horas no pueden ser negativas")

        consumo = self.consumo_base
        if radio_encendida and not self.modo_seguro:
            consumo += self.consumo_radio

        self.bateria_actual -= consumo * horas
        if self.bateria_actual < 0:
            self.bateria_actual = 0.0

        if self.porcentaje_bateria() < 20.0:
            self.modo_seguro = True


class EstacionTerrena:
    def __init__(self, nombre, latitud, longitud, ganancia_antena):
        self.nombre = str(nombre)
        self.latitud = float(latitud)
        self.longitud = float(longitud)
        self.ganancia_antena = float(ganancia_antena)  # dBi

    def calcular_distancia(self, altitud_km, desplazamiento_horizontal_km):
        if altitud_km < 0 or desplazamiento_horizontal_km < 0:
            raise ValueError("Las distancias no pueden ser negativas")

        return math.sqrt(altitud_km ** 2 + desplazamiento_horizontal_km ** 2)
