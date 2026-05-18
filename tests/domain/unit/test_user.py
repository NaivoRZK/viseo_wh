import pytest
from viseo_wh.domain import UserDTO


class TestUserDTO:
    def test_create_user_dto(self):
        user = UserDTO(user_id=1, email="test@example.com", login="testuser")
        assert user.user_id == 1
        assert user.email == "test@example.com"
        assert user.login == "testuser"

    def test_user_dto_is_immutable(self):
        user = UserDTO(user_id=1, email="test@example.com", login="testuser")
        with pytest.raises(AttributeError):
            user.user_id = 2
