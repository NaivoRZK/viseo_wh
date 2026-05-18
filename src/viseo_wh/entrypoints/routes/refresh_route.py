from .common import COOKIE_MAX_AGE_ACCESS, COOKIE_MAX_AGE_REFRESH, set_token_cookies, clear_token_cookies


def create_refresh_route(app, repo):
    import jwt as pyjwt
    from flask import request, jsonify, make_response
    from viseo_wh.service_layer.token_service import generate_access_token, generate_refresh_token, decode_token

    @app.route('/refresh', methods=['POST'])
    def refresh():
        refresh_token = request.cookies.get("refresh_token")
        if not refresh_token:
            return jsonify({"error": "Refresh token manquant"}), 401

        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                return jsonify({"error": "Token invalide"}), 403

            user_id = payload["user_id"]

            new_access = generate_access_token(
                user_id=user_id,
                email=payload.get("email", ""),
                login=payload.get("login", "")
            )
            new_refresh = generate_refresh_token(user_id=user_id)

            response = make_response(jsonify({"message": "Token renouvelé"}), 200)
            set_token_cookies(response, new_access, new_refresh)
            return response

        except pyjwt.ExpiredSignatureError:
            response = make_response(jsonify({"error": "Session expirée, reconnectez-vous"}), 401)
            clear_token_cookies(response)
            return response
        except pyjwt.InvalidTokenError:
            response = make_response(jsonify({"error": "Token invalide"}), 401)
            clear_token_cookies(response)
            return response
