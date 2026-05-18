from dataclasses import dataclass
import re

@dataclass(frozen=True)
class Login:
    value: str
    def __post_init__(self):
        if self.value == "admin":
            return
        email_pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        if not re.match(email_pattern, self.value):
            raise ValueError(f"L'identifiant '{self.value}' doit être un email valide.")
   
@dataclass(frozen=True)
class Password:
    value: str
    def __post_init__(self):
        if not self.value.strip():
            raise ValueError("Le password est vide ou ne contient que des espaces.")

@dataclass(frozen=True)
class Pin:
    value: str
    def __post_init__(self):
        if not self.value.strip():
            raise ValueError("Le code PIN est vide.")
        if not self.value.isdigit():
            raise ValueError("Le code PIN doit contenir uniquement des chiffres.")
        if len(self.value) < 4:
            raise ValueError("Le code PIN doit contenir au moins 4 chiffres.")
