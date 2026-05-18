from dataclasses import dataclass


@dataclass(frozen=True)
class RackDTO:
    num_rack: str
    num_couloir: int | None
    num_rack_dans_couloir: int
    nb_rangee: int
    nb_niveau: int
    charge_max: float
    hauteur_case: float
    largeur_case: float
    profondeur_case: float
    nb_cases: int
    volume_case: float
    charge_max_case: float
