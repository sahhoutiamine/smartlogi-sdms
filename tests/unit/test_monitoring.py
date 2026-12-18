from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app

from app.core.middleware import log_requests

from app.core.exception_handlers import (
    unexpected_exception_handler
)


def test_request_id():

    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "X-Request-ID" in response.headers


def test_unique_request_ids():

    client = TestClient(app)

    first = client.get("/")
    second = client.get("/")

    assert (
        first.headers["X-Request-ID"]
        != second.headers["X-Request-ID"]
    )


def test_not_found_request():

    client = TestClient(app)

    response = client.get("/non-existing-route")

    assert response.status_code == 404
    assert "X-Request-ID" in response.headers


def test_unexpected_exception():

    test_app = FastAPI()

    test_app.middleware("http")(log_requests)

    test_app.add_exception_handler(
        Exception,
        unexpected_exception_handler
    )

    @test_app.get("/error")
    def error():
        raise RuntimeError("Unexpected failure")

    client = TestClient(
        test_app,
        raise_server_exceptions=False
    )

    response = client.get("/error")

    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error"
    assert "X-Request-ID" in response.headers