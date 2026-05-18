import os
from functools import wraps
from flask import request, jsonify

COOKIE_MAX_AGE_ACCESS = 15 * 60
COOKIE_MAX_AGE_REFRESH = 7 * 24 * 3600


def set_token_cookies(response, access_token, refresh_token):
    response.set_cookie(
        "access_token",
        access_token,
        httponly=True,
        secure=False,
        samesite="Lax",
        max_age=COOKIE_MAX_AGE_ACCESS,
        path="/"
    )
    response.set_cookie(
        "refresh_token",
        refresh_token,
        httponly=True,
        secure=False,
        samesite="Lax",
        max_age=COOKIE_MAX_AGE_REFRESH,
        path="/"
    )


def clear_token_cookies(response):
    response.set_cookie("access_token", "", max_age=0, httponly=True, secure=False, samesite="Lax", path="/")
    response.set_cookie("refresh_token", "", max_age=0, httponly=True, secure=False, samesite="Lax", path="/")


def login_required(f):
    import jwt as pyjwt
    from viseo_wh.service_layer.token_service import decode_token

    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get("access_token")
        if not token:
            return jsonify({"error": "Token d'acc\u00e8s manquant"}), 401
        try:
            payload = decode_token(token)
            if payload.get("type") != "access":
                return jsonify({"error": "Type de token invalide"}), 403
            request.current_user = payload
        except pyjwt.ExpiredSignatureError:
            return jsonify({"error": "Token expir\u00e9, utilisez le endpoint /refresh"}), 401
        except pyjwt.InvalidTokenError:
            return jsonify({"error": "Token invalide"}), 401
        return f(*args, **kwargs)
    return decorated
