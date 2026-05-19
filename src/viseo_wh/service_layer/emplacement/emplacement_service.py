import logging
import string
import io
import base64
import qrcode
from viseo_wh.domain import EmplacementDTO
from viseo_wh.adapters import OdooRepository

logger = logging.getLogger(__name__)


def _generate_qr_base64(data: str) -> str:
    qr = qrcode.make(data)
    buffered = io.BytesIO()
    qr.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


def create_emplacement(num_emplacement: str, num_rack_id: int,
                       num_niveau: int, num_rangee: str,
                       repo: OdooRepository) -> EmplacementDTO:
    if not num_emplacement.strip():
        raise Exception("Le numéro d'emplacement ne peut pas être vide.")
    if num_niveau < 0:
        raise Exception("Le niveau ne peut pas être négatif.")
    if not num_rangee.strip() or len(num_rangee) != 1:
        raise Exception("La rangée doit être un seul caractère.")

    logger.info("Création emplacement: %s, rack=%s", num_emplacement, num_rack_id)
    data = repo.create_emplacement(
        num_emplacement=num_emplacement,
        num_rack_id=num_rack_id,
        num_niveau=num_niveau,
        num_rangee=num_rangee,
    )
    if not data:
        raise Exception("Erreur lors de la création de l'emplacement dans Odoo.")
    logger.info("Emplacement créé: %s", num_emplacement)
    return EmplacementDTO(**data)


def get_emplacement(num_emplacement: str, repo: OdooRepository) -> EmplacementDTO:
    data = repo.get_emplacement(num_emplacement=num_emplacement)
    if not data:
        raise Exception(f"Emplacement '{num_emplacement}' introuvable.")
    return EmplacementDTO(**data)


def search_emplacements(num_emplacement: str | None = None,
                        num_rack_id: int | None = None,
                        repo: OdooRepository = None) -> list[EmplacementDTO]:
    results = repo.search_emplacements(num_emplacement=num_emplacement, num_rack_id=num_rack_id)
    return [EmplacementDTO(**r) for r in results]


def update_emplacement(num_emplacement: str,
                       volume_occupe: float | None = None,
                       volume_libre: float | None = None,
                       charge_occupee: float | None = None,
                       charge_libre: float | None = None,
                       repo: OdooRepository = None) -> EmplacementDTO:
    data = repo.update_emplacement(
        num_emplacement=num_emplacement,
        volume_occupe=volume_occupe,
        volume_libre=volume_libre,
        charge_occupee=charge_occupee,
        charge_libre=charge_libre,
    )
    if not data:
        raise Exception(f"Emplacement '{num_emplacement}' introuvable.")
    return EmplacementDTO(**data)


def delete_emplacement(num_emplacement: str, repo: OdooRepository) -> None:
    success = repo.delete_emplacement(num_emplacement=num_emplacement)
    if not success:
        raise Exception(f"Impossible de supprimer l'emplacement '{num_emplacement}'.")


def get_emplacements_by_rack(num_rack_id: int, repo: OdooRepository) -> list[EmplacementDTO]:
    results = repo.get_emplacements_by_rack(num_rack_id=num_rack_id)
    return [EmplacementDTO(**r) for r in results]


