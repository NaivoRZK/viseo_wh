import logging
from viseo_wh.domain import RackDTO
from viseo_wh.adapters import OdooRepository

logger = logging.getLogger(__name__)


def auto_generate_rack(num_couloir: int, couloir_num_couloir: str,
                       nb_rangee: int, nb_niveau: int,
                       charge_max: float, hauteur_case: float,
                       largeur_case: float, profondeur_case: float,
                       repo: OdooRepository) -> dict:
    num_rack_dans_couloir = repo.get_next_rack_number(num_couloir)
    num_rack = f"{couloir_num_couloir.upper()}{num_rack_dans_couloir}"

    logger.info(
        "Rack auto-généré: num_rack=%s, num_couloir=%s, num_rack_dans_couloir=%d",
        num_rack, num_couloir, num_rack_dans_couloir,
    )

    return {
        "num_rack": num_rack,
        "num_couloir": num_couloir,
        "num_rack_dans_couloir": num_rack_dans_couloir,
        "nb_rangee": nb_rangee,
        "nb_niveau": nb_niveau,
        "charge_max": charge_max,
        "hauteur_case": hauteur_case,
        "largeur_case": largeur_case,
        "profondeur_case": profondeur_case,
    }


def create_rack(num_rack: str, num_couloir: int, num_rack_dans_couloir: int,
                nb_rangee: int, nb_niveau: int, charge_max: float,
                hauteur_case: float, largeur_case: float, profondeur_case: float,
                repo: OdooRepository) -> RackDTO:
    if not num_rack.strip():
        raise Exception("Le numéro de rack ne peut pas être vide.")
    if nb_rangee < 1:
        raise Exception("Le nombre de rangées doit être au moins 1.")
    if nb_niveau < 1:
        raise Exception("Le nombre de niveaux doit être au moins 1.")
    if charge_max < 0:
        raise Exception("La charge maximale ne peut pas être négative.")

    logger.info(
        "Création rack: num_rack=%s, num_couloir=%s, pos=%d",
        num_rack, num_couloir, num_rack_dans_couloir,
    )

    data = repo.create_rack(
        num_rack=num_rack,
        num_couloir=num_couloir,
        num_rack_dans_couloir=num_rack_dans_couloir,
        nb_rangee=nb_rangee,
        nb_niveau=nb_niveau,
        charge_max=charge_max,
        hauteur_case=hauteur_case,
        largeur_case=largeur_case,
        profondeur_case=profondeur_case,
    )
    if not data:
        logger.error("Échec création rack: %s", num_rack)
        raise Exception("Erreur lors de la création du rack dans Odoo.")
    logger.info("Rack créé avec succès: %s", num_rack)
    return RackDTO(
        num_rack=data["num_rack"],
        num_couloir=data["num_couloir"],
        num_rack_dans_couloir=data["num_rack_dans_couloir"],
        nb_rangee=data["nb_rangee"],
        nb_niveau=data["nb_niveau"],
        charge_max=data["charge_max"],
        hauteur_case=data["hauteur_case"],
        largeur_case=data["largeur_case"],
        profondeur_case=data["profondeur_case"],
        nb_cases=data["nb_cases"],
        volume_case=data["volume_case"],
        charge_max_case=data["charge_max_case"],
    )


def get_rack(num_rack: str, repo: OdooRepository) -> RackDTO:
    data = repo.get_rack(num_rack=num_rack)
    if not data:
        raise Exception(f"Rack '{num_rack}' introuvable.")
    return RackDTO(
        num_rack=data["num_rack"],
        num_couloir=data["num_couloir"],
        num_rack_dans_couloir=data["num_rack_dans_couloir"],
        nb_rangee=data["nb_rangee"],
        nb_niveau=data["nb_niveau"],
        charge_max=data["charge_max"],
        hauteur_case=data["hauteur_case"],
        largeur_case=data["largeur_case"],
        profondeur_case=data["profondeur_case"],
        nb_cases=data["nb_cases"],
        volume_case=data["volume_case"],
        charge_max_case=data["charge_max_case"],
    )


def search_racks(num_rack: str | None, num_couloir: int | None,
                 num_rack_dans_couloir: int | None,
                 repo: OdooRepository) -> list[RackDTO]:
    results = repo.search_racks(
        num_rack=num_rack,
        num_couloir=num_couloir,
        num_rack_dans_couloir=num_rack_dans_couloir,
    )
    return [
        RackDTO(
            num_rack=r["num_rack"],
            num_couloir=r["num_couloir"],
            num_rack_dans_couloir=r["num_rack_dans_couloir"],
            nb_rangee=r["nb_rangee"],
            nb_niveau=r["nb_niveau"],
            charge_max=r["charge_max"],
            hauteur_case=r["hauteur_case"],
            largeur_case=r["largeur_case"],
            profondeur_case=r["profondeur_case"],
            nb_cases=r["nb_cases"],
            volume_case=r["volume_case"],
            charge_max_case=r["charge_max_case"],
        )
        for r in results
    ]


