"""Registra usuarios con la contraseña cifrada.

Uso:
    python crear_usuario.py                      -> crea admin y editor de prueba
    python crear_usuario.py <user> <clave> <rol> -> crea un usuario (rol: admin o editor)
"""
import sys

from werkzeug.security import generate_password_hash

import db

USUARIOS_PRUEBA = [
    ("admin", "Admin123", "admin"),
    ("editor", "Editor123", "editor"),
]


def registrar(username, password, rol):
    if rol not in ("admin", "editor"):
        print(f"Rol inválido: {rol} (use admin o editor)")
        return
    if db.obtener_usuario(username):
        print(f"El usuario '{username}' ya existe.")
        return
    db.crear_usuario(username, generate_password_hash(password), rol)
    print(f"Usuario '{username}' creado con rol {rol}.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        for u, p, r in USUARIOS_PRUEBA:
            registrar(u, p, r)
    elif len(sys.argv) == 4:
        registrar(sys.argv[1], sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
