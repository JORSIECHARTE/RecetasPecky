import sqlite3
from pathlib import Path
from pathlib import Path
import shutil


IMAGES_DIR = Path("uploads/imagenes")
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = Path("data/recetas.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            parent_id INTEGER,
            FOREIGN KEY(parent_id) REFERENCES categorias(id)
        )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS recetas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        categoria_id INTEGER,
        imagen_principal TEXT,
        ingredientes TEXT,
        preparacion TEXT,
        tiempo TEXT,
        porciones TEXT,
        dificultad TEXT,
        notas TEXT,
        favorita INTEGER DEFAULT 0,
        fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(categoria_id) REFERENCES categorias(id)
    )
""")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS imagenes_receta (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receta_id INTEGER NOT NULL,
            ruta_imagen TEXT NOT NULL,
            fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(receta_id) REFERENCES recetas(id)
        )
    """)

    conn.commit()
    conn.close()


def crear_categoria(nombre, parent_id=None):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO categorias(nombre, parent_id)
        VALUES (?, ?)
    """, (nombre, parent_id))

    conn.commit()
    conn.close()


def obtener_categorias():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, nombre, parent_id
        FROM categorias
        ORDER BY parent_id, nombre
    """)

    datos = cur.fetchall()
    conn.close()

    return datos


def eliminar_categoria(categoria_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM categorias
        WHERE parent_id = ?
    """, (categoria_id,))

    cur.execute("""
        DELETE FROM categorias
        WHERE id = ?
    """, (categoria_id,))

    conn.commit()
    conn.close()


def construir_arbol_categorias(categorias):
    arbol = {}
    lookup = {}

    for categoria_id, nombre, parent_id in categorias:
        lookup[categoria_id] = {
            "id": categoria_id,
            "nombre": nombre,
            "parent_id": parent_id,
            "children": []
        }

    for categoria_id, item in lookup.items():
        parent_id = item["parent_id"]

        if parent_id is None:
            arbol[categoria_id] = item
        elif parent_id in lookup:
            lookup[parent_id]["children"].append(item)

    return list(arbol.values())


def obtener_rutas_categorias():
    categorias = obtener_categorias()

    lookup = {
        categoria_id: {
            "id": categoria_id,
            "nombre": nombre,
            "parent_id": parent_id
        }
        for categoria_id, nombre, parent_id in categorias
    }

    rutas = []

    for categoria_id, item in lookup.items():
        partes = [item["nombre"]]
        parent_id = item["parent_id"]

        while parent_id is not None and parent_id in lookup:
            parent = lookup[parent_id]
            partes.append(parent["nombre"])
            parent_id = parent["parent_id"]

        ruta = " > ".join(reversed(partes))
        rutas.append((categoria_id, ruta))

    rutas.sort(key=lambda x: x[1].lower())

    return rutas


def crear_receta(
    titulo,
    categoria_id,
    imagen_principal,
    ingredientes,
    preparacion,
    tiempo,
    porciones,
    dificultad,
    notas,
    favorita
):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO recetas(
        titulo,
        categoria_id,
        imagen_principal,
        ingredientes,
        preparacion,
        tiempo,
        porciones,
        dificultad,
        notas,
        favorita
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    titulo,
    categoria_id,
    imagen_principal,
    ingredientes,
    preparacion,
    tiempo,
    porciones,
    dificultad,
    notas,
    1 if favorita else 0
))

    receta_id = cur.lastrowid

    conn.commit()
    conn.close()

    return receta_id


def obtener_recetas():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT
        r.id,
        r.titulo,
        r.imagen_principal,
        r.tiempo,
        r.porciones,
        r.dificultad,
        r.favorita,
        COALESCE(c.nombre, 'Sin categoria') AS categoria
    FROM recetas r
    LEFT JOIN categorias c ON c.id = r.categoria_id
    ORDER BY r.fecha_creacion DESC
""")

    datos = cur.fetchall()
    conn.close()

    return datos

def obtener_receta_por_id(receta_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            r.id,
            r.titulo,
            r.imagen_principal,
            r.ingredientes,
            r.preparacion,
            r.tiempo,
            r.porciones,
            r.dificultad,
            r.notas,
            r.favorita,
            COALESCE(c.nombre, 'Sin categoria') AS categoria
        FROM recetas r
        LEFT JOIN categorias c ON c.id = r.categoria_id
        WHERE r.id = ?
    """, (receta_id,))

    dato = cur.fetchone()
    conn.close()

    return dato

def eliminar_receta(receta_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM recetas
        WHERE id = ?
    """, (receta_id,))

    conn.commit()
    conn.close()
    
def actualizar_receta(
    receta_id,
    titulo,
    categoria_id,
    imagen_principal,
    ingredientes,
    preparacion,
    tiempo,
    porciones,
    dificultad,
    notas,
    favorita
):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE recetas
        SET
            titulo = ?,
            categoria_id = ?,
            imagen_principal = ?,
            ingredientes = ?,
            preparacion = ?,
            tiempo = ?,
            porciones = ?,
            dificultad = ?,
            notas = ?,
            favorita = ?
        WHERE id = ?
    """, (
        titulo,
        categoria_id,
        imagen_principal,
        ingredientes,
        preparacion,
        tiempo,
        porciones,
        dificultad,
        notas,
        1 if favorita else 0,
        receta_id
    ))

    conn.commit()
    conn.close()
    
def obtener_receta_para_editar(receta_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            id,
            titulo,
            categoria_id,
            imagen_principal,
            ingredientes,
            preparacion,
            tiempo,
            porciones,
            dificultad,
            notas,
            favorita
        FROM recetas
        WHERE id = ?
    """, (receta_id,))

    dato = cur.fetchone()

    conn.close()

    return dato

