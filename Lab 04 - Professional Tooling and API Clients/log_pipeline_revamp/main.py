import sys
from pathlib import Path

from log_pipeline_revamp.decorators import timer
from log_pipeline_revamp.filters import filter_by_level, parse_log_entries
from log_pipeline_revamp.reader import stream_log_lines


@timer
def run_cli_pipeline(log_path: Path) -> int:
    """Función de demostración CLI del paquete log_pipeline_revamp."""
    lines = stream_log_lines(log_path)
    entries = parse_log_entries(lines)
    errors = filter_by_level(entries, "ERROR")

    count = 0
    for err in errors:
        count += 1
        print(f"  X [{err.timestamp}] [{err.service}] -> {err.message}")

    return count


def main() -> None:
    """Punto de entrada de línea de comandos para log-pipeline."""
    if len(sys.argv) > 1:
        log_path = Path(sys.argv[1])
    else:
        # Búsqueda automática de archivos comunes en el directorio de trabajo
        candidates = [
            Path("logs.log"),
            Path("sample.log"),
            Path("sample_lab04.log"),
        ]
        existing = [c for c in candidates if c.exists()]
        if existing:
            log_path = existing[0]
        else:
            print("Uso: log-pipeline <ruta_a_archivo_de_logs>")
            print("  Ejemplo: log-pipeline logs.log")
            print("  O ejecute desde la raíz con 'python main.py'")
            sys.exit(1)

    print(f"--- Procesando archivo: {log_path} ---")
    total = run_cli_pipeline(log_path)
    print(f"--- Total de errores encontrados: {total} ---")


if __name__ == "__main__":
    main()
