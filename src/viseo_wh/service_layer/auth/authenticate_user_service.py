from viseo_wh.domain import UserDTO, Login, Password
from viseo_wh.adapters import OdooRepository


def authenticate_user(login: str, password_raw: str, repo: OdooRepository) -> UserDTO:
    try:
        validated_login = Login(login)
        pwd = Password(password_raw)

    except ValueError as e:
        raise Exception(f"Erreur de format : {e}")

    user_data = repo.get_user_by_credentials(
        login=validated_login.value,
        password=pwd.value
    )

    if not user_data:
        raise Exception("Authentification échouée : identifiants Odoo incorrects.")

    return UserDTO(
        user_id=user_data['id'],
        email=user_data['email'],
        login=user_data['login']
    )
