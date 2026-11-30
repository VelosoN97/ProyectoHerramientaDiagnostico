
from modules.diagnostics import run_diagnostic

diagnostic = run_diagnostic()

print("\n")
print("=" * 55)
print("PC MEDICINE - DIAGNOSTICO DEL SISTEMA")
print("=" * 55)

print("\nESTADO GENERAL")

print(diagnostic["status"])

for category in ["cpu", "ram", "disk"]:

    result = diagnostic[category]

    print("\n")
    print("-" * 55)

    print(result["component"].upper())

    print("-" * 55)

    print(f"Estado: {result['status']}")

    print(f"Valor: {result['value']}%")

    print(f"Diagnostico: {result['message']}")

    print(
        f"Recomendacion: {result['recommendation']}"
    )

print("\n")
print("=" * 55)
print("PROCESOS CON MAYOR CONSUMO DE RAM")
print("=" * 55)

for process in diagnostic["processes"]:

    print(
        f'{process["name"]} | '
        f'PID: {process["pid"]} | '
        f'RAM: {process["memory_mb"]} MB'
    )

print("\n")
print("=" * 55)
print("RECOMENDACIONES GENERALES")
print("=" * 55)

if diagnostic["recommendations"]:

    for recommendation in diagnostic["recommendations"]:

        print(f"- {recommendation}")

else:

    print("No se detectaron problemas que requieran atencion.")

print("\n")
print("=" * 55)
print("DIAGNOSTICO COMPLETADO")
print("=" * 55)