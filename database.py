
import sqlite3
from pathlib import Path

# Ruta absoluta de nuestra base de datos
RUTA_DB = Path(__file__).resolve().parent / "inmuebles.db"


def conectar():

    conexion = sqlite3.connect(RUTA_DB)

    conexion.row_factory = sqlite3.Row

    conexion.execute("PRAGMA foreign_keys = ON")

    return conexion


def crear_tabla():

    conexion = conectar()

    cursor = conexion.cursor()

    # Tabla principal de inmuebles
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS propiedades (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            titulo TEXT,
            precio TEXT,
            ubicacion TEXT,
            descripcion TEXT,

            recamaras INTEGER,
            banos INTEGER,
            estacionamientos INTEGER,

            superficie TEXT,

            imagen_url TEXT,

            url_origen TEXT UNIQUE
        )
    """)

    # Tabla secundaria de fotografías
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fotografias (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            propiedad_id INTEGER NOT NULL,

            ruta_local TEXT NOT NULL UNIQUE,

            url_origen TEXT,

            orden INTEGER DEFAULT 0,

            es_principal INTEGER DEFAULT 0,

            FOREIGN KEY (propiedad_id)
            REFERENCES propiedades(id)
            ON DELETE CASCADE

        )
    """)

    # Índice para localizar fotografías por inmueble
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_fotografias_propiedad

        ON fotografias(propiedad_id)
    """)

    conexion.commit()

    conexion.close()

    print("Base de datos preparada correctamente.")



def guardar_propiedad(datos):

    conexion = conectar()
    cursor = conexion.cursor()

    try:

        cursor.execute("""
            INSERT INTO propiedades (
                titulo,
                precio,
                ubicacion,
                descripcion,
                recamaras,
                banos,
                estacionamientos,
                superficie,
                imagen_url,
                url_origen
            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(url_origen)
            DO UPDATE SET

                titulo = excluded.titulo,
                precio = excluded.precio,
                ubicacion = excluded.ubicacion,
                descripcion = excluded.descripcion,
                recamaras = excluded.recamaras,
                banos = excluded.banos,
                estacionamientos = excluded.estacionamientos,
                superficie = excluded.superficie,

                imagen_url = COALESCE(
                    excluded.imagen_url,
                    propiedades.imagen_url
                )

        """, (
            datos["titulo"],
            datos["precio"],
            datos["ubicacion"],
            datos["descripcion"],
            datos["recamaras"],
            datos["banos"],
            datos["estacionamientos"],
            datos["superficie"],
            datos.get("imagen_url"),
            datos["url_origen"]
        ))

        cursor.execute("""
            SELECT id
            FROM propiedades
            WHERE url_origen = ?
        """, (datos["url_origen"],))

        resultado = cursor.fetchone()

        conexion.commit()

        return resultado["id"]

    except Exception:

        conexion.rollback()
        raise

    finally:

        conexion.close()



def guardar_fotografia(
    propiedad_id,
    ruta_local,
    url_origen=None,
    orden=0,
    es_principal=False
):

    conexion = conectar()

    cursor = conexion.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO fotografias (
            propiedad_id,
            ruta_local,
            url_origen,
            orden,
            es_principal
        )

        VALUES (?, ?, ?, ?, ?)

    """, (
        propiedad_id,
        ruta_local,
        url_origen,
        orden,
        int(es_principal)
    ))

    if es_principal:

        cursor.execute("""
            UPDATE propiedades
            SET imagen_url = ?
            WHERE id = ?
        """, (ruta_local, propiedad_id))

    conexion.commit()

    conexion.close()


def obtener_propiedades():

    conexion = conectar()

    propiedades = conexion.execute("""
        SELECT * FROM propiedades
        ORDER BY id DESC
    """).fetchall()

    conexion.close()

    return propiedades


def obtener_fotografias(propiedad_id):

    conexion = conectar()

    fotografias = conexion.execute("""
        SELECT *
        FROM fotografias
        WHERE propiedad_id = ?
        ORDER BY es_principal DESC, orden ASC
    """, (propiedad_id,)).fetchall()

    conexion.close()

    return fotografias
