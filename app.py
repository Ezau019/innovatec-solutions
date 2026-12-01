from flask import Flask, render_template, request, redirect, session, flash
from contextlib import contextmanager
import os
import sqlite3

app = Flask(__name__)
app.secret_key = "clave_secreta_innovatec"

EN_RENDER = os.environ.get("RENDER") is not None

if not EN_RENDER:
    import pyodbc
    ERROR_DUPLICADO = (pyodbc.IntegrityError, sqlite3.IntegrityError)
else:
    ERROR_DUPLICADO = (sqlite3.IntegrityError,)


@contextmanager
def administrar_conexion(conn):
    try:
        with conn:
            yield conn
    finally:
        if EN_RENDER:
            conn.close()


# ==========================================
# CONEXIÓN HÍBRIDA (SQL SERVER LOCAL / SQLITE EN RENDER)
# ==========================================
def inicializar_sqlite():
    with administrar_conexion(sqlite3.connect("innovatec.db")) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                empresa TEXT,
                correo TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Cotizaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                empresa TEXT NOT NULL,
                correo TEXT NOT NULL,
                servicio TEXT NOT NULL,
                mensaje TEXT NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


if EN_RENDER:
    inicializar_sqlite()


def obtener_conexion():
    if EN_RENDER:
        return sqlite3.connect("innovatec.db")
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=MSI;"
        "DATABASE=InnovaTecDB;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

# ==========================================
# 1. RUTAS DE TUS PÁGINAS HTML
# ==========================================
@app.route("/")
@app.route("/index.html")
def inicio():
    return render_template("index.html")

@app.route("/servicios.html")
def servicios():
    return render_template("servicios.html")

@app.route("/proyectos.html")
def proyectos():
    return render_template("proyectos.html")

@app.route("/nuestra-base.html")
def nuestra_base():
    return render_template("nuestra-base.html")

@app.route("/contacto.html")
def contacto():
    return render_template("contacto.html")

@app.route("/login.html")
def login():
    if "usuario" in session:
        return redirect("/perfil.html")
    return render_template("login.html")

@app.route("/registro.html")
def registro():
    return render_template("registro.html")

# Pestaña de Perfil protegida por sesión
@app.route("/perfil.html")
def perfil():
    if "usuario" not in session:
        flash("Por favor inicia sesión para ver tu perfil.", "warning")
        return redirect("/login.html")

    correo_usuario = session["usuario"]["correo"]
    mis_cotizaciones = []

    with administrar_conexion(obtener_conexion()) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT nombre, empresa, correo, servicio, mensaje FROM Cotizaciones WHERE correo = ?",
            (correo_usuario,)
        )
        for fila in cursor.fetchall():
            mis_cotizaciones.append({
                "nombre": fila[0],
                "empresa": fila[1],
                "correo": fila[2],
                "servicio": fila[3],
                "mensaje": fila[4]
            })

    return render_template("perfil.html", usuario=session["usuario"], cotizaciones=mis_cotizaciones)

@app.route("/cerrar_sesion")
def cerrar_sesion():
    session.pop("usuario", None)
    flash("Has cerrado sesión correctamente.", "info")
    return redirect("/index.html")

# ==========================================
# 2. LÓGICA DE ACCESO Y FORMULARIOS CON BD
# ==========================================
@app.route("/procesar_registro", methods=["POST"])
def procesar_registro():
    nombre = request.form.get("nombre")
    empresa = request.form.get("empresa") or "Particular"
    correo = request.form.get("correo")
    password = request.form.get("password")

    try:
        with administrar_conexion(obtener_conexion()) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO Usuarios (nombre, empresa, correo, password) VALUES (?, ?, ?, ?)",
                (nombre, empresa, correo, password)
            )
            conn.commit()
        flash("¡Cuenta creada con éxito! Ahora puedes iniciar sesión.", "success")
        return redirect("/login.html")
    except ERROR_DUPLICADO:
        flash("Este correo ya está registrado. Intenta iniciar sesión.", "danger")
        return redirect("/registro.html")

@app.route("/procesar_login", methods=["POST"])
def procesar_login():
    correo = request.form.get("correo")
    password = request.form.get("password")

    with administrar_conexion(obtener_conexion()) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT nombre, empresa, correo FROM Usuarios WHERE correo = ? AND password = ?",
            (correo, password)
        )
        fila = cursor.fetchone()

    if fila:
        session["usuario"] = {
            "nombre": fila[0],
            "empresa": fila[1],
            "correo": fila[2]
        }
        flash(f"¡Bienvenido de nuevo, {fila[0]}!", "success")
        return redirect("/perfil.html")

    flash("Correo o contraseña incorrectos. Inténtalo de nuevo.", "danger")
    return redirect("/login.html")

@app.route("/procesar_cotizacion", methods=["POST"])
def procesar_cotizacion():
    nombre = request.form.get("nombre") or "Sin nombre"
    empresa = request.form.get("empresa") or "Particular"
    correo = request.form.get("correo") or ""
    servicio = request.form.get("servicio") or "General"
    mensaje = request.form.get("mensaje") or ""

    with administrar_conexion(obtener_conexion()) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Cotizaciones (nombre, empresa, correo, servicio, mensaje) VALUES (?, ?, ?, ?, ?)",
            (nombre, empresa, correo, servicio, mensaje)
        )
        conn.commit()

    flash("¡Tu solicitud de cotización ha sido enviada y registrada en la BD!", "success")
    return redirect("/contacto.html")

if __name__ == "__main__":
    app.run(debug=True)