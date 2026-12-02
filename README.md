# Práctica 3: Autenticación y autorización con JWT en Flask

- **Apellidos:** LOPEZ VALERO
- **Nombres:** MANFRED OMAR
- **Paralelo:** B
- **CI:** 6989075
- **Fecha:** 01/12/2026

API REST en Flask con login JWT y control de acceso por roles sobre la tabla `estudiantes` (relacionada con `carreras`).

## Ejecución

1. Inicia **Apache** y **MySQL** en XAMPP.
2. En phpMyAdmin, importa `academico1.sql` (crea la base `academico1` con las tablas `carreras`, `estudiantes` y `usuarios`).
3. Crea el entorno virtual e instala las dependencias:
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Copia `.env.example` como `.env` y escribe una clave en `JWT_SECRET`. Para generarla:
   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
5. Registra los usuarios de prueba (contraseña cifrada con `generate_password_hash`):
   ```
   python crear_usuario.py
   ```
6. Ejecuta la API:
   ```
   python app.py
   ```
   Queda en `http://127.0.0.1:5000`.

## Usuarios de prueba

| Usuario | Contraseña | Rol |
|---------|-----------|-----|
| admin | Admin123 | admin |
| editor | Editor123 | editor |

## Rutas

| Ruta | Método | Función | Acceso |
|------|--------|---------|--------|
| `/api/login` | POST | `login` | Público |
| `/api/estudiantes` | GET | `listar_estudiantes` | Público |
| `/api/estudiantes` | POST | `crear_estudiante` | editor, admin |
| `/api/estudiantes/<id>` | PUT | `editar_estudiante` | editor, admin |
| `/api/estudiantes/<id>` | DELETE | `eliminar_estudiante` | admin |

El token dura 30 minutos y se envía en la cabecera `Authorization: Bearer <token>`.

## Códigos de respuesta

| Código | Cuándo |
|--------|--------|
| 200 / 201 | Operación correcta / registro creado |
| 400 | Campos faltantes, correo inválido, carrera inexistente |
| 401 | Credenciales incorrectas, token ausente, inválido o expirado |
| 403 | El rol no tiene permiso (ej. editor intentando DELETE) |
| 404 | El estudiante no existe |
| 409 | Correo repetido |

## Capturas (Thunder Client)

Las capturas están en la carpeta `capturas/`.
