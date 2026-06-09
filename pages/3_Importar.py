from pathlib import Path
import shutil
import pdfplumber


from docx import Document

from db import (
    crear_receta,
    obtener_rutas_categorias
)
import streamlit as st
from style import aplicar_estilos

aplicar_estilos()

DOCUMENTS_DIR = Path("uploads/documentos")
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

st.title("Importar receta desde Word")

if st.session_state.get("receta_importada"):
    st.success("Receta importada correctamente.")
    st.session_state["receta_importada"] = False


def extraer_texto_docx(ruta_archivo):
    documento = Document(ruta_archivo)
    textos = []

    for parrafo in documento.paragraphs:
        texto = parrafo.text.strip()

        if texto:
            textos.append(texto)

    return "\n".join(textos)

def extraer_texto_pdf(ruta_archivo):
    textos = []

    with pdfplumber.open(ruta_archivo) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text()

            if texto:
                textos.append(texto.strip())

    return "\n".join(textos)


def dividir_texto_receta(texto):
    titulo = ""
    ingredientes = ""
    preparacion = ""
    notas = ""

    lineas = texto.splitlines()

    if lineas:
        titulo = lineas[0].strip()

    seccion_actual = None

    for linea in lineas[1:]:
        linea_limpia = linea.strip()
        linea_lower = linea_limpia.lower()

        if linea_lower == "ingredientes":
            seccion_actual = "ingredientes"
            continue

        if linea_lower in ["preparacion", "preparación"]:
            seccion_actual = "preparacion"
            continue

        if linea_lower == "notas":
            seccion_actual = "notas"
            continue

        if seccion_actual == "ingredientes":
            ingredientes += linea_limpia + "\n"

        elif seccion_actual == "preparacion":
            preparacion += linea_limpia + "\n"

        elif seccion_actual == "notas":
            notas += linea_limpia + "\n"

    return {
        "titulo": titulo.strip(),
        "ingredientes": ingredientes.strip(),
        "preparacion": preparacion.strip(),
        "notas": notas.strip()
    }


uploader_key = f"import_uploader_{st.session_state.get('import_version', 0)}"

archivo = st.file_uploader(
    "Seleccionar archivo Word o PDF",
    type=["docx", "pdf"],
    key=uploader_key
)

if archivo is not None:
    ruta_archivo = DOCUMENTS_DIR / archivo.name

    with open(ruta_archivo, "wb") as buffer:
        shutil.copyfileobj(archivo, buffer)

    extension = Path(archivo.name).suffix.lower()

    if extension == ".docx":
       texto_extraido = extraer_texto_docx(ruta_archivo)

    elif extension == ".pdf":
        texto_extraido = extraer_texto_pdf(ruta_archivo)

    else:
        texto_extraido = ""

    datos = dividir_texto_receta(texto_extraido)

    st.info("Archivo leido correctamente. Revisa los campos antes de guardar.")

    rutas = obtener_rutas_categorias()
    opciones_categorias = {"Sin categoria": None}

    for categoria_id, ruta in rutas:
        opciones_categorias[ruta] = categoria_id

    form_key = f"form_importar_receta_{st.session_state.get('import_version', 0)}"

    with st.form(form_key):
        titulo = st.text_input(
            "Titulo",
            value=datos["titulo"]
        )

        categoria_nombre = st.selectbox(
            "Categoria",
            list(opciones_categorias.keys())
        )

        ingredientes = st.text_area(
            "Ingredientes",
            value=datos["ingredientes"],
            height=200
        )

        preparacion = st.text_area(
            "Preparacion",
            value=datos["preparacion"],
            height=250
        )

        notas = st.text_area(
            "Notas",
            value=datos["notas"],
            height=120
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            tiempo = st.text_input("Tiempo")

        with col2:
            porciones = st.text_input("Porciones")

        with col3:
            dificultad = st.selectbox(
                "Dificultad",
                ["", "Facil", "Media", "Dificil"]
            )

        favorita = st.checkbox("Marcar como favorita")

        guardar = st.form_submit_button("Guardar receta importada")

        if guardar and titulo.strip():
            crear_receta(
                titulo.strip(),
                opciones_categorias[categoria_nombre],
                None,
                ingredientes.strip(),
                preparacion.strip(),
                tiempo.strip(),
                porciones.strip(),
                dificultad,
                notas.strip(),
                favorita
            )

            st.session_state["import_version"] = (
                st.session_state.get("import_version", 0) + 1
            )
            st.session_state["receta_importada"] = True
            st.rerun()