
from modules.disks import run_disk_analysis

def main():

    print("\n")
    print("=" * 55)
    print("           PC MEDICINE - DISK ANALYZER")
    print("=" * 55)

    results = run_disk_analysis()

    print("\nRESUMEN")

    print(
        f"Unidades logicas: "
        f"{results['logical_disk_count']}"
    )

    print(
        f"Discos fisicos: "
        f"{results['physical_disk_count']}"
    )

    print(
        f"Unidades criticas: "
        f"{results['critical_count']}"
    )

    print(
        f"Unidades con advertencias: "
        f"{results['warning_count']}"
    )

    print("\nUNIDADES LOGICAS")

    if results["logical_disks"]:

        for disk in results["logical_disks"]:

            print("-" * 55)

            print(f"Unidad: {disk['device']}")
            print(f"Punto de montaje: {disk['mountpoint']}")
            print(f"Sistema de archivos: {disk['filesystem']}")
            print(f"Capacidad total: {disk['total_gb']} GB")
            print(f"Espacio utilizado: {disk['used_gb']} GB")
            print(f"Espacio disponible: {disk['free_gb']} GB")
            print(f"Uso: {disk['percent']}%")
            print(f"Estado: {disk['status']}")

    else:

        print("No se encontraron unidades accesibles.")

    print("\nDISCOS FISICOS")

    if results["physical_disks_success"]:

        if results["physical_disks"]:

            for disk in results["physical_disks"]:

                print("-" * 55)

                print(f"Nombre: {disk['name']}")
                print(f"Tipo: {disk['media_type']}")
                print(f"Capacidad: {disk['size_gb']} GB")
                print(f"Conexión: {disk['bus_type']}")
                print(f"Estado de salud: {disk['health_status']}")
                print(
                    f"Estado operativo: "
                    f"{disk['operational_status']}"
                )

        else:

            print("Windows no informó discos físicos.")

    else:

        print(
            "No se pudo consultar el estado de los discos físicos."
        )

        print(results["physical_disks_error"])

    print("\nACTIVIDAD DE DISCO")

    if results["disk_io"]:

        io = results["disk_io"]

        print(f"Datos leídos: {io['read_mb']} MB")
        print(f"Datos escritos: {io['write_mb']} MB")
        print(f"Operaciones de lectura: {io['read_count']}")
        print(f"Operaciones de escritura: {io['write_count']}")

    else:

        print("No hay información de actividad disponible.")

    print("\nRECOMENDACIONES")

    for recommendation in results["recommendations"]:

        print(f"- {recommendation}")

    print("\n")
    print("=" * 55)
    print("             ANALISIS FINALIZADO")
    print("=" * 55)

if __name__ == "__main__":
    main()