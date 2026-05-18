from .common import login_required


def _format_nom(num_couloir: str, nom_couloir: str, num_depot: str) -> str:
    if nom_couloir.startswith("Couloir "):
        return nom_couloir
    prefix = str(num_depot)
    if num_couloir.startswith(prefix):
        letter = num_couloir[len(prefix):]
        return f"Couloir {letter}"
    return nom_couloir


def _couloir_to_dict(couloir) -> dict:
    return {
        "num_couloir": couloir.num_couloir,
        "nom_couloir": _format_nom(couloir.num_couloir, couloir.nom_couloir, couloir.num_depot),
        "id_depot": couloir.id_depot,
        "num_depot": couloir.num_depot,
    }


def create_couloir_routes(app, repo):
    from flask import request, jsonify
    from viseo_wh.service_layer.couloir import (
        create_couloir, get_couloir, search_couloirs,
        update_couloir, delete_couloir, generate_next_couloir_name,
        create_multiple_couloirs,
    )

    @app.route('/couloirs/generate-next/<int:id_depot>', methods=['GET'])
    @login_required
    def couloir_generate_next(id_depot):
        try:
            result = generate_next_couloir_name(id_depot=id_depot, repo=repo)
            result["nom_couloir"] = _format_nom(result["num_couloir"], result["nom_couloir"], result["num_depot"])
            return jsonify(result), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/couloirs', methods=['POST'])
    @login_required
    def couloir_create():
        data = request.json or {}
        try:
            auto_generate = data.get("auto_generate", False)

            if auto_generate:
                id_depot = data.get("id_depot")
                if not id_depot:
                    return jsonify({"error": "id_depot requis pour auto_generate"}), 400

                nombre = data.get("nombre", 1)

                if nombre > 1:
                    couloirs = create_multiple_couloirs(id_depot=id_depot, nombre=nombre, repo=repo)
                    return jsonify([_couloir_to_dict(c) for c in couloirs]), 201

                generated = generate_next_couloir_name(id_depot=id_depot, repo=repo)
                data["num_couloir"] = generated["num_couloir"]
                data["nom_couloir"] = generated["nom_couloir"]
                data["num_depot"] = generated["num_depot"]

            couloir = create_couloir(
                num_couloir=data.get("num_couloir", ""),
                nom_couloir=data.get("nom_couloir", ""),
                id_depot=data.get("id_depot"),
                num_depot=data.get("num_depot", ""),
                repo=repo,
            )
            return jsonify(_couloir_to_dict(couloir)), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/couloirs/<num_couloir>', methods=['GET'])
    @login_required
    def couloir_get(num_couloir):
        try:
            couloir = get_couloir(num_couloir=num_couloir, repo=repo)
            return jsonify(_couloir_to_dict(couloir)), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 404

    @app.route('/couloirs', methods=['GET'])
    @login_required
    def couloir_search():
        num_couloir = request.args.get("num_couloir")
        nom_couloir = request.args.get("nom_couloir")
        id_depot = request.args.get("id_depot", type=int)
        try:
            results = search_couloirs(num_couloir=num_couloir, nom_couloir=nom_couloir, id_depot=id_depot, repo=repo)
            return jsonify([_couloir_to_dict(c) for c in results]), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/couloirs/<num_couloir>', methods=['PUT'])
    @login_required
    def couloir_update(num_couloir):
        data = request.json or {}
        try:
            couloir = update_couloir(
                num_couloir=num_couloir,
                nom_couloir=data.get("nom_couloir"),
                id_depot=data.get("id_depot"),
                num_depot=data.get("num_depot"),
                repo=repo,
            )
            return jsonify(_couloir_to_dict(couloir)), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @app.route('/couloirs/<num_couloir>', methods=['DELETE'])
    @login_required
    def couloir_delete(num_couloir):
        try:
            delete_couloir(num_couloir=num_couloir, repo=repo)
            return jsonify({"message": "Couloir supprimé avec succès."}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400
