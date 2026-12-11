import os
import json
import subprocess

import psutil

def get_logical_disks():
    """
    Obtiene información de las unidades lógicas
    y particiones accesibles del sistema.
    """
    disks = []

    partitions = psutil.disk_partitions(all=False)

    for partition in partitions:
        try:

            usage = psutil.disk_usage(partition.mountpoint)

            disks.append({
                "device": partition.device,
                "mountpoint": partition.mountpoint,
                "filesystem": partition.fstype,
                "total_gb": round(
                    usage.total / (1024 ** 3), 2
                ),
                "used_gb": round(
                    usage.used / (1024 ** 3), 2
                ),
                "free_gb": round(
                    usage.free / (1024 ** 3), 2
                ),
                "percent": usage.percent,
                "status": "NORMAL" if usage.percent < 85
                else "ADVERTENCIA" if usage.percent < 95
                else "CRITICO"
            })

        except (PermissionError, OSError):
            continue

    return disks

def get_physical_disks():
    """
    Consulta los discos físicos mediante PowerShell
    y obtiene el estado reportado por Windows.
    """
    powershell_script = """
    $disks = Get-PhysicalDisk -ErrorAction Stop |
        Select-Object FriendlyName,
                      MediaType,
                      HealthStatus,
                      OperationalStatus,
                      BusType,
                      Size

    ConvertTo-Json -InputObject @($disks) -Compress
    """
    try:
        creation_flags = getattr(
            subprocess,
            "CREATE_NO_WINDOW",
            0
        )

        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                powershell_script               
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            creationflags=creation_flags
        )

        if result.returncode != 0:

            return {
                "success": False,
                "disks": [],
                "error": result.stderr.strip()
            }

        output = result.stdout.strip()

        if not output:

            return {
                "success": True,
                "disks": [],
                "error": None
            }

        physical_disks = json.loads(output)

        if isinstance(physical_disks, dict):
            physical_disks = [physical_disks]

        disks = []

        for disk in physical_disks:

            size_bytes = disk.get("Size") or 0

            disks.append({
                "name": disk.get(
                    "FriendlyName",
                    "Desconocido"
                ),
                "media_type": disk.get(
                    "MediaType",
                    "Desconocido"
                ),
                "health_status": disk.get(
                    "HealthStatus",
                    "Desconocido"
                ),
                "operational_status": disk.get(
                    "OperationalStatus",
                    "Desconocido"
                ),
                "bus_type": disk.get(
                    "BusType",
                    "Desconocido"
                ),
                "size_gb": round(
                    int(size_bytes) / (1024 ** 3), 2
                )
            })

        return {
            "success": True,
            "disks": disks,
            "error": None
        }

    except subprocess.TimeoutExpired:

        return {
            "success": False,
            "disks": [],
            "error": "La consulta de discos superó el tiempo permitido."
        }

    except json.JSONDecodeError:

        return {
            "success": False,
            "disks": [],
            "error": "No se pudieron interpretar los datos de PowerShell."
        }

    except Exception as error:

        return {
            "success": False,
            "disks": [],
            "error": str(error)
        }

def get_disk_io():
    """
    Obtiene estadísticas acumuladas de lectura y escritura
    de los discos desde el inicio de Windows.
    """
    try:

        io = psutil.disk_io_counters()

        if io is None:
            return None

        return {
            "read_mb": round(
                io.read_bytes / (1024 ** 2), 2
            ),
            "write_mb": round(
                io.write_bytes / (1024 ** 2), 2
            ),
            "read_count": io.read_count,
            "write_count": io.write_count
        }

    except Exception:
        return None

def run_disk_analysis():
    """
    Ejecuta el análisis general de almacenamiento.
    """
    logical_disks = get_logical_disks()
    physical_result = get_physical_disks()
    disk_io = get_disk_io()

    critical_disks = [
        disk for disk in logical_disks
        if disk["status"] == "CRITICO"
    ]

    warning_disks = [
        disk for disk in logical_disks
        if disk["status"] == "ADVERTENCIA"
    ]

    recommendations = []

    if critical_disks:

        recommendations.append(
            "Hay unidades con menos de un 5% de espacio libre. "
            "Libera espacio lo antes posible."
        )

    elif warning_disks:

        recommendations.append(
            "Hay unidades con un uso de almacenamiento elevado. "
            "Revisa los archivos que puedes eliminar o trasladar."
        )

    else:

        recommendations.append(
            "El espacio disponible en las unidades accesibles "
            "se encuentra dentro de los niveles definidos."
        )

    if not physical_result["success"]:

        recommendations.append(
            "No se pudo obtener el estado de los discos físicos "
            "mediante Windows."
        )

    return {
        "logical_disks": logical_disks,
        "physical_disks": physical_result["disks"],
        "physical_disks_success": physical_result["success"],
        "physical_disks_error": physical_result["error"],
        "disk_io": disk_io,
        "logical_disk_count": len(logical_disks),
        "physical_disk_count": len(physical_result["disks"]),
        "critical_count": len(critical_disks),
        "warning_count": len(warning_disks),
        "recommendations": recommendations
    }