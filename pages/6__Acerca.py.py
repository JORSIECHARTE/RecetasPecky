import streamlit as st

from style import aplicar_estilos

aplicar_estilos()

st.set_page_config(
    page_title="Acerca de",
    layout="centered"
)

st.title("Acerca de")

st.markdown(
    """
    ### Recetas Pecky

    Aplicación desarrollada en Python y Streamlit para organizar,
    almacenar y consultar recetas de cocina de forma simple y visual.
    """
)

st.divider()

st.subheader("Características")

st.markdown(
    """
    - Gestión completa de recetas (crear, editar y eliminar)
    - Categorías jerárquicas
    - Imágenes principales y adicionales
    - Búsqueda de recetas
    - Recetas favoritas
    - Importación desde Word (.docx)
    - Importación desde PDF
    - Exportación a PDF
    - Copias de seguridad (backup)
    - Restauración de backups
    - Limpieza de imágenes huérfanas
    """
)

st.divider()

st.subheader("Tecnologías utilizadas")

st.markdown(
    """
    - Python
    - Streamlit
    - SQLite
    - Pillow
    - python-docx
    - pdfplumber
    - reportlab
    """
)

st.divider()

st.subheader("Versión")

st.write("Recetas Pecky v1.0")

st.divider()

st.caption(
    "Proyecto desarrollado como aplicación de escritorio para la organización y conservación de recetas familiares."
)