def generate_emplacements_for_rack(num_rack: str, repo: OdooRepository) -> list[dict]:
    rack_data = repo.get_rack(num_rack=num_rack)
    if not rack_data:
        raise Exception(f"Rack '{num_rack}' introuvable.")

    rack_id = rack_data.get("id")
    if not rack_id:
        raise Exception(f"Impossible de récupérer l'ID Odoo du rack '{num_rack}'.")

    nb_rangee = rack_data.get("nb_rangee", 0)
    nb_niveau = rack_data.get("nb_niveau", 0)
    if nb_rangee <= 0 or nb_niveau <= 0:
        raise Exception(f"Le rack '{num_rack}' a une configuration invalide (rangees={nb_rangee}, niveaux={nb_niveau}).")

    alphabet = list(string.ascii_uppercase)
    created = []
    errors = []

    for i in range(nb_rangee):
        num_rangee = alphabet[i]
        for j in range(nb_niveau):
            num_niveau = j
            num_emplacement = f"{num_rack.upper()}{num_rangee}{num_niveau}"

            emp = repo.create_emplacement(
                num_emplacement=num_emplacement,
                num_rack_id=rack_id,
                num_niveau=num_niveau,
                num_rangee=num_rangee,
            )
            if emp:
                qr_b64 = _generate_qr_base64(num_emplacement)
                created.append({
                    "num_emplacement": num_emplacement,
                    "qr_code_base64": qr_b64,
                })
            else:
                errors.append(num_emplacement)
                logger.error("Échec de création de l'emplacement %s pour le rack %s", num_emplacement, num_rack)

    logger.info("%d emplacements générés sur %d pour le rack %s", len(created), nb_rangee * nb_niveau, num_rack)
    if errors:
        logger.warning("Échec de création pour %d emplacement(s): %s", len(errors), errors)

    if not created:
        raise Exception(f"Aucun emplacement n'a pu être créé pour le rack '{num_rack}'.")

    return created


def _generate_qr_image(data: str) -> bytes:
    qr = qrcode.make(data)
    buffered = io.BytesIO()
    qr.save(buffered, format="PNG")
    buffered.seek(0)
    return buffered.read()


def _build_qrcode_pdf(labels: list[dict]) -> bytes:
    from fpdf import FPDF

    if not labels:
        raise Exception("Aucun QR code à générer.")

    _LABEL_W = 30
    _LABEL_H = 40
    _COLS = 6
    _ROWS = 6
    _MARGIN = 15

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()

    for i, label in enumerate(labels):
        col = i % _COLS
        row = (i % (_COLS * _ROWS)) // _COLS
        x = _MARGIN + col * _LABEL_W
        y = _MARGIN + row * _LABEL_H

        if i > 0 and i % (_COLS * _ROWS) == 0:
            pdf.add_page()
            col = 0
            row = 0
            x = _MARGIN
            y = _MARGIN

        img_data = io.BytesIO(label["qr_image"])
        pdf.image(img_data, x=x + 2.5, y=y + 3, w=25, h=25)

        pdf.set_xy(x, y + 30)
        pdf.set_font("Helvetica", "B", 8)
        pdf.cell(_LABEL_W, 8, label["emplacement"], align="C")

        pdf.rect(x, y, _LABEL_W, _LABEL_H)

    return bytes(pdf.output())


def generate_emplacement_qrcode_pdf(nom_dept: str, couloir: str, rack: str, repo: OdooRepository) -> bytes:
    rack_data = repo.get_rack(num_rack=rack)
    if not rack_data:
        raise Exception(f"Rack '{rack}' introuvable.")

    nb_rangee = rack_data.get("nb_rangee", 0)
    nb_niveau = rack_data.get("nb_niveau", 0)
    if nb_rangee <= 0 or nb_niveau <= 0:
        raise Exception(f"Le rack '{rack}' a une configuration invalide (rangees={nb_rangee}, niveaux={nb_niveau}).")

    alphabet = list(string.ascii_uppercase)
    labels = []

    for i in range(nb_rangee):
        num_rangee = alphabet[i]
        for j in range(nb_niveau):
            num_emplacement = f"{rack.upper()}{num_rangee}{j}"
            qr_data = num_emplacement
            qr_img = _generate_qr_image(qr_data)
            labels.append({
                "qr_image": qr_img,
                "emplacement": num_emplacement,
                "dept": nom_dept,
                "couloir": couloir,
                "rangee": num_rangee,
                "niveau": j,
            })

    if not labels:
        raise Exception(f"Aucun emplacement à générer pour le rack '{rack}'.")

    return _build_qrcode_pdf(labels)


def update_emplacement_properties(num_emplacement: str, repo: OdooRepository) -> dict:
    result = repo.update_emplacement_properties(num_emplacement=num_emplacement)
    if not result:
        raise Exception(f"Impossible de mettre à jour les propriétés de '{num_emplacement}'.")
    if "error" in result:
        raise Exception(result["error"])
    return result
