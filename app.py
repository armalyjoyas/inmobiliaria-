
from flask import Flask, render_template
import sqlite3

from database import crear_tabla

app = Flask(__name__)

# Crear la base de datos si no existe
crear_tabla()


@app.route("/")
def inicio():

    conexion = sqlite3.connect("inmuebles.db")
    conexion.row_factory = sqlite3.Row

    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM propiedades")

    propiedades = cursor.fetchall()

    conexion.close()

    return render_template(
        "index.html",
        propiedades=propiedades
    )


if __name__ == "__main__":
    app.run(debug=True)

