from flask import Flask, render_template, request, redirect
import json
import os

app = Flask(__name__)

# Funciones sencillas para guardar y leer datos en archivos JSON
def leer_datos(archivo):
    if os.path.exists(archivo):
        with open(archivo, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def guardar_datos(archivo, lista_datos):
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump(lista_datos, f, indent=4, ensure_ascii=False)

# ==========================================
# 1. RUTAS PARA MOSTRAR TUS PÁGINAS HTML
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
    return render_template("login.html")

@app.route("/registro.html")
def registro():
    return render_template("registro.html")

# ==========================================
# 2. LÓGICA DE ACCESO Y FORMULARIO EN PYTHON
# ==========================================

# A) Guardar un nuevo usuario desde registro.html
@app.route("/procesar_registro", methods=["POST"])
def procesar_registro():
    usuarios = leer_datos("usuarios.json")
    nuevo_usuario = {
        "nombre": request.form.get("nombre"),
        "empresa": request.form.get("empresa"),
        "correo": request.form.get("correo"),
        "password": request.form.get("password")
    }
    usuarios.append(nuevo_usuario)
    guardar_datos("usuarios.json", usuarios)
    print("Usuario registrado en Python:", nuevo_usuario["correo"])
    return redirect("/login.html")

# B) Validar el acceso desde login.html
@app.route("/procesar_login", methods=["POST"])
def procesar_login():
    correo = request.form.get("correo")
    password = request.form.get("password")
    usuarios = leer_datos("usuarios.json")

    for usuario in usuarios:
        if usuario["correo"] == correo and usuario["password"] == password:
            print("Acceso concedido a:", usuario["nombre"])
            return redirect("/index.html")

    print("Acceso denegado para:", correo)
    return redirect("/login.html")

# C) Guardar el formulario de cotización desde contacto.html
@app.route("/procesar_cotizacion", methods=["POST"])
def procesar_cotizacion():
    cotizaciones = leer_datos("cotizaciones.json")
    nueva_cotizacion = {
        "nombre": request.form.get("nombre"),
        "empresa": request.form.get("empresa"),
        "correo": request.form.get("correo"),
        "servicio": request.form.get("servicio"),
        "mensaje": request.form.get("mensaje")
    }
    cotizaciones.append(nueva_cotizacion)
    guardar_datos("cotizaciones.json", cotizaciones)
    print("Cotización guardada en Python:", nueva_cotizacion)
    return redirect("/contacto.html")

if __name__ == "__main__":
    app.run(debug=True)