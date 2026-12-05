import os
import json
import subprocess

from datetime import datetime

#ruta de los archivos de volcado

MINIDUMP_PATH = r"C:\Windows\Minidump"
MEMORY_DUMP_PATH = r"C:\Windows\MEMORY.DMP"

def get_blue_screen_events(days=90):
    """
    Obtiene eventos de Windows relacionados con errores
    BugCheck y reinicios inesperados.

    Consulta los últimos 'days' días.
    """
    powershell_script = f"""
    $startDate = (Get-Date).AddDays(-{int(days)})

    $events = Get-WinEvent -FilterHashtable @{{
        LogName = 'System'
        Id = 41, 1001
        StartTime = $startDate
    }} -ErrorAction SilentlyContinue

    $results = foreach ($event in $events) {{

        if (
            $event.Id -eq 41 -or
            $event.ProviderName -match 'BugCheck|WER-SystemErrorReporting'
        ) {{

            [PSCustomObject]@{{
                date = $event.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss')
                event_id = $event.Id
                provider = $event.ProviderName
                message = $event.Message
            }}
        }}
    }}

    ConvertTo-Json -InputObject @($results) -Depth 4 -Compress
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
            timeout=30,
            creationflags=creation_flags
        )

        if result.returncode != 0:
            return {
                "success": False,
                "events": [],
                "error": result.stderr.strip()
            }

        output = result.stdout.strip()

        if not output:
            return {
                "success": True,
                "events": [],
                "error": None
            }

        events = json.loads(output)

        if events is None:
            events = []

        elif isinstance (events, dict):
            events = [events]

        return {
            "success": True,
            "events": events,
            "error": None
        }

    except subprocess.TimeoutExpired:

        return {
            "success": False,
            "events": [],
            "error": "La consulta de eventos superó el tiempo permitido."
        }

    except json.JSONDecodeError:

        return {
            "success": False,
            "events": [],
            "error": "No se pudieron interpretar los registros de Windows."
        }

    except Exception as error:

        return {
            "success": False,
            "events": [],
            "error": str(error)
        }

def get_dump_files():
    """
    Busca archivos .dmp en las ubicaciones habituales
    de volcados de memoria de Windows.
    """
    dump_files = []

    #buscar minidumps

    if os.path.isdir(MINIDUMP_PATH):
        try:
            for filename in os.listdir(MINIDUMP_PATH):
                if filename.lower().endswith(".dmp"):

                    filepath = os.path.join(
                        MINIDUMP_PATH,
                        filename
                    )

                    try:
                        file_into = os.stat(filepath)

                        dump_files.append({
                            "name": filename,
                            "path": filepath,
                            "size_mb": round(
                                file_into.st_size / (1024 * 1024),
                                2
                            ),
                            "date": datetime.fromtimestamp(
                                file_into.st_mtime
                            ).strftime("%Y-%m-%d %H:%M:%S")
                        })

                    except OSError:
                        continue
        except PermissionError:
            pass

    #buscar volcado completo

    if os.path.isfile(MEMORY_DUMP_PATH):
        try:
            file_info = os.stat(MEMORY_DUMP_PATH)

            dump_files.append({
                "name": "MEMORY.DMP",
                "path": MEMORY_DUMP_PATH,
                "size_mb": round(
                    file_into.st_size / (1024 * 1024),
                    2
                ),
                "date": datetime.fromtimestamp(
                    file_into.st_mtime
                ).strftime("%Y-%m-%d %H:%M:%S")
            })
        except OSError:
            pass

    dump_files.sort(
        key=lambda item: item["date"],
        reverse=True
    )

    return dump_files

def analyze_blue_screen_events(events):
    """
    Clasifica los eventos encontrados y genera
    recomendaciones iniciales.
    """
    bugcheck_events = []
    unexpected_shutdowns = []

    for event in events:

        event_id = event.get("event_id")

        if event_id == 1001:
            bugcheck_events.append(event)

        elif event_id == 41:
            unexpected_shutdowns.append(event)

    recommendations = []

    if bugcheck_events:

        recommendations.append(
            "Se encontraron registros BugCheck. "
            "Revisa los detalles para identificar el código de error."
        )

    if unexpected_shutdowns:

        recommendations.append(
            "Se encontraron reinicios inesperados. "
            "Revisa si estuvieron acompañados de errores BugCheck."
        )

    if not bugcheck_events and not unexpected_shutdowns:

        recommendations.append(
            "No se encontraron eventos relacionados con "
            "BugCheck o Kernel-Power 41 durante el período consultado."
        )

    return {
        "bugcheck_count": len(bugcheck_events),
        "unexpected_shutdown_count": len(unexpected_shutdowns),
        "bugcheck_events": bugcheck_events,
        "unexpected_shutdowns": unexpected_shutdowns,
        "recommendations": recommendations
    }

def run_blue_screen_analysis(days=90):
    """
    Ejecuta el análisis general de pantallazos azules.
    """
    event_result = get_blue_screen_events(days)

    events = event_result.get("events", [])

    analysis = analyze_blue_screen_events(events)

    dump_files = get_dump_files()

    return {
        "success": event_result["success"],
        "error": event_result["error"],
        "days_analyzed": days,
        "total_events": len(events),
        "bugcheck_count": analysis["bugcheck_count"],
        "unexpected_shutdown_count": analysis["unexpected_shutdown_count"],
        "bugcheck_events": analysis["bugcheck_events"],
        "unexpected_shutdowns": analysis["unexpected_shutdowns"],
        "dump_files": dump_files,
        "dump_count": len(dump_files),
        "recommendations": analysis["recommendations"]
    }