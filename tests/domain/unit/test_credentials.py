import pytest
from viseo_wh.domain import Login, Password


class TestLogin:
    def test_valid_email_login(self):
        login = Login(value="user@example.com")
        assert login.value == "user@example.com"

    def test_admin_login_is_valid(self):
        login = Login(value="admin")
        assert login.value == "admin"

    def test_invalid_login_raises_value_error(self):
        with pytest.raises(ValueError, match="doit être un email valide"):
            Login(value="invalid-login")

    def test_login_without_at_sign_raises_error(self):
        with pytest.raises(ValueError, match="doit être un email valide"):
            Login(value="userexample.com")

    def test_login_without_domain_raises_error(self):
        with pytest.raises(ValueError, match="doit être un email valide"):
            Login(value="user@.com")

    def test_empty_login_raises_error(self):
        with pytest.raises(ValueError, match="doit être un email valide"):
            Login(value="")


class TestPassword:
    def test_valid_password(self):
        password = Password(value="securePass123!")
        assert password.value == "securePass123!"

    def test_empty_password_raises_value_error(self):
        with pytest.raises(ValueError, match="vide ou ne contient que des espaces"):
            Password(value="")

    def test_whitespace_only_password_raises_value_error(self):
        with pytest.raises(ValueError, match="vide ou ne contient que des espaces"):
            Password(value="   ")

    def test_password_with_spaces_is_valid(self):
        password = Password(value="my pass word")
        assert password.value == "my pass word"
