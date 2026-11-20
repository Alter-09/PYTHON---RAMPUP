"""Main entry point integrating streaming log pipeline and REST API client.

Week 4: Lab 04 - Professional Tooling & API Clients
"""

import logging
from pathlib import Path

from api_client import ApiClient, ApiError
from log_pipeline_revamp.main import run_cli_pipeline

logger = logging.getLogger("lab04.main")


def main() -> None:
    """Demostración integral de la Semana 4 (Lab 04)."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    print("==================================================================")
    print("   LAB 04: LOG PIPELINE REVAMP & PROFESSIONAL TOOLING VERIFIED   ")
    print("==================================================================")

    # 1. Demostración del Pipeline de Logs
    base_dir = Path(__file__).resolve().parent
    test_log = base_dir / "sample_lab04.log"
    test_log.write_text(
        "2026-11-19 14:00:00 [INFO] auth_service: User login successful\n"
        "2026-11-19 14:01:20 [ERROR] db_service: Connection timeout to postgres\n"
        "LINEA CORRUPTA SIN FORMATO VALIDO\n"
        "2026-11-19 14:02:45 [ERROR] payment_gateway: Card declined\n"
        "2026-11-19 14:05:10 [WARNING] auth_service: High latency detected\n",
        encoding="utf-8",
    )

    try:
        print("\n[+] 1. Procesando archivo de logs con log_pipeline_revamp:")
        total_errors = run_cli_pipeline(test_log)
        print(f"[+] Total de errores procesados con streaming perezoso: {total_errors}")
    finally:
        if test_log.exists():
            test_log.unlink()

    # 2. Demostración del Cliente REST HTTP
    print("\n[+] 2. Ejecutando cliente REST HTTP con requests.Session y timeouts:")
    try:
        with ApiClient() as client:
            posts = client.get_posts(limit=2)
            print(f"  * Recibidos {len(posts)} posts desde la API remota.")
            for p in posts:
                title_val = str(p.get("title") or "")
                print(f"    - Post #{p.get('id')}: {title_val[:35]}...")

            new_post = client.create_post(
                title="Professional Python Tooling",
                body="Testing requests.Session integration with custom error hierarchy",
                user_id=1,
            )
            print(f"  * Post creado exitosamente con ID: {new_post.get('id')}")

            # Prueba de control de error
            print("  * Probando captura controlada de error 404:")
            try:
                client.get_post_by_id(999999)
            except ApiError as err:
                print(f"    [Capturado con éxito] {err}")
    except Exception as exc:
        logger.error("Error inesperado en cliente API: %s", exc)

    print("\n==================================================================")
    print("   DEMOSTRACIÓN COMPLETA FINALIZADA EXITOSAMENTE                  ")
    print("==================================================================")


if __name__ == "__main__":
    main()
