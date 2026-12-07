"""REST API Client with requests.Session, timeout control, and custom exceptions.

Week 4: Lab 04 - Professional Tooling & API Clients
"""

import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)


class ApiError(Exception):
    """Excepción personalizada para errores devueltos por el servicio API remoto."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"API Error [HTTP {status_code}]: {message}")


class ApiClient:
    """Cliente HTTP robusto con control de sesión, timeouts y manejo de errores."""

    DEFAULT_BASE_URL: str = "https://jsonplaceholder.typicode.com"
    DEFAULT_TIMEOUT: float = 5.0

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self.base_url: str = base_url.rstrip("/")
        self.timeout: float = timeout
        self.session: requests.Session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Lab04-Professional-ApiClient/1.0",
                "Accept": "application/json",
            }
        )

    def __enter__(self) -> "ApiClient":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def close(self) -> None:
        """Cierra la sesión HTTP liberando recursos de conexión."""
        self.session.close()

    def _request(self, method: str, endpoint: str, **kwargs: Any) -> Any:
        """Envía una petición HTTP con control estricto de timeout y respuesta."""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        kwargs.setdefault("timeout", self.timeout)

        logger.debug("Enviando petición HTTP %s a: %s", method, url)
        try:
            response = self.session.request(method, url, **kwargs)
        except requests.exceptions.Timeout as err:
            logger.error(
                "Timeout tras %.2f segundos contactando %s: %s", self.timeout, url, err
            )
            raise ApiError(
                status_code=408, message=f"Petición timed out tras {self.timeout}s"
            ) from err
        except requests.exceptions.RequestException as err:
            logger.error("Fallo de red o conexión HTTP en %s: %s", url, err)
            raise ApiError(
                status_code=500, message=f"Error de red o conexión: {err}"
            ) from err

        if not response.ok:
            logger.error(
                "Respuesta no exitosa de API: status=%d, url=%s, body=%s",
                response.status_code,
                url,
                response.text,
            )
            detail = response.text or response.reason or "No detail provided"
            raise ApiError(status_code=response.status_code, message=detail)

        try:
            return response.json()
        except ValueError as err:
            logger.error("Respuesta no parseable como JSON: %s", response.text)
            raise ApiError(
                status_code=response.status_code, message="Respuesta no es JSON válido"
            ) from err

    # --------------------------------------------------------------------------
    # 3 Endpoints de negocio consumidos
    # --------------------------------------------------------------------------

    def get_posts(self, limit: int = 5) -> list[dict[str, Any]]:
        """Endpoint 1: Obtiene una lista de publicaciones con límite de resultados."""
        data = self._request("GET", "/posts", params={"_limit": limit})
        if isinstance(data, list):
            return data
        return []

    def get_post_by_id(self, post_id: int) -> dict[str, Any]:
        """Endpoint 2: Obtiene una publicación específica por su identificador."""
        data = self._request("GET", f"/posts/{post_id}")
        if isinstance(data, dict):
            return data
        return {}

    def create_post(self, title: str, body: str, user_id: int = 1) -> dict[str, Any]:
        """Endpoint 3: Crea un nuevo recurso publicando un payload JSON."""
        payload = {"title": title, "body": body, "userId": user_id}
        data = self._request("POST", "/posts", json=payload)
        if isinstance(data, dict):
            return data
        return {}


def demo_api_client() -> None:
    """Función de demostración para ejecución standalone de ApiClient."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    print("\n" + "=" * 65)
    print("   DEMOSTRACIÓN DE CLIENTE REST HTTP (ApiClient - Lab 04)")
    print("=" * 65)

    with ApiClient() as client:
        # 1. Consumo Endpoint 1
        print("\n[+] 1. Consumiendo GET /posts (limit=3):")
        posts = client.get_posts(limit=3)
        for post in posts:
            title_text = str(post.get("title") or "")
            print(f"  * ID {post.get('id')}: {title_text[:45]}...")

        # 2. Consumo Endpoint 2
        print("\n[+] 2. Consumiendo GET /posts/1:")
        post_one = client.get_post_by_id(1)
        print(f"  * Título: {post_one.get('title')}")
        print(f"  * Autor (userId): {post_one.get('userId')}")

        # 3. Consumo Endpoint 3
        print("\n[+] 3. Consumiendo POST /posts:")
        created = client.create_post(
            title="Clean Architecture with Python",
            body="Professional tooling, static typing, and modular pipeline design.",
            user_id=42,
        )
        print(f"  * Recurso creado con ID: {created.get('id')}")
        print(f"  * Título: {created.get('title')}")

        # 4. Prueba de Manejo de Errores (404 Not Found)
        print("\n[+] 4. Verificando intercepción de errores (GET /posts/999999):")
        try:
            client.get_post_by_id(999999)
        except ApiError as err:
            print(f"  [OK] Intercepción exitosa: {err}")

    print("\n" + "=" * 65)
    print("   TODAS LAS PRUEBAS DE CLIENTE HTTP FINALIZADAS CON ÉXITO")
    print("=" * 65)


if __name__ == "__main__":
    demo_api_client()
