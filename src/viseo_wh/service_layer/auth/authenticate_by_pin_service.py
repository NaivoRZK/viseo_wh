from viseo_wh.domain import UserDTO, Pin
from viseo_wh.adapters import OdooRepository


def authenticate_by_pin(pin_raw: str, repo: OdooRepository) -> UserDTO:
    try:
        validated_pin = Pin(pin_raw)
    except ValueError as e:
        raise Exception(f"Erreur de format : {e}")

    employee_data = repo.get_employee_by_pin(pin=validated_pin.value)

    if not employee_data:
        raise Exception("Authentification échouée : code PIN incorrect ou employé non trouvé.")

    if not employee_data.get('user_id'):
        raise Exception("Cet employé n'a pas de compte utilisateur associé.")

    return UserDTO(
        user_id=employee_data['user_id'],
        email=employee_data.get('work_email', ''),
        login=employee_data['name']
    )
