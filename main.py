from entidades import Cohete, EstacionTerrena, Satelite
from persistencia import GestorFicheros
from telecomunicaciones import EnlaceRF


def cargar_datos(ruta_json):
    try:
        return GestorFicheros.cargar_mision(ruta_json)
    except (FileNotFoundError, ValueError) as e:
        print("Error cargando mision.json:", e)
        return None


def ejecutar_fase_1(ruta_json="mision.json", ruta_csv="resultados_fase1.csv"):
    datos = cargar_datos(ruta_json)
    if datos is None:
        return

    try:
        c = datos["cohete"]
        est = datos["estacion_terrena"]
        rf = datos["enlace_rf"]
        sim = datos["simulacion"]

        cohete = Cohete(
            c["masa_seca"],
            c["combustible"],
            c["empuje"],
            c["consumo_combustible"],
            c["altitud"],
            c["velocidad"],
        )
        estacion = EstacionTerrena(
            est["nombre"],
            est["latitud"],
            est["longitud"],
            est["ganancia_antena"],
        )
        enlace = EnlaceRF(
            rf["frecuencia"],
            rf["pt"],
            rf["ruido_fondo"],
            rf["umbral_snr"],
            rf["umbral_qpsk"],
            rf.get("ganancia_tx", 0.0),
        )

        duracion = int(sim["duracion_fase1_s"])
        dt = float(sim["dt_fase1_s"])
        vel_horiz = float(sim["velocidad_horizontal_km_s"])
    except (KeyError, TypeError, ValueError) as e:
        print("Datos invalidos en el JSON para la Fase 1:", e)
        return

    print(f"\n--- FASE 1: Lanzamiento ({estacion.nombre}) ---")
    cabeceras = ["Tiempo", "Altitud", "Distancia", "FSPL", "SNR", "Estado"]
    filas = []

    estado_anterior = None
    aviso_combustible = False
    segundos_blackout = 0

    for paso in range(1, duracion + 1):
        tiempo = paso * dt
        cohete.actualizar_posicion(dt)

        if cohete.combustible == 0.0 and not aviso_combustible:
            print(f"  [t={int(tiempo)}s] Se ha agotado el combustible.")
            aviso_combustible = True

        altitud_km = cohete.altitud / 1000.0
        desplazamiento_km = tiempo * vel_horiz
        distancia_km = estacion.calcular_distancia(altitud_km, desplazamiento_km)

        fspl = enlace.calcular_fspl(distancia_km)
        snr = enlace.calcular_snr(distancia_km, estacion.ganancia_antena)
        estado = enlace.seleccionar_modulacion(snr)

        if estado != estado_anterior:
            if estado == "Sin conexión":
                print(f"  [t={int(tiempo)}s] Alerta de blackout (SNR = {snr:.2f} dB).")
            elif estado_anterior is not None:
                print(f"  [t={int(tiempo)}s] Cambio de modulacion: {estado_anterior} -> {estado}")
            estado_anterior = estado

        if estado == "Sin conexión":
            segundos_blackout += 1

        filas.append([
            round(tiempo, 2),
            round(altitud_km, 2),
            round(distancia_km, 2),
            round(fspl, 2),
            round(snr, 2),
            estado,
        ])

    try:
        GestorFicheros.guardar_csv(ruta_csv, cabeceras, filas)
    except OSError as e:
        print("Error al guardar el CSV:", e)
        return

    print("\nResumen Fase 1:")
    print(f"  Altitud final: {cohete.altitud / 1000.0:.2f} km")
    print(f"  Velocidad final: {cohete.velocidad:.2f} m/s")
    print(f"  Tiempo en blackout: {segundos_blackout} s")
    print(f"  Resultados guardados en {ruta_csv}")


