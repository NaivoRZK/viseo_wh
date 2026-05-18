import logging
from viseo_wh.domain import CouloirDTO, set_next_letter
from viseo_wh.adapters import OdooRepository

logger = logging.getLogger(__name__)


def _extract_letter_from_num(num_couloir: str, num_depot: str) -> str:
    prefix = str(num_depot)
    if num_couloir.startswith(prefix):
        return num_couloir[len(prefix):]
    return num_couloir


def _last_letter_from_couloirs(couloirs: list[dict]) -> str | None:
    if not couloirs:
        return None
    letters = []
    for c in couloirs:
        letter = _extract_letter_from_num(c["num_couloir"], c.get("num_depot", ""))
        letters.append(letter)
    letters.sort(key=lambda x: (len(x), x))
    return letters[-1]


def generate_next_couloir_name(id_depot: int, repo: OdooRepository) -> dict:
    depot = repo.get_depot_by_id(id_depot)
    if not depot:
        raise Exception("Dépôt introuvable")
    num_depot = depot["num_depot"]

    couloirs = repo.search_couloirs(id_depot=id_depot)
    last_letter = _last_letter_from_couloirs(couloirs)
    next_letter = set_next_letter(last_letter)

    nom_couloir = next_letter
    num_couloir = f"{num_depot}{next_letter}"

    logger.info(
        "Nouveau couloir généré : num_couloir=%s, nom_couloir=%s, id_depot=%s, num_depot=%s",
        num_couloir, nom_couloir, id_depot, num_depot,
    )

    return {
        "num_couloir": num_couloir,
        "nom_couloir": nom_couloir,
        "id_depot": id_depot,
        "num_depot": str(num_depot),
    }


def create_multiple_couloirs(id_depot: int, nombre: int, repo: OdooRepository) -> list[CouloirDTO]:
    if nombre < 1:
        raise Exception("Le nombre de couloirs à créer doit être au moins 1.")
    if nombre > 100:
        raise Exception("Le nombre de couloirs à créer ne peut pas dépasser 100.")

    depot = repo.get_depot_by_id(id_depot)
    if not depot:
        raise Exception("Dépôt introuvable")
    num_depot = depot["num_depot"]

    couloirs = repo.search_couloirs(id_depot=id_depot)
    last_letter = _last_letter_from_couloirs(couloirs)
    current_letter = set_next_letter(last_letter)

    batch = []
    letters = []
    for _ in range(nombre):
        nom_couloir = current_letter
        num_couloir = f"{num_depot}{current_letter}"
        batch.append({
            "num_couloir": num_couloir,
            "nom_couloir": nom_couloir,
            "num_depot": str(num_depot),
            "id_depot": id_depot,
        })
        letters.append(current_letter)
        current_letter = set_next_letter(current_letter)

    results = repo.create_couloirs_batch(batch)
    return [
        CouloirDTO(
            num_couloir=r["num_couloir"],
            nom_couloir=r["nom_couloir"],
            id_depot=r["id_depot"],
            num_depot=r["num_depot"],
        )
        for r in results
    ]


def create_couloir(num_couloir: str, nom_couloir: str, id_depot: int | None, num_depot: str, repo: OdooRepository) -> CouloirDTO:
    if not num_couloir.strip():
        raise Exception("Le numéro de couloir ne peut pas être vide.")
    if len(num_couloir) > 10:
        raise Exception("Le numéro de couloir ne peut pas dépasser 10 caractères.")
    if not nom_couloir.strip():
        raise Exception("Le nom du couloir ne peut pas être vide.")
    if len(nom_couloir) > 50:
        raise Exception("Le nom du couloir ne peut pas dépasser 50 caractères.")

    logger.info(
        "Création couloir: num_couloir=%s, nom_couloir=%s, id_depot=%s, num_depot=%s",
        num_couloir, nom_couloir, id_depot, num_depot,
    )
    data = repo.create_couloir(
        num_couloir=num_couloir,
        nom_couloir=nom_couloir,
        id_depot=id_depot,
        num_depot=num_depot,
    )
    if not data:
        logger.error("Échec création couloir: %s", num_couloir)
        raise Exception("Erreur lors de la création du couloir dans Odoo.")
    logger.info("Couloir créé avec succès: %s", num_couloir)
    return CouloirDTO(
        num_couloir=data["num_couloir"],
        nom_couloir=data["nom_couloir"],
        id_depot=data["id_depot"],
        num_depot=data["num_depot"],
    )


def get_couloir(num_couloir: str, repo: OdooRepository) -> CouloirDTO:
    data = repo.get_couloir(num_couloir=num_couloir)
    if not data:
        raise Exception(f"Couloir '{num_couloir}' introuvable.")
    return CouloirDTO(
        num_couloir=data["num_couloir"],
        nom_couloir=data["nom_couloir"],
        id_depot=data["id_depot"],
        num_depot=data["num_depot"],
    )


def search_couloirs(num_couloir: str | None, nom_couloir: str | None, id_depot: int | None, repo: OdooRepository) -> list[CouloirDTO]:
    results = repo.search_couloirs(num_couloir=num_couloir, nom_couloir=nom_couloir, id_depot=id_depot)
    return [
        CouloirDTO(
            num_couloir=r["num_couloir"],
            nom_couloir=r["nom_couloir"],
            id_depot=r["id_depot"],
            num_depot=r["num_depot"],
        )
        for r in results
    ]


def update_couloir(num_couloir: str, nom_couloir: str | None, id_depot: int | None, num_depot: str | None, repo: OdooRepository) -> CouloirDTO:
    if nom_couloir is not None and len(nom_couloir) > 50:
        raise Exception("Le nom du couloir ne peut pas dépasser 50 caractères.")

    data = repo.update_couloir(
        num_couloir=num_couloir,
        nom_couloir=nom_couloir,
        id_depot=id_depot,
        num_depot=num_depot,
    )
    if not data:
        raise Exception(f"Couloir '{num_couloir}' introuvable.")
    return CouloirDTO(
        num_couloir=data["num_couloir"],
        nom_couloir=data["nom_couloir"],
        id_depot=data["id_depot"],
        num_depot=data["num_depot"],
    )


def delete_couloir(num_couloir: str, repo: OdooRepository) -> None:
    success = repo.delete_couloir(num_couloir=num_couloir)
    if not success:
        raise Exception(f"Impossible de supprimer le couloir '{num_couloir}'.")
