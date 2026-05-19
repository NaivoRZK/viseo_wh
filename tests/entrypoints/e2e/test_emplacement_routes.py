import pytest
from unittest.mock import MagicMock
from viseo_wh.entrypoints.auth_routes import create_app


@pytest.fixture
def mock_repo():
    return MagicMock()


@pytest.fixture
def client(mock_repo):
    app = create_app(repo=mock_repo)
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def _set_access_token(client, user_id=1, email="admin@test.com", login="admin"):
    from viseo_wh.service_layer.token_service import generate_access_token
    token = generate_access_token(user_id=user_id, email=email, login=login)
    client.set_cookie("access_token", token)


class TestEmplacementQRCodePDFRoute:
    def test_pdf_success(self, client, mock_repo):
        mock_repo.get_rack.return_value = {
            "id": 5, "nb_rangee": 2, "nb_niveau": 2, "num_rack": "R01",
        }
        _set_access_token(client)

        response = client.post("/emplacements/qrcode-pdf", json={
            "nom_dept": "DepotA",
            "couloir": "C01",
            "rack": "R01",
        })

        assert response.status_code == 200
        assert response.content_type == "application/pdf"
        assert response.data.startswith(b"%PDF")

    def test_missing_fields(self, client, mock_repo):
        _set_access_token(client)

        response = client.post("/emplacements/qrcode-pdf", json={
            "nom_dept": "DepotA",
            "couloir": "C01",
        })

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data

    def test_missing_all_fields(self, client, mock_repo):
        _set_access_token(client)

        response = client.post("/emplacements/qrcode-pdf", json={})

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data

    def test_unauthorized(self, client, mock_repo):
        response = client.post("/emplacements/qrcode-pdf", json={
            "nom_dept": "DepotA",
            "couloir": "C01",
            "rack": "R01",
        })

        assert response.status_code == 401

    def test_rack_not_found_returns_400(self, client, mock_repo):
        mock_repo.get_rack.return_value = None
        _set_access_token(client)

        response = client.post("/emplacements/qrcode-pdf", json={
            "nom_dept": "DepotA",
            "couloir": "C01",
            "rack": "INVALID",
        })

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data