def ejecutar_fase_2(ruta_json="mision.json", ruta_csv="resultados_fase2.csv"):
    datos = cargar_datos(ruta_json)
    if datos is None:
        return

    try:
        sat = datos["satelite"]
        est = datos["estacion_terrena"]
        rf = datos["enlace_rf"]
        sim = datos["simulacion"]

        satelite = Satelite(
            sat["capacidad_bateria"],
            sat["bateria_actual"],
            sat["potencia_solar"],
            sat["consumo_base"],
            sat["consumo_radio"],
        )
        estacion = EstacionTerrena(
            est["nombre"],
            est["latitud"],
            est["longitud"],
            est["ganancia_antena"],
        )
        enlace = EnlaceRF(
            rf["frecuencia"],
            rf["pt"],
            rf["ruido_fondo"],
            rf["umbral_snr"],
            rf["umbral_qpsk"],
            rf.get("ganancia_tx", 0.0),
        )

        num_orbitas = int(sim["num_orbitas"])
        min_orbita = int(sim["minutos_por_orbita"])
        min_eclipse = int(sim["minutos_eclipse"])
        altitud_km = float(sim["altitud_orbita_km"])
        inicio_pasada = int(sim["inicio_pasada_min"])
        fin_pasada = int(sim["fin_pasada_min"])
        paso_horiz = float(sim["paso_horizontal_pasada_km"])
        tasa_bpsk = float(sim["tasa_bpsk_mb_min"])
        tasa_qpsk = float(sim["tasa_qpsk_mb_min"])
    except (KeyError, TypeError, ValueError) as e:
        print("Datos invalidos en el JSON para la Fase 2:", e)
        return

    print(f"\n--- FASE 2: Orbita LEO ({estacion.nombre}) ---")
    cabeceras = ["Orbita", "Minuto", "Bateria", "Modulacion", "Datos_Descargados"]
    filas = []

    minuto_cenit = (inicio_pasada + fin_pasada) / 2.0
    datos_descargados = 0.0
    horas_min = 1.0 / 60.0

    for orbita in range(1, num_orbitas + 1):
        mod_anterior = None
        for minuto in range(1, min_orbita + 1):
            en_sol = minuto > min_eclipse
            en_pasada = inicio_pasada <= minuto <= fin_pasada
            estaba_en_seguro = satelite.modo_seguro

            if satelite.modo_seguro:
                modulacion = "Modo Seguro"
                radio_on = False
            elif not en_pasada:
                modulacion = "Sin conexión"
                radio_on = False
            else:
                desplazamiento = abs(minuto - minuto_cenit) * paso_horiz
                distancia = estacion.calcular_distancia(altitud_km, desplazamiento)
                snr = enlace.calcular_snr(distancia, estacion.ganancia_antena)
                modulacion = enlace.seleccionar_modulacion(snr)

                if modulacion == "BPSK":
                    radio_on = True
                    datos_descargados += tasa_bpsk
                elif modulacion == "QPSK":
                    radio_on = True
                    datos_descargados += tasa_qpsk
                else:
                    radio_on = False

            if en_pasada and modulacion != mod_anterior:
                print(f"  [Orbita {orbita}, min {minuto}] Enlace: {modulacion}")
            mod_anterior = modulacion

            if en_sol:
                satelite.cargar_bateria(horas_min)
            satelite.descargar_bateria(horas_min, radio_on)

            if not estaba_en_seguro and satelite.modo_seguro:
                print(
                    f"  [Orbita {orbita}, min {minuto}] Bateria baja "
                    f"({satelite.porcentaje_bateria():.1f}%): entra en Modo Seguro."
                )
            elif estaba_en_seguro and not satelite.modo_seguro:
                print(f"  [Orbita {orbita}, min {minuto}] Bateria recuperada, sale de Modo Seguro.")

            filas.append([
                orbita,
                minuto,
                round(satelite.bateria_actual, 2),
                modulacion,
                round(datos_descargados, 2),
            ])

    try:
        GestorFicheros.guardar_csv(ruta_csv, cabeceras, filas)
    except OSError as e:
        print("Error al guardar el CSV:", e)
        return

    print("\nResumen Fase 2:")
    print(f"  Bateria final: {satelite.bateria_actual:.2f} Wh ({satelite.porcentaje_bateria():.1f}%)")
    print(f"  Modo Seguro activo: {satelite.modo_seguro}")
    print(f"  Total descargado: {datos_descargados:.2f} MB")
    print(f"  Resultados guardados en {ruta_csv}")


def mostrar_menu():
    print("\n=== PySatLink ===")
    print("1. Ejecutar Fase 1 (Lanzamiento y telemetria)")
    print("2. Ejecutar Fase 2 (Orbita LEO, bateria y modulacion)")
    print("3. Salir")


def main():
    while True:
        mostrar_menu()
        try:
            opcion = int(input("Elige una opcion: "))
        except ValueError:
            print("Introduce un numero valido (1, 2 o 3).")
        else:
            if opcion == 1:
                ejecutar_fase_1()
            elif opcion == 2:
                ejecutar_fase_2()
            elif opcion == 3:
                print("Saliendo del simulador.")
                break
            else:
                print("Opcion no valida. Elige entre 1 y 3.")


if __name__ == "__main__":
    main()
