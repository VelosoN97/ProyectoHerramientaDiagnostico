from modules.blue_screen import run_blue_screen_analysis

def main():

    print("\n")
    print("=" * 55)
    print("          PC MEDICINE - ANALISIS BLUE SCREEN")
    print("=" * 55)

    results = run_blue_screen_analysis(days=90)

    print("\nPERIODO ANALIZADO")
    print(f"Últimos {results['days_analyzed']} días")

    if not results["success"]:

        print("\nERROR AL CONSULTAR WINDOWS")
        print(results["error"])

    else:

        print("\nRESUMEN DE EVENTOS")

        print(
            f"Eventos BugCheck: "
            f"{results['bugcheck_count']}"
        )

        print(
            f"Reinicios inesperados: "
            f"{results['unexpected_shutdown_count']}"
        )

        print(
            f"Total de eventos relacionados: "
            f"{results['total_events']}"
        )

        print("\nDETALLES DE PANTALLAZOS AZULES")

        if results["bugcheck_events"]:

            for event in results["bugcheck_events"]:

                print("-" * 55)

                print(f"Fecha: {event['date']}")
                print(f"ID del evento: {event['event_id']}")
                print(f"Origen: {event['provider']}")

                print("Mensaje:")
                print(event["message"])

        else:

            print("No se encontraron eventos BugCheck.")

        print("\nREINICIOS INESPERADOS")

        if results["unexpected_shutdowns"]:

            for event in results["unexpected_shutdowns"]:

                print("-" * 55)

                print(f"Fecha: {event['date']}")
                print(f"ID del evento: {event['event_id']}")
                print(f"Origen: {event['provider']}")

        else:

            print("No se encontraron eventos Kernel-Power 41.")

    print("\nARCHIVOS DE VOLCADO DE MEMORIA")

    if results["dump_files"]:

        for dump in results["dump_files"]:

            print("-" * 55)
            print(f"Archivo: {dump['name']}")
            print(f"Fecha: {dump['date']}")
            print(f"Tamaño: {dump['size_mb']} MB")
            print(f"Ubicación: {dump['path']}")

    else:

        print("No se encontraron archivos .dmp en las ubicaciones revisadas.")

    print("\nRECOMENDACIONES")

    for recommendation in results["recommendations"]:
        print(f"- {recommendation}")

    print("\n")
    print("=" * 55)
    print("             ANALISIS FINALIZADO")
    print("=" * 55)

if __name__ == "__main__":
    main()