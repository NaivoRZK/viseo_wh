from viseo_wh.domain import DepotDTO
from viseo_wh.adapters import OdooRepository


def create_depot(num_depot: int, nom_depot: str, contenu_depot: str, usr: str, repo: OdooRepository) -> DepotDTO:
    if not nom_depot.strip():
        raise Exception("Le nom du dépôt ne peut pas être vide.")
    if len(nom_depot) > 75:
        raise Exception("Le nom du dépôt ne peut pas dépasser 75 caractères.")
    if len(contenu_depot) > 175:
        raise Exception("Le contenu du dépôt ne peut pas dépasser 175 caractères.")
    if num_depot <= 0:
        raise Exception("Le numéro de dépôt doit être un entier positif.")
    if not usr.strip():
        raise Exception("L'utilisateur est requis.")

    data = repo.create_depot(
        num_depot=num_depot,
        nom_depot=nom_depot,
        contenu_depot=contenu_depot,
        usr=usr,
    )
    if not data:
        raise Exception("Erreur lors de la création du dépôt dans Odoo.")
    return DepotDTO(
        id=data["id"],
        num_depot=data["num_depot"],
        nom_depot=data["nom_depot"],
        contenu_depot=data["contenu_depot"],
        usr=data["usr"],
    )


def get_depot(num_depot: int, repo: OdooRepository) -> DepotDTO:
    data = repo.get_depot(num_depot=num_depot)
    if not data:
        raise Exception(f"Dépôt numéro {num_depot} introuvable.")
    return DepotDTO(
        id=data["id"],
        num_depot=data["num_depot"],
        nom_depot=data["nom_depot"],
        contenu_depot=data["contenu_depot"],
        usr=data["usr"],
    )


def search_depots(nom: str | None, usr: str | None, repo: OdooRepository) -> list[DepotDTO]:
    results = repo.search_depots(nom=nom, usr=usr)
    return [
        DepotDTO(
            id=r["id"],
            num_depot=r["num_depot"],
            nom_depot=r["nom_depot"],
            contenu_depot=r["contenu_depot"],
            usr=r["usr"],
        )
        for r in results
    ]


def update_depot(num_depot: int, nom_depot: str | None, contenu_depot: str | None, usr: str | None, repo: OdooRepository) -> DepotDTO:
    if nom_depot is not None and len(nom_depot) > 75:
        raise Exception("Le nom du dépôt ne peut pas dépasser 75 caractères.")
    if contenu_depot is not None and len(contenu_depot) > 175:
        raise Exception("Le contenu du dépôt ne peut pas dépasser 175 caractères.")

    data = repo.update_depot(
        num_depot=num_depot,
        nom_depot=nom_depot,
        contenu_depot=contenu_depot,
        usr=usr,
    )
    if not data:
        raise Exception(f"Dépôt numéro {num_depot} introuvable.")
    return DepotDTO(
        id=data["id"],
        num_depot=data["num_depot"],
        nom_depot=data["nom_depot"],
        contenu_depot=data["contenu_depot"],
        usr=data["usr"],
    )


def delete_depot(num_depot: int, repo: OdooRepository) -> None:
    success = repo.delete_depot(num_depot=num_depot)
    if not success:
        raise Exception(f"Impossible de supprimer le dépôt numéro {num_depot}.")
