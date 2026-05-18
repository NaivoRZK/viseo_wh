from dataclasses import dataclass


@dataclass(frozen=True)
class DepotDTO:
    id: int
    num_depot: int
    nom_depot: str
    contenu_depot: str
    usr: str
