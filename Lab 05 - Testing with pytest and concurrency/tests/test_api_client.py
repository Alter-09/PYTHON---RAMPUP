"""test_api_client.py - Unit tests for ApiClient using unittest.mock."""
from unittest.mock import MagicMock, patch
import pytest
import requests
from api_client import ApiClient, ApiError

@patch("requests.Session.request")
def test_api_client_get_success(mock_request: MagicMock) -> None:
    """Verifies successful GET request and JSON parsing."""
    # Arrange
    mock_response = MagicMock()
    mock_response.ok = True
    mock_response.json.return_value = {"id": 1, "title": "Test Post"}
    mock_request.return_value = mock_response

    # Act
    client = ApiClient(base_url="https://jsonplaceholder.typicode.com")
    data = client.get_post_by_id(1)

    assert data == {"id": 1, "title": "Test Post"}
    mock_request.assert_called_once_with(
        "GET", "https://jsonplaceholder.typicode.com/posts/1", timeout=5.0
    )

@patch("requests.Session.request")
def test_api_client_raises_api_error_on_404(mock_request: MagicMock) -> None:
    """Verifies that a mocked HTTP 404 response raises ApiError."""
    mock_response = MagicMock()
    mock_response.ok = False 
    mock_response.status_code = 404 
    mock_response.text = "Not Found"
    mock_response.reason = "Not Found" 
    mock_request.return_value = mock_response

    client = ApiClient(base_url="https://jsonplaceholder.typicode.com")

    with pytest.raises(ApiError) as exc_info:
        client.get_post_by_id(999)
    
    assert exc_info.value.status_code == 404
    assert "404" in str(exc_info.value)

@patch("requests.Session.request")
def test_api_client_raises_api_error_on_500(mock_request: MagicMock) -> None:
    """Verifies that a mocked HTTP 500 response raises ApiError."""
    mock_response = MagicMock()
    mock_response.ok = False 
    mock_response.status_code = 500 
    mock_response.text = "Internal Server Error"
    mock_response.reason = "Internal Server Error" 
    mock_request.return_value = mock_response

    client = ApiClient(base_url="https://jsonplaceholder.typicode.com")

    with pytest.raises(ApiError) as exc_info:
        client.get_post_by_id(1)

    assert exc_info.value.status_code == 500

@patch("requests.Session.request")
def test_api_client_handles_timeout(mock_request: MagicMock) -> None:
    """Simulated network timeout and verifies parse to ApiError(408)."""
    mock_request.side_effect = requests.exceptions.Timeout("Connection timed out")

    client = ApiClient(base_url="https://jsonplaceholder.typicode.com")

    with pytest.raises(ApiError) as exc_info:
        client.get_post_by_id(1)

    assert exc_info.value.status_code == 408
    assert "timed out" in str(exc_info.value).lower()
