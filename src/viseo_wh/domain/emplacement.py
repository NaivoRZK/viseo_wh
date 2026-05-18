from dataclasses import dataclass


@dataclass(frozen=True)
class EmplacementDTO:
    num_emplacement: str
    num_rack_id: int | None
    num_niveau: int
    num_rangee: str
    quantite: int
    qrcode: str | None
    volume_occupe: float
    volume_libre: float
    charge_occupee: float
    charge_libre: float
