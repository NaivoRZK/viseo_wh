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


class TestCreateCouloirRoute:
    def test_create_success(self, client, mock_repo):
        mock_repo.create_couloir.return_value = {
            "num_couloir": "C01", "nom_couloir": "A", "id_depot": 5, "num_depot": "100",
        }
        _set_access_token(client)

        response = client.post("/couloirs", json={
            "num_couloir": "C01", "nom_couloir": "A", "id_depot": 5, "num_depot": "100",
        })

        assert response.status_code == 201
        data = response.get_json()
        assert data["num_couloir"] == "C01"
        assert data["nom_couloir"] == "A"

    def test_create_unauthorized(self, client, mock_repo):
        response = client.post("/couloirs", json={
            "num_couloir": "C01", "nom_couloir": "A", "id_depot": None, "num_depot": "",
        })
        assert response.status_code == 401

    def test_create_validation_error(self, client, mock_repo):
        _set_access_token(client)

        response = client.post("/couloirs", json={
            "num_couloir": "", "nom_couloir": "A", "id_depot": None, "num_depot": "",
        })

        assert response.status_code == 400
        assert "error" in response.get_json()


class TestGetCouloirRoute:
    def test_get_success(self, client, mock_repo):
        mock_repo.get_couloir.return_value = {
            "num_couloir": "C01", "nom_couloir": "A", "id_depot": 5, "num_depot": "100",
        }
        _set_access_token(client)

        response = client.get("/couloirs/C01")

        assert response.status_code == 200
        assert response.get_json()["num_couloir"] == "C01"

    def test_get_not_found(self, client, mock_repo):
        mock_repo.get_couloir.return_value = None
        _set_access_token(client)

        response = client.get("/couloirs/XXX")
        assert response.status_code == 404

    def test_get_unauthorized(self, client, mock_repo):
        response = client.get("/couloirs/C01")
        assert response.status_code == 401


class TestSearchCouloirsRoute:
    def test_search(self, client, mock_repo):
        mock_repo.search_couloirs.return_value = [
            {"num_couloir": "C01", "nom_couloir": "A", "id_depot": 5, "num_depot": "100"},
        ]
        _set_access_token(client)

        response = client.get("/couloirs?num_couloir=C01")

        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]["num_couloir"] == "C01"

    def test_search_empty(self, client, mock_repo):
        mock_repo.search_couloirs.return_value = []
        _set_access_token(client)

        response = client.get("/couloirs?nom_couloir=NotFound")

        assert response.status_code == 200
        assert response.get_json() == []

    def test_search_unauthorized(self, client, mock_repo):
        response = client.get("/couloirs")
        assert response.status_code == 401


class TestUpdateCouloirRoute:
    def test_update_success(self, client, mock_repo):
        mock_repo.update_couloir.return_value = {
            "num_couloir": "C01", "nom_couloir": "B", "id_depot": 10, "num_depot": "200",
        }
        _set_access_token(client)

        response = client.put("/couloirs/C01", json={"nom_couloir": "B"})

        assert response.status_code == 200
        assert response.get_json()["nom_couloir"] == "B"

    def test_update_not_found(self, client, mock_repo):
        mock_repo.update_couloir.return_value = None
        _set_access_token(client)

        response = client.put("/couloirs/XXX", json={"nom_couloir": "B"})
        assert response.status_code == 400

    def test_update_unauthorized(self, client, mock_repo):
        response = client.put("/couloirs/C01", json={"nom_couloir": "B"})
        assert response.status_code == 401


class TestDeleteCouloirRoute:
    def test_delete_success(self, client, mock_repo):
        mock_repo.delete_couloir.return_value = True
        _set_access_token(client)

        response = client.delete("/couloirs/C01")

        assert response.status_code == 200

    def test_delete_not_found(self, client, mock_repo):
        mock_repo.delete_couloir.return_value = False
        _set_access_token(client)

        response = client.delete("/couloirs/XXX")
        assert response.status_code == 400

    def test_delete_unauthorized(self, client, mock_repo):
        response = client.delete("/couloirs/C01")
        assert response.status_code == 401
