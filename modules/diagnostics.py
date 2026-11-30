import psutil
import time

def get_cpu_diagnosis():
    """
    Analiza el porcentaje de uso del procesador.
    """
    usage = psutil.cpu_percent(interval=1)

    if usage >= 95:
        return {
            "component": "Procesador",
            "status": "CRITICO",
            "value": usage,
            "message": "El procesador presenta un uso extremadamente elevado.",
            "recommendation": "Revisa los procesos activos y cierra aplicaciones que no estés utilizando."
        }

    elif usage >= 85:
        return {
            "component": "Procesador",
            "status": "ADVERTENCIA",
            "value": usage,
            "message": "El procesador presenta un uso elevado.",
            "recommendation": "Comprueba que aplicaciones están consumiendo recursos."
        }

    return {
        "component": "Procesador",
        "status": "NORMAL",
        "value": usage,
        "message": "El uso del procesador se encuentra dentro de los niveles normales.",
        "recommendation": "No se requieren acciones por el momento."        
    }

def get_ram_diagnosis():
    """
    Analiza el consumo de memoria RAM.
    """
    memory = psutil.virtual_memory()

    percentage = memory.percent
    available_gb = round(
        memory.available / (1024 ** 3), 2
    )

    if percentage >= 95 or available_gb < 0.5:

        status = "CRITICO"
        message = "La memoria RAM está practicamente saturada."
        recommendation = (
            "Revisa los procesos que más memoria consumen. "
            "Cierra aplicaciones innecesarias."
        )

    elif percentage >= 85 or available_gb < 1:

        status = "ADVERTENCIA"
        message = "El consumo de memoria RAM es elevado."
        recommendation = (
            "Identifica las aplicaciones que consumen más RAM "
            "y evalúa cerrar las que no necesitas."
        )

    else:

        status = "NORMAL"
        message = "La memoria RAM dispone de recursos suficientes."
        recommendation = "No se requieren acciones por el momento."

    return {
        "component": "Memoria RAM",
        "status": status,
        "value": percentage,
        "available_gb": available_gb,
        "message": message,
        "recommendation": recommendation
    } 

def get_disk_diagnosis(path="C:\\"):
     """
    Analiza el espacio disponible en el almacenamiento.
    """
     disk = psutil.disk_usage(path)

     percentage = disk.percent

     free_gb = round(
         disk.free / (1024 ** 3), 2
     )

     if percentage >= 95:

         status = "CRITICO"
         message = "El almacenamiento está practicamente lleno."
         recommendation = (
             "Libera espacio eliminando archivos innecesarios "
             "o trasladando información a otra unidad."
         )

     elif percentage >= 85:

         status = "ADVERTENCIA"
         message = "El almacenamiento tiene poco espacio disponible."
         recommendation = (
             "Revisa archivos grandes y programas que ya no utilizas."
         )

     else:

         status = "NORMAL"
         message = "El almacenamiento dispone de espacio suficiente."
         recommendation = "No se requieren acciones por el momento."

     return {
         "component": "Almacenamiento",
         "status": status,
         "value": percentage,
         "free_gb": free_gb,
         "message": message,
         "recommendation": recommendation
     }


def get_process_diagnosis(limit=10):

    """
    Identifica los procesos que mas memoria RAM consumen.
    """

    processes = []

    for process in psutil.process_iter(
        ["pid", "name"]
    ):

        try:

            # Obtener informacion del proceso

            information = process.info

            # Obtener consumo real de memoria

            memory_info = process.memory_info()

            memory_mb = round(
                memory_info.rss / (1024 ** 2), 2
            )

            processes.append({
                "pid": information["pid"],
                "name": information["name"] or "Desconocido",
                "memory_mb": memory_mb
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):

            continue

    # IMPORTANTE: ESTO VA FUERA DEL FOR

    processes.sort(
        key=lambda process: process["memory_mb"],
        reverse=True
    )

    return processes[:limit]


def get_overall_status(results):
    """
    Determina el estado general del equipo.
    """
    statuses = [
        result["status"]
        for result in results
    ]

    if "CRITICO" in statuses:
        return "CRITICO"

    if "ADVERTENCIA" in statuses:
        return "ADVERTENCIA"

    return "NORMAL"

def run_diagnostic():
    """
    Ejecuta el diagnóstico general del computador.
    """
    cpu = get_cpu_diagnosis()
    ram = get_ram_diagnosis()
    disk = get_disk_diagnosis()
    processes = get_process_diagnosis()

    results = [
        cpu,
        ram,
        disk
    ]

    overall_status = get_overall_status(results)

    recommendations = [
        result["recommendation"]
        for result in results
        if result["status"] != "NORMAL"
    ]

    return {
        "status": overall_status,
        "cpu": cpu,
        "ram": ram,
        "disk": disk,
        "processes": processes,
        "recommendations": recommendations
    }
