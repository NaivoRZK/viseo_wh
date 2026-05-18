from .common import COOKIE_MAX_AGE_ACCESS, COOKIE_MAX_AGE_REFRESH, set_token_cookies


def create_login_pin_route(app, repo):
    from flask import request, jsonify, make_response
    from viseo_wh.service_layer.auth import authenticate_by_pin
    from viseo_wh.service_layer.token_service import generate_access_token, generate_refresh_token

    @app.route('/login-pin', methods=['POST'])
    def login_pin():
        data = request.json
        pin_input = data.get('pin')

        try:
            user_dto = authenticate_by_pin(
                pin_raw=pin_input,
                repo=repo
            )

            access_token = generate_access_token(
                user_id=user_dto.user_id,
                email=user_dto.email,
                login=user_dto.login
            )
            refresh_token = generate_refresh_token(user_id=user_dto.user_id)

            response = make_response(jsonify({
                "id": user_dto.user_id,
                "email": user_dto.email,
                "login": user_dto.login
            }), 200)

            set_token_cookies(response, access_token, refresh_token)
            return response

        except Exception as e:
            return jsonify({"error": str(e)}), 401
