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


class TestCreateDepotRoute:
    def test_create_depot_success(self, client, mock_repo):
        mock_repo.create_depot.return_value = {
            "id": 42,
            "num_depot": 100,
            "nom_depot": "Entrepôt A",
            "contenu_depot": "Pièces détachées",
            "usr": "jdoe",
        }
        _set_access_token(client)

        response = client.post("/depots", json={
            "num_depot": 100,
            "nom_depot": "Entrepôt A",
            "contenu_depot": "Pièces détachées",
            "usr": "jdoe",
        })

        assert response.status_code == 201
        data = response.get_json()
        assert data["id"] == 42
        assert data["num_depot"] == 100
        assert data["nom_depot"] == "Entrepôt A"

    def test_create_depot_unauthorized(self, client, mock_repo):
        response = client.post("/depots", json={
            "num_depot": 1, "nom_depot": "Test", "contenu_depot": "", "usr": "admin",
        })
        assert response.status_code == 401

    def test_create_depot_validation_error(self, client, mock_repo):
        _set_access_token(client)

        response = client.post("/depots", json={
            "num_depot": 1, "nom_depot": "", "contenu_depot": "", "usr": "admin",
        })

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data


class TestGetDepotRoute:
    def test_get_depot_success(self, client, mock_repo):
        mock_repo.get_depot.return_value = {
            "id": 42,
            "num_depot": 100,
            "nom_depot": "Entrepôt A",
            "contenu_depot": "Pièces",
            "usr": "jdoe",
        }
        _set_access_token(client)

        response = client.get("/depots/100")

        assert response.status_code == 200
        data = response.get_json()
        assert data["id"] == 42
        assert data["num_depot"] == 100

    def test_get_depot_not_found(self, client, mock_repo):
        mock_repo.get_depot.return_value = None
        _set_access_token(client)

        response = client.get("/depots/999")

        assert response.status_code == 404

    def test_get_depot_unauthorized(self, client, mock_repo):
        response = client.get("/depots/1")
        assert response.status_code == 401


class TestSearchDepotsRoute:
    def test_search_by_nom(self, client, mock_repo):
        mock_repo.search_depots.return_value = [
            {"id": 1, "num_depot": 1, "nom_depot": "Entrepôt A", "contenu_depot": "", "usr": "jdoe"},
        ]
        _set_access_token(client)

        response = client.get("/depots?nom=Entrepôt")

        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]["nom_depot"] == "Entrepôt A"

    def test_search_empty_results(self, client, mock_repo):
        mock_repo.search_depots.return_value = []
        _set_access_token(client)

        response = client.get("/depots?nom=NotFound")

        assert response.status_code == 200
        assert response.get_json() == []

    def test_search_unauthorized(self, client, mock_repo):
        response = client.get("/depots")
        assert response.status_code == 401


class TestUpdateDepotRoute:
    def test_update_depot_success(self, client, mock_repo):
        mock_repo.update_depot.return_value = {
            "id": 42,
            "num_depot": 100,
            "nom_depot": "Updated Name",
            "contenu_depot": "Updated Content",
            "usr": "newuser",
        }
        _set_access_token(client)

        response = client.put("/depots/100", json={
            "nom_depot": "Updated Name",
            "usr": "newuser",
        })

        assert response.status_code == 200
        data = response.get_json()
        assert data["id"] == 42
        assert data["nom_depot"] == "Updated Name"

    def test_update_depot_not_found(self, client, mock_repo):
        mock_repo.update_depot.return_value = None
        _set_access_token(client)

        response = client.put("/depots/999", json={"nom_depot": "Test"})

        assert response.status_code == 400

    def test_update_depot_unauthorized(self, client, mock_repo):
        response = client.put("/depots/1", json={"nom_depot": "Test"})
        assert response.status_code == 401


class TestDeleteDepotRoute:
    def test_delete_depot_success(self, client, mock_repo):
        mock_repo.delete_depot.return_value = True
        _set_access_token(client)

        response = client.delete("/depots/100")

        assert response.status_code == 200

    def test_delete_depot_not_found(self, client, mock_repo):
        mock_repo.delete_depot.return_value = False
        _set_access_token(client)

        response = client.delete("/depots/999")

        assert response.status_code == 400

    def test_delete_depot_unauthorized(self, client, mock_repo):
        response = client.delete("/depots/1")
        assert response.status_code == 401
