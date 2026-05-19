from .common import login_required


def create_emplacement_routes(app, repo):
    from flask import request, jsonify
    from viseo_wh.service_layer.emplacement import (
        create_emplacement, get_emplacement, search_emplacements,
        update_emplacement, delete_emplacement,
        get_emplacements_by_rack, generate_emplacements_for_rack,
        update_emplacement_properties,
    )

    def _emplacement_json(e):
        return {
            "num_emplacement": e.num_emplacement,
            "num_rack_id": e.num_rack_id,
            "num_niveau": e.num_niveau,
            "num_rangee": e.num_rangee,
            "quantite": e.quantite,
            "volume_occupe": e.volume_occupe,
            "volume_libre": e.volume_libre,
            "charge_occupee": e.charge_occupee,
            "charge_libre": e.charge_libre,
        }

    @app.route('/emplacements', methods=['POST'])
    @login_required
    def emplacement_create():
        data = request.json or {}
        try:
            e = create_emplacement(
                num_emplacement=data.get("num_emplacement", ""),
                num_rack_id=data.get("num_rack_id"),
                num_niveau=data.get("num_niveau", 0),
                num_rangee=data.get("num_rangee", ""),
                repo=repo,
            )
            return jsonify(_emplacement_json(e)), 201
        except Exception as ex:
            return jsonify({"error": str(ex)}), 400

    @app.route('/emplacements/<num_emplacement>', methods=['GET'])
    @login_required
    def emplacement_get(num_emplacement):
        try:
            e = get_emplacement(num_emplacement=num_emplacement, repo=repo)
            return jsonify(_emplacement_json(e)), 200
        except Exception as ex:
            return jsonify({"error": str(ex)}), 404

    @app.route('/emplacements', methods=['GET'])
    @login_required
    def emplacement_search():
        num_emplacement = request.args.get("num_emplacement")
        num_rack = request.args.get("num_rack")
        num_rack_id = request.args.get("num_rack_id", type=int)

        if num_rack and not num_rack_id:
            rack_data = repo.get_rack(num_rack=num_rack)
            if rack_data:
                num_rack_id = rack_data.get("id")

        try:
            results = search_emplacements(
                num_emplacement=num_emplacement,
                num_rack_id=num_rack_id,
                repo=repo,
            )
            return jsonify([_emplacement_json(e) for e in results]), 200
        except Exception as ex:
            return jsonify({"error": str(ex)}), 400

    @app.route('/emplacements/<num_emplacement>', methods=['PUT'])
    @login_required
    def emplacement_update(num_emplacement):
        data = request.json or {}
        try:
            e = update_emplacement(
                num_emplacement=num_emplacement,
                volume_occupe=data.get("volume_occupe"),
                volume_libre=data.get("volume_libre"),
                charge_occupee=data.get("charge_occupee"),
                charge_libre=data.get("charge_libre"),
                repo=repo,
            )
            return jsonify(_emplacement_json(e)), 200
        except Exception as ex:
            return jsonify({"error": str(ex)}), 400

    @app.route('/emplacements/<num_emplacement>', methods=['DELETE'])
    @login_required
    def emplacement_delete(num_emplacement):
        try:
            delete_emplacement(num_emplacement=num_emplacement, repo=repo)
            return jsonify({"message": "Emplacement supprimé avec succès."}), 200
        except Exception as ex:
            return jsonify({"error": str(ex)}), 400

    @app.route('/emplacements/by-rack/<int:num_rack_id>', methods=['GET'])
    @login_required
    def emplacement_by_rack(num_rack_id):
        try:
            results = get_emplacements_by_rack(num_rack_id=num_rack_id, repo=repo)
            return jsonify([_emplacement_json(e) for e in results]), 200
        except Exception as ex:
            return jsonify({"error": str(ex)}), 400

    @app.route('/emplacements/generate/<num_rack>', methods=['POST'])
    @login_required
    def emplacement_generate(num_rack):
        try:
            created = generate_emplacements_for_rack(num_rack=num_rack, repo=repo)
            return jsonify({"success": True, "emplacements": created}), 201
        except Exception as ex:
            return jsonify({"error": str(ex)}), 400

    @app.route('/emplacements/qrcode-pdf', methods=['POST'])
    @login_required
    def emplacement_qrcode_pdf():
        from flask import send_file
        import io
        from viseo_wh.service_layer.emplacement import generate_emplacement_qrcode_pdf as _gen_qr_pdf

        data = request.json or {}
        nom_dept = data.get("nom_dept", "")
        couloir = data.get("couloir", "")
        rack = data.get("rack", "")

        if not nom_dept or not couloir or not rack:
            return jsonify({"error": "Les champs 'nom_dept', 'couloir' et 'rack' sont requis."}), 400

        try:
            pdf_bytes = _gen_qr_pdf(nom_dept=nom_dept, couloir=couloir, rack=rack, repo=repo)
        except Exception as ex:
            return jsonify({"error": str(ex)}), 400

        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=False,
        )

    @app.route('/emplacements/<num_emplacement>/properties', methods=['POST'])
    @login_required
    def emplacement_update_properties(num_emplacement):
        try:
            result = update_emplacement_properties(num_emplacement=num_emplacement, repo=repo)
            return jsonify(result), 200
        except Exception as ex:
            return jsonify({"error": str(ex)}), 400
