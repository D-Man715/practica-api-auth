from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def rol_requerido(*roles):
    """Exige un token válido cuyo claim "rol" esté entre los roles permitidos."""
    def decorador(funcion):
        @wraps(funcion)
        def envoltura(*args, **kwargs):
            verify_jwt_in_request()  # 401 si falta el token o no es válido
            if get_jwt().get("rol") not in roles:
                return jsonify({"error": "No tienes permiso para esta acción"}), 403
            return funcion(*args, **kwargs)
        return envoltura
    return decorador
