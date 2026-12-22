from fastapi.testclient import TestClient

from log_analyzer.api.main import create_app
app = create_app(initialize_resources=False)

def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")

        assert response.status_code == 200

        assert response.json() == {
            "status": "healthy",
            "service": "Network Log Analyzer",
        }


def test_unknown_endpoint():
    with TestClient(app) as client:
        response = client.get("/unknown")

        assert response.status_code == 404


def test_health_invalid_method():
    with TestClient(app) as client:
        response = client.post("/health")

        assert response.status_code == 405