def update_rack(num_rack: str, nb_rangee: int | None, nb_niveau: int | None,
                charge_max: float | None, hauteur_case: float | None,
                largeur_case: float | None, profondeur_case: float | None,
                repo: OdooRepository) -> RackDTO:
    if nb_rangee is not None and nb_rangee < 1:
        raise Exception("Le nombre de rangées doit être au moins 1.")
    if nb_niveau is not None and nb_niveau < 1:
        raise Exception("Le nombre de niveaux doit être au moins 1.")
    if charge_max is not None and charge_max < 0:
        raise Exception("La charge maximale ne peut pas être négative.")

    data = repo.update_rack(
        num_rack=num_rack,
        nb_rangee=nb_rangee,
        nb_niveau=nb_niveau,
        charge_max=charge_max,
        hauteur_case=hauteur_case,
        largeur_case=largeur_case,
        profondeur_case=profondeur_case,
    )
    if not data:
        raise Exception(f"Rack '{num_rack}' introuvable.")
    return RackDTO(
        num_rack=data["num_rack"],
        num_couloir=data["num_couloir"],
        num_rack_dans_couloir=data["num_rack_dans_couloir"],
        nb_rangee=data["nb_rangee"],
        nb_niveau=data["nb_niveau"],
        charge_max=data["charge_max"],
        hauteur_case=data["hauteur_case"],
        largeur_case=data["largeur_case"],
        profondeur_case=data["profondeur_case"],
        nb_cases=data["nb_cases"],
        volume_case=data["volume_case"],
        charge_max_case=data["charge_max_case"],
    )


def create_multiple_racks(num_couloir: int, couloir_num_couloir: str, nombre: int,
                          nb_rangee: int, nb_niveau: int, charge_max: float,
                          hauteur_case: float, largeur_case: float, profondeur_case: float,
                          repo: OdooRepository) -> list[RackDTO]:
    if nombre < 1:
        raise Exception("Le nombre de racks à créer doit être au moins 1.")
    if nombre > 100:
        raise Exception("Le nombre de racks à créer ne peut pas dépasser 100.")

    next_num = repo.get_next_rack_number(num_couloir)

    batch = []
    for i in range(nombre):
        num_rack = f"{couloir_num_couloir.upper()}{next_num + i}"
        batch.append({
            "num_rack": num_rack,
            "num_couloir": num_couloir,
            "num_rack_dans_couloir": next_num + i,
            "nb_rangee": nb_rangee,
            "nb_niveau": nb_niveau,
            "charge_max": charge_max,
            "hauteur_case": hauteur_case,
            "largeur_case": largeur_case,
            "profondeur_case": profondeur_case,
        })

    results = repo.create_racks_batch(batch)
    return [
        RackDTO(
            num_rack=r["num_rack"],
            num_couloir=r["num_couloir"],
            num_rack_dans_couloir=r["num_rack_dans_couloir"],
            nb_rangee=r["nb_rangee"],
            nb_niveau=r["nb_niveau"],
            charge_max=r["charge_max"],
            hauteur_case=r["hauteur_case"],
            largeur_case=r["largeur_case"],
            profondeur_case=r["profondeur_case"],
            nb_cases=r["nb_cases"],
            volume_case=r["volume_case"],
            charge_max_case=r["charge_max_case"],
        )
        for r in results
    ]


def delete_rack(num_rack: str, repo: OdooRepository) -> None:
    success = repo.delete_rack(num_rack=num_rack)
    if not success:
        raise Exception(f"Impossible de supprimer le rack '{num_rack}'.")


def get_racks_by_couloir(num_couloir: int, repo: OdooRepository) -> list[RackDTO]:
    results = repo.get_racks_by_couloir(num_couloir=num_couloir)
    return [
        RackDTO(
            num_rack=r["num_rack"],
            num_couloir=r["num_couloir"],
            num_rack_dans_couloir=r["num_rack_dans_couloir"],
            nb_rangee=r["nb_rangee"],
            nb_niveau=r["nb_niveau"],
            charge_max=r["charge_max"],
            hauteur_case=r["hauteur_case"],
            largeur_case=r["largeur_case"],
            profondeur_case=r["profondeur_case"],
            nb_cases=r["nb_cases"],
            volume_case=r["volume_case"],
            charge_max_case=r["charge_max_case"],
        )
        for r in results
    ]
