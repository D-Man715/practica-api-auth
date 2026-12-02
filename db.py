import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "academico1"),
    )


def _consultar(sql, params=(), uno=False):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        return cursor.fetchone() if uno else cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def _modificar(sql, params=()):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params)
        conn.commit()
        return cursor.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


# ---------- Carreras ----------
def obtener_carrera(id):
    return _consultar("SELECT * FROM carreras WHERE id = %s", (id,), uno=True)


# ---------- Estudiantes ----------
def listar_estudiantes():
    return _consultar(
        """SELECT e.id, e.nombre, e.apellido, e.correo, e.carrera_id,
                  c.nombre AS carrera
           FROM estudiantes e
           JOIN carreras c ON c.id = e.carrera_id
           ORDER BY e.apellido, e.nombre"""
    )


def obtener_estudiante(id):
    return _consultar(
        """SELECT e.id, e.nombre, e.apellido, e.correo, e.carrera_id,
                  c.nombre AS carrera
           FROM estudiantes e
           JOIN carreras c ON c.id = e.carrera_id
           WHERE e.id = %s""",
        (id,), uno=True,
    )


def existe_correo(correo, excluir_id=None):
    fila = _consultar(
        "SELECT id FROM estudiantes WHERE correo = %s AND id <> %s",
        (correo, excluir_id or 0), uno=True,
    )
    return fila is not None


def insertar_estudiante(nombre, apellido, correo, carrera_id):
    return _modificar(
        """INSERT INTO estudiantes (nombre, apellido, correo, carrera_id)
           VALUES (%s, %s, %s, %s)""",
        (nombre, apellido, correo, carrera_id),
    )


def actualizar_estudiante(id, nombre, apellido, correo, carrera_id):
    _modificar(
        """UPDATE estudiantes SET nombre = %s, apellido = %s, correo = %s,
           carrera_id = %s WHERE id = %s""",
        (nombre, apellido, correo, carrera_id, id),
    )


def borrar_estudiante(id):
    _modificar("DELETE FROM estudiantes WHERE id = %s", (id,))


# ---------- Usuarios ----------
def obtener_usuario(username):
    return _consultar(
        "SELECT id, username, password_hash, rol FROM usuarios WHERE username = %s",
        (username,), uno=True,
    )


def crear_usuario(username, password_hash, rol):
    return _modificar(
        "INSERT INTO usuarios (username, password_hash, rol) VALUES (%s, %s, %s)",
        (username, password_hash, rol),
    )
