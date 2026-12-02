import os
import re
from datetime import timedelta

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager, create_access_token
from mysql.connector import Error, IntegrityError
from werkzeug.security import check_password_hash

import db
from auth import rol_requerido

load_dotenv()

app = Flask(__name__)
app.json.ensure_ascii = False

clave = os.getenv("JWT_SECRET")
if not clave:
    raise RuntimeError("Falta JWT_SECRET en el archivo .env")
app.config["JWT_SECRET_KEY"] = clave
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=30)
jwt = JWTManager(app)

REGEX_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
CAMPOS = ("nombre", "apellido", "correo", "carrera_id")


# ---------- Errores en JSON ----------
@jwt.unauthorized_loader
def sin_token(mensaje):
    return jsonify({"error": "Falta el token de acceso"}), 401


@jwt.invalid_token_loader
def token_invalido(mensaje):
    return jsonify({"error": "Token inválido"}), 401


@jwt.expired_token_loader
def token_expirado(cabecera, datos):
    return jsonify({"error": "El token expiró, inicia sesión de nuevo"}), 401


@app.errorhandler(404)
def no_encontrado(e):
    return jsonify({"error": "Ruta no encontrada"}), 404


@app.errorhandler(405)
def metodo_no_permitido(e):
    return jsonify({"error": "Método no permitido"}), 405


def error_bd(e):
    app.logger.error("Error de base de datos: %s", e)
    return jsonify({"error": "Error de base de datos"}), 500


# ---------- Login ----------
@app.route("/api/login", methods=["POST"])
def login():
    datos = request.get_json(silent=True) or {}
    username = str(datos.get("username") or "").strip()
    password = str(datos.get("password") or "")
    if not username or not password:
        return jsonify({"error": "username y password son obligatorios"}), 400
    try:
        usuario = db.obtener_usuario(username)
    except Error as e:
        return error_bd(e)
    if usuario is None or not check_password_hash(usuario["password_hash"], password):
        return jsonify({"error": "Credenciales incorrectas"}), 401
    token = create_access_token(
        identity=usuario["username"], additional_claims={"rol": usuario["rol"]}
    )
    return jsonify({"access_token": token})


# ---------- Validación ----------
def validar_estudiante(datos, excluir_id=None):
    """Devuelve (datos_limpios, None) o (None, respuesta_de_error)."""
    if not isinstance(datos, dict):
        return None, (jsonify({"error": "Se esperaba un cuerpo JSON"}), 400)

    faltan = [c for c in CAMPOS if datos.get(c) in (None, "")]
    if faltan:
        return None, (jsonify({"error": "Faltan campos obligatorios", "campos": faltan}), 400)

    nombre = str(datos["nombre"]).strip()
    apellido = str(datos["apellido"]).strip()
    correo = str(datos["correo"]).strip()
    if not nombre or not apellido or not correo:
        return None, (jsonify({"error": "Los campos no pueden estar vacíos"}), 400)
    if len(nombre) > 80 or len(apellido) > 80 or len(correo) > 120:
        return None, (jsonify({"error": "Algún campo supera la longitud máxima"}), 400)
    if not REGEX_CORREO.match(correo):
        return None, (jsonify({"error": "El correo no tiene un formato válido"}), 400)

    carrera_id = datos["carrera_id"]
    if isinstance(carrera_id, bool):
        return None, (jsonify({"error": "carrera_id debe ser un número"}), 400)
    try:
        carrera_id = int(carrera_id)
    except (TypeError, ValueError):
        return None, (jsonify({"error": "carrera_id debe ser un número"}), 400)

    if db.obtener_carrera(carrera_id) is None:
        return None, (jsonify({"error": "La carrera indicada no existe"}), 400)
    if db.existe_correo(correo, excluir_id):
        return None, (jsonify({"error": "Ya existe un estudiante con ese correo"}), 409)

    return {"nombre": nombre, "apellido": apellido, "correo": correo, "carrera_id": carrera_id}, None


# ---------- CRUD de estudiantes ----------
@app.route("/api/estudiantes", methods=["GET"])
def listar_estudiantes():
    try:
        return jsonify(db.listar_estudiantes())
    except Error as e:
        return error_bd(e)


@app.route("/api/estudiantes", methods=["POST"])
@rol_requerido("editor", "admin")
def crear_estudiante():
    try:
        datos, error = validar_estudiante(request.get_json(silent=True))
        if error:
            return error
        nuevo_id = db.insertar_estudiante(
            datos["nombre"], datos["apellido"], datos["correo"], datos["carrera_id"]
        )
        return jsonify(db.obtener_estudiante(nuevo_id)), 201
    except IntegrityError:
        return jsonify({"error": "Ya existe un estudiante con ese correo"}), 409
    except Error as e:
        return error_bd(e)


@app.route("/api/estudiantes/<int:id>", methods=["PUT"])
@rol_requerido("editor", "admin")
def editar_estudiante(id):
    try:
        if db.obtener_estudiante(id) is None:
            return jsonify({"error": "El estudiante no existe"}), 404
        datos, error = validar_estudiante(request.get_json(silent=True), excluir_id=id)
        if error:
            return error
        db.actualizar_estudiante(
            id, datos["nombre"], datos["apellido"], datos["correo"], datos["carrera_id"]
        )
        return jsonify(db.obtener_estudiante(id))
    except IntegrityError:
        return jsonify({"error": "Ya existe un estudiante con ese correo"}), 409
    except Error as e:
        return error_bd(e)


@app.route("/api/estudiantes/<int:id>", methods=["DELETE"])
@rol_requerido("admin")
def eliminar_estudiante(id):
    try:
        if db.obtener_estudiante(id) is None:
            return jsonify({"error": "El estudiante no existe"}), 404
        db.borrar_estudiante(id)
        return jsonify({"mensaje": "Estudiante eliminado correctamente"})
    except Error as e:
        return error_bd(e)


if __name__ == "__main__":
    app.run(debug=True)