def buscar_recetas(texto_busqueda=""):
    conn = get_connection()
    cur = conn.cursor()

    texto = f"%{texto_busqueda.strip()}%"

    cur.execute("""
        SELECT
            r.id,
            r.titulo,
            r.imagen_principal,
            r.tiempo,
            r.porciones,
            r.dificultad,
            r.favorita,
            COALESCE(c.nombre, 'Sin categoria') AS categoria
        FROM recetas r
        LEFT JOIN categorias c ON c.id = r.categoria_id
        WHERE
            r.titulo LIKE ?
            OR r.ingredientes LIKE ?
            OR r.preparacion LIKE ?
            OR r.notas LIKE ?
        ORDER BY r.fecha_creacion DESC
    """, (texto, texto, texto, texto))

    datos = cur.fetchall()
    conn.close()

    return datos

def obtener_ids_categoria_y_descendientes(categoria_id):
    categorias = obtener_categorias()

    hijos_por_padre = {}

    for cat_id, nombre, parent_id in categorias:
        hijos_por_padre.setdefault(parent_id, []).append(cat_id)

    resultado = []

    def recorrer(cat_id):
        resultado.append(cat_id)

        for hijo_id in hijos_por_padre.get(cat_id, []):
            recorrer(hijo_id)

    recorrer(categoria_id)

    return resultado


def filtrar_recetas(texto_busqueda="", categoria_id=None, solo_favoritas=False):
    conn = get_connection()
    cur = conn.cursor()

    texto = f"%{texto_busqueda.strip()}%"

    base_query = """
        SELECT
            r.id,
            r.titulo,
            r.imagen_principal,
            r.tiempo,
            r.porciones,
            r.dificultad,
            r.favorita,
            COALESCE(c.nombre, 'Sin categoria') AS categoria
        FROM recetas r
        LEFT JOIN categorias c ON c.id = r.categoria_id
        WHERE
            (
                r.titulo LIKE ?
                OR r.ingredientes LIKE ?
                OR r.preparacion LIKE ?
                OR r.notas LIKE ?
            )
    """

    params = [texto, texto, texto, texto]

    if categoria_id is not None:
        ids = obtener_ids_categoria_y_descendientes(categoria_id)

        placeholders = ",".join(["?"] * len(ids))
        base_query += f"""
            AND r.categoria_id IN ({placeholders})
        """

        params.extend(ids)

    if solo_favoritas:
        base_query += """
            AND r.favorita = 1
        """

    base_query += """
        ORDER BY r.fecha_creacion DESC
    """

    cur.execute(base_query, params)

    datos = cur.fetchall()
    conn.close()

    return datos


def agregar_imagen_receta(receta_id, ruta_imagen):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO imagenes_receta(receta_id, ruta_imagen)
        VALUES (?, ?)
    """, (receta_id, ruta_imagen))

    conn.commit()
    conn.close()


def obtener_imagenes_receta(receta_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, ruta_imagen
        FROM imagenes_receta
        WHERE receta_id = ?
        ORDER BY fecha_creacion ASC
    """, (receta_id,))

    datos = cur.fetchall()
    conn.close()

    return datos


def eliminar_imagen_receta(imagen_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM imagenes_receta
        WHERE id = ?
    """, (imagen_id,))

    conn.commit()
    conn.close()
    
def obtener_estadisticas():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM recetas")
    total_recetas = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM categorias")
    total_categorias = cur.fetchone()[0]

    cur.execute("""
        SELECT COUNT(*)
        FROM recetas
        WHERE imagen_principal IS NOT NULL
    """)
    recetas_con_imagen = cur.fetchone()[0]

    cur.execute("""
        SELECT COUNT(*)
        FROM imagenes_receta
    """)
    imagenes_adicionales = cur.fetchone()[0]

    conn.close()

    return {
        "recetas": total_recetas,
        "categorias": total_categorias,
        "recetas_con_imagen": recetas_con_imagen,
        "imagenes_adicionales": imagenes_adicionales
    }

def obtener_rutas_imagenes_usadas():
    conn = get_connection()
    cur = conn.cursor()

    rutas = set()

    cur.execute("""
        SELECT imagen_principal
        FROM recetas
        WHERE imagen_principal IS NOT NULL
    """)

    for fila in cur.fetchall():
        if fila[0]:
            rutas.add(fila[0])

    cur.execute("""
        SELECT ruta_imagen
        FROM imagenes_receta
    """)

    for fila in cur.fetchall():
        if fila[0]:
            rutas.add(fila[0])

    conn.close()

    return rutas

def obtener_recetas_favoritas(limite=6):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            r.id,
            r.titulo,
            r.imagen_principal,
            r.tiempo,
            r.porciones,
            r.dificultad,
            r.favorita,
            COALESCE(c.nombre, 'Sin categoria') AS categoria
        FROM recetas r
        LEFT JOIN categorias c ON c.id = r.categoria_id
        WHERE r.favorita = 1
        ORDER BY r.fecha_creacion DESC
        LIMIT ?
    """, (limite,))

    datos = cur.fetchall()
    conn.close()

    return datos


def obtener_ultimas_recetas(limite=6):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            r.id,
            r.titulo,
            r.imagen_principal,
            r.tiempo,
            r.porciones,
            r.dificultad,
            r.favorita,
            COALESCE(c.nombre, 'Sin categoria') AS categoria
        FROM recetas r
        LEFT JOIN categorias c ON c.id = r.categoria_id
        ORDER BY r.fecha_creacion DESC
        LIMIT ?
    """, (limite,))

    datos = cur.fetchall()
    conn.close()

    return datos