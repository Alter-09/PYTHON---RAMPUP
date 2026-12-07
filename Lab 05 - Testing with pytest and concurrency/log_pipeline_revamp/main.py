import sys
from pathlib import Path

from log_pipeline_revamp.generate_logs import generate_synthetic_logs
from log_pipeline_revamp.decorators import timer
from log_pipeline_revamp.filters import filter_by_level, parse_log_entries
from log_pipeline_revamp.generate_logs import generate_synthetic_logs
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

def main(log_path: Path | None = None, line_count: int = 50) -> None:
    """Punto de entrada de línea de comandos para log-pipeline."""
    if log_path is None:
        if len(sys.argv) > 1:
            log_path = Path(sys.argv[1])
        else:
            candidates = [
                Path("logs.log"),
                Path("sample.log"),
                Path("sample_lab04.log"),
                Path("sample_lab05.log"),
            ]
            existing = [c for c in candidates if c.exists()]
            if existing:
                log_path = existing[0]
            else:
                log_path = Path("sample_lab05.log")
                print(f"Generando {line_count} logs de demo en '{log_path}'...")
                generate_synthetic_logs(log_path, line_count=line_count)
    elif not log_path.exists():
        print(f"Generando {line_count} logs de demo en '{log_path}'...")
        generate_synthetic_logs(log_path, line_count=line_count)

    print(f"--- Procesando archivo: {log_path} ---")
    total = run_cli_pipeline(log_path)
    print(f"--- Total de errores encontrados: {total} ---")

if __name__ == "__main__":
    main()
