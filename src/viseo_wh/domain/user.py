from dataclasses import dataclass

@dataclass(frozen=True)
class UserDTO: 
    user_id: int
    email: str
    login: str
