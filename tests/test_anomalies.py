"""Tests for the anomalie-adresse API endpoints."""

import pytest
from fastapi.testclient import TestClient


class TestHealthCheck:
    """Tests for health check endpoint."""

    def test_health_check(self, client: TestClient):
        """Test that health check returns healthy status."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "app" in data
        assert "version" in data


class TestCreateAnomalie:
    """Tests for POST /api/v2/anomalie-adresse endpoint."""

    def test_create_anomalie_success(
        self, client: TestClient, sample_anomalie_data: dict
    ):
        """Test successful anomalie creation."""
        response = client.post("/api/v2/anomalie-adresse", json=sample_anomalie_data)
        assert response.status_code == 201
        data = response.json()
        assert data["id"] == 1
        assert data["status"] == "acknowledged"
        assert data["anomalie_type"] == sample_anomalie_data["anomalie_type"]
        assert data["description"] == sample_anomalie_data["description"]
        assert data["code_oi"] == sample_anomalie_data["code_oi"]
        assert data["code_oc"] == sample_anomalie_data["code_oc"]
        assert data["external_id"] == sample_anomalie_data["external_id"]

    def test_create_anomalie_minimal_fields(self, client: TestClient):
        """Test creation with only required fields."""
        minimal_data = {
            "anomalie_type": "AnomalieAdresse.modification",
            "description": "Test description",
            "code_oi": "OIXX",
            "code_oc": "OCYY",
        }
        response = client.post("/api/v2/anomalie-adresse", json=minimal_data)
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "acknowledged"
        assert data["external_id"] is None

    def test_create_anomalie_missing_required_field(self, client: TestClient):
        """Test that missing required fields return 422."""
        incomplete_data = {
            "anomalie_type": "AnomalieAdresse.creation",
            "description": "Test",
            # Missing code_oi and code_oc
        }
        response = client.post("/api/v2/anomalie-adresse", json=incomplete_data)
        assert response.status_code == 422

    def test_create_anomalie_invalid_type(self, client: TestClient):
        """Test that invalid anomalie_type returns 422."""
        invalid_data = {
            "anomalie_type": "InvalidType",
            "description": "Test",
            "code_oi": "OIXX",
            "code_oc": "OCYY",
        }
        response = client.post("/api/v2/anomalie-adresse", json=invalid_data)
        assert response.status_code == 422

    def test_create_anomalie_invalid_code_length(self, client: TestClient):
        """Test that invalid code length returns 422."""
        invalid_data = {
            "anomalie_type": "AnomalieAdresse.creation",
            "description": "Test",
            "code_oi": "OI",  # Too short, must be 4 chars
            "code_oc": "OCYY",
        }
        response = client.post("/api/v2/anomalie-adresse", json=invalid_data)
        assert response.status_code == 422

    def test_create_anomalie_empty_description(self, client: TestClient):
        """Test that empty description returns 422."""
        invalid_data = {
            "anomalie_type": "AnomalieAdresse.creation",
            "description": "",
            "code_oi": "OIXX",
            "code_oc": "OCYY",
        }
        response = client.post("/api/v2/anomalie-adresse", json=invalid_data)
        assert response.status_code == 422

    def test_create_multiple_anomalies(
        self, client: TestClient, sample_anomalie_data: dict
    ):
        """Test creating multiple anomalies."""
        # Create first anomalie
        response1 = client.post("/api/v2/anomalie-adresse", json=sample_anomalie_data)
        assert response1.status_code == 201
        assert response1.json()["id"] == 1

        # Create second anomalie
        response2 = client.post("/api/v2/anomalie-adresse", json=sample_anomalie_data)
        assert response2.status_code == 201
        assert response2.json()["id"] == 2


class TestGetAnomalie:
    """Tests for GET /api/v2/anomalie-adresse/{id} endpoint."""

    def test_get_anomalie_success(
        self, client: TestClient, sample_anomalie_data: dict
    ):
        """Test getting an existing anomalie."""
        # Create anomalie first
        create_response = client.post(
            "/api/v2/anomalie-adresse", json=sample_anomalie_data
        )
        anomalie_id = create_response.json()["id"]

        # Get anomalie
        response = client.get(f"/api/v2/anomalie-adresse/{anomalie_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == anomalie_id
        assert data["status"] == "acknowledged"

    def test_get_anomalie_not_found(self, client: TestClient):
        """Test getting a non-existent anomalie returns 404."""
        response = client.get("/api/v2/anomalie-adresse/999")
        assert response.status_code == 404
        data = response.json()
        assert data["detail"]["code"] == "NOT_FOUND"

    def test_get_anomalie_invalid_id(self, client: TestClient):
        """Test getting with invalid ID returns 422."""
        response = client.get("/api/v2/anomalie-adresse/0")
        assert response.status_code == 422


class TestListAnomalies:
    """Tests for GET /api/v2/anomalie-adresse endpoint."""

    def test_list_anomalies_empty(self, client: TestClient):
        """Test listing when no anomalies exist."""
        response = client.get("/api/v2/anomalie-adresse")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_anomalies_with_data(
        self, client: TestClient, sample_anomalie_data: dict
    ):
        """Test listing anomalies with data."""
        # Create some anomalies
        for _ in range(3):
            client.post("/api/v2/anomalie-adresse", json=sample_anomalie_data)

        response = client.get("/api/v2/anomalie-adresse")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    def test_list_anomalies_pagination(
        self, client: TestClient, sample_anomalie_data: dict
    ):
        """Test pagination with offset and limit."""
        # Create 5 anomalies
        for _ in range(5):
            client.post("/api/v2/anomalie-adresse", json=sample_anomalie_data)

        # Test limit
        response = client.get("/api/v2/anomalie-adresse?limit=2")
        assert response.status_code == 200
        assert len(response.json()) == 2

        # Test offset
        response = client.get("/api/v2/anomalie-adresse?offset=3")
        assert response.status_code == 200
        assert len(response.json()) == 2

        # Test both
        response = client.get("/api/v2/anomalie-adresse?offset=1&limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["id"] == 2

    def test_list_anomalies_invalid_pagination(self, client: TestClient):
        """Test invalid pagination parameters return 422."""
        # Negative offset
        response = client.get("/api/v2/anomalie-adresse?offset=-1")
        assert response.status_code == 422

        # Limit too high
        response = client.get("/api/v2/anomalie-adresse?limit=200")
        assert response.status_code == 422

        # Zero limit
        response = client.get("/api/v2/anomalie-adresse?limit=0")
        assert response.status_code == 422


class TestCancelAnomalie:
    """Tests for PATCH /api/v2/anomalie-adresse/{id} endpoint."""

    def test_cancel_anomalie_success(
        self, client: TestClient, sample_anomalie_data: dict
    ):
        """Test successful cancellation of anomalie."""
        # Create anomalie
        create_response = client.post(
            "/api/v2/anomalie-adresse", json=sample_anomalie_data
        )
        anomalie_id = create_response.json()["id"]
        assert create_response.json()["status"] == "acknowledged"

        # Cancel anomalie
        response = client.patch(
            f"/api/v2/anomalie-adresse/{anomalie_id}",
            json={"status": "canceled"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "canceled"

    def test_cancel_anomalie_not_found(self, client: TestClient):
        """Test canceling non-existent anomalie returns 404."""
        response = client.patch(
            "/api/v2/anomalie-adresse/999",
            json={"status": "canceled"},
        )
        assert response.status_code == 404

    def test_cancel_already_canceled(
        self, client: TestClient, sample_anomalie_data: dict
    ):
        """Test canceling already canceled anomalie returns 409."""
        # Create and cancel anomalie
        create_response = client.post(
            "/api/v2/anomalie-adresse", json=sample_anomalie_data
        )
        anomalie_id = create_response.json()["id"]
        client.patch(
            f"/api/v2/anomalie-adresse/{anomalie_id}",
            json={"status": "canceled"},
        )

        # Try to cancel again
        response = client.patch(
            f"/api/v2/anomalie-adresse/{anomalie_id}",
            json={"status": "canceled"},
        )
        assert response.status_code == 409
        data = response.json()
        assert data["detail"]["code"] == "INVALID_STATE_TRANSITION"

    def test_update_to_invalid_status(
        self, client: TestClient, sample_anomalie_data: dict
    ):
        """Test updating to non-canceled status returns 400."""
        # Create anomalie
        create_response = client.post(
            "/api/v2/anomalie-adresse", json=sample_anomalie_data
        )
        anomalie_id = create_response.json()["id"]

        # Try to update to inProgress (not allowed in simplified implementation)
        response = client.patch(
            f"/api/v2/anomalie-adresse/{anomalie_id}",
            json={"status": "inProgress"},
        )
        assert response.status_code == 400
        data = response.json()
        assert data["detail"]["code"] == "INVALID_REQUEST"

    def test_cancel_anomalie_invalid_id(self, client: TestClient):
        """Test canceling with invalid ID returns 422."""
        response = client.patch(
            "/api/v2/anomalie-adresse/0",
            json={"status": "canceled"},
        )
        assert response.status_code == 422


class TestAnomalieTypes:
    """Tests for different anomalie types."""

    @pytest.mark.parametrize(
        "anomalie_type",
        [
            "AnomalieAdresse.creation",
            "AnomalieAdresse.modification",
            "AnomalieAdresse.nbLogements",
            "AnomalieAdresse.batiment",
        ],
    )
    def test_all_anomalie_types(self, client: TestClient, anomalie_type: str):
        """Test all valid anomalie types can be created."""
        data = {
            "anomalie_type": anomalie_type,
            "description": f"Test for {anomalie_type}",
            "code_oi": "OIXX",
            "code_oc": "OCYY",
        }
        response = client.post("/api/v2/anomalie-adresse", json=data)
        assert response.status_code == 201
        assert response.json()["anomalie_type"] == anomalie_type
