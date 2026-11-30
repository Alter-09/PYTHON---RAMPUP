"""Unit test suite for the ApiClient class using pytest and unittest.mock.

Tests cover REST endpoints, timeout handling, HTTP error statuses, and exceptions.
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from api_client import ApiClient, ApiError


# ==============================================================================
# 1. Tests: ApiClient Initialization & Lifecycle
# ==============================================================================
def test_api_client_init_defaults() -> None:
    """Verifica los valores por defecto de ApiClient y encabezados de sesión."""
    client = ApiClient()
    assert client.base_url == "https://jsonplaceholder.typicode.com"
    assert client.timeout == 5.0
    assert "User-Agent" in client.session.headers
    assert client.session.headers["Accept"] == "application/json"
    client.close()


def test_api_client_context_manager() -> None:
    """Verifica que el context manager invoque close() al finalizar."""
    with patch.object(requests.Session, "close") as mock_close:
        with ApiClient() as client:
            assert isinstance(client, ApiClient)
        mock_close.assert_called_once()


# ==============================================================================
# 2. Tests: Happy Paths (Endpoints GET & POST)
# ==============================================================================
def test_get_posts_success() -> None:
    """Verifica obtención exitosa de lista de posts con parámetro de límite."""
    client = ApiClient()
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.status_code = 200
    mock_response.json.return_value = [
        {"id": 1, "title": "Post 1"},
        {"id": 2, "title": "Post 2"},
    ]

    with patch.object(
        client.session, "request", return_value=mock_response
    ) as mock_req:
        posts = client.get_posts(limit=2)

        assert len(posts) == 2
        assert posts[0]["id"] == 1
        mock_req.assert_called_once_with(
            "GET",
            "https://jsonplaceholder.typicode.com/posts",
            params={"_limit": 2},
            timeout=5.0,
        )
    client.close()


def test_get_post_by_id_success() -> None:
    """Verifica obtención exitosa de un post individual por su ID."""
    client = ApiClient()
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.status_code = 200
    mock_response.json.return_value = {"id": 42, "title": "Test Title"}

    with patch.object(
        client.session, "request", return_value=mock_response
    ) as mock_req:
        post = client.get_post_by_id(42)

        assert post["id"] == 42
        assert post["title"] == "Test Title"
        mock_req.assert_called_once_with(
            "GET",
            "https://jsonplaceholder.typicode.com/posts/42",
            timeout=5.0,
        )
    client.close()


def test_create_post_success() -> None:
    """Verifica creación de un post enviando carga útil JSON."""
    client = ApiClient()
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.status_code = 201
    mock_response.json.return_value = {
        "id": 101,
        "title": "New Post",
        "body": "Content",
        "userId": 5,
    }

    with patch.object(
        client.session, "request", return_value=mock_response
    ) as mock_req:
        result = client.create_post(title="New Post", body="Content", user_id=5)

        assert result["id"] == 101
        assert result["title"] == "New Post"
        mock_req.assert_called_once_with(
            "POST",
            "https://jsonplaceholder.typicode.com/posts",
            json={"title": "New Post", "body": "Content", "userId": 5},
            timeout=5.0,
        )
    client.close()


# ==============================================================================
# 3. Tests: Error Handling & Edge Cases
# ==============================================================================
def test_api_client_http_404_raises_api_error() -> None:
    """Comprueba que una respuesta HTTP 404 lance ApiError con status 404."""
    client = ApiClient()
    mock_response = MagicMock()
    mock_response.ok = False
    mock_response.status_code = 404
    mock_response.text = "Not Found"

    with patch.object(client.session, "request", return_value=mock_response):
        with pytest.raises(ApiError) as exc_info:
            client.get_post_by_id(999999)

        assert exc_info.value.status_code == 404
        assert "Not Found" in exc_info.value.message
    client.close()


def test_api_client_http_503_service_unavailable() -> None:
    """Comprueba que un error 503 del servidor lance ApiError con status 503."""
    client = ApiClient()
    mock_response = MagicMock()
    mock_response.ok = False
    mock_response.status_code = 503
    mock_response.text = "Service Unavailable"

    with patch.object(client.session, "request", return_value=mock_response):
        with pytest.raises(ApiError) as exc_info:
            client.get_posts()

        assert exc_info.value.status_code == 503
        assert "Service Unavailable" in exc_info.value.message
    client.close()


def test_api_client_timeout_raises_api_error_408() -> None:
    """Comprueba que requests.exceptions.Timeout lance ApiError con status 408."""
    client = ApiClient(timeout=2.0)

    with patch.object(
        client.session,
        "request",
        side_effect=requests.exceptions.Timeout("Connection timed out"),
    ):
        with pytest.raises(ApiError) as exc_info:
            client.get_posts()

        assert exc_info.value.status_code == 408
        assert "timed out tras 2.0s" in exc_info.value.message
    client.close()


def test_api_client_network_failure_raises_api_error_500() -> None:
    """Comprueba que fallo de red o socket lance ApiError con status 500."""
    client = ApiClient()

    with patch.object(
        client.session,
        "request",
        side_effect=requests.exceptions.ConnectionError("DNS lookup failed"),
    ):
        with pytest.raises(ApiError) as exc_info:
            client.get_posts()

        assert exc_info.value.status_code == 500
        assert "Error de red o conexión" in exc_info.value.message
    client.close()


def test_api_client_invalid_json_raises_api_error() -> None:
    """Comprueba que un body no parseable como JSON lance ApiError."""
    client = ApiClient()
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.status_code = 200
    mock_response.text = "<html>Not JSON</html>"
    mock_response.json.side_effect = ValueError("JSONDecodeError")

    with patch.object(client.session, "request", return_value=mock_response):
        with pytest.raises(ApiError) as exc_info:
            client.get_posts()

        assert exc_info.value.status_code == 200
        assert "Respuesta no es JSON válido" in exc_info.value.message
    client.close()
