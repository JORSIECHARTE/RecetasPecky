import streamlit as st

from db import (
    init_db,
    filtrar_recetas,
    obtener_recetas_favoritas,
    obtener_ultimas_recetas
)

init_db()

st.set_page_config(
    page_title="Mis Recetas",
    layout="wide"
)

st.markdown(
    """
    <style>
    .stApp {
        background: #fffaf3;
    }


    .hero {
        padding: 38px 42px;
        border-radius: 26px;
        background: linear-gradient(135deg, #fff1dc 0%, #ffd9b3 100%);
        margin-bottom: 28px;
        box-shadow: 0 8px 28px rgba(120, 80, 40, 0.10);
    }

    .hero-title {
        font-size: 2.6rem;
        font-weight: 800;
        color: #3f2f24;
        margin-bottom: 8px;
    }

    .hero-text {
        font-size: 1.15rem;
        color: #6b4f3f;
    }

    h2, h3 {
        color: #3f2f24;
    }

    div[data-testid="stImage"] img {
        height: 170px;
        object-fit: cover;
        border-radius: 16px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        min-height: 310px;
        border-radius: 18px;
        border-color: #f0d8c2;
        box-shadow: 0 4px 16px rgba(120, 80, 40, 0.06);
        background: #ffffff;
    }

    button {
        white-space: nowrap;
        border-radius: 10px !important;
    }

    div[data-testid="stTextInput"] input {
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


st.markdown(
    """
    <div class="hero">
        <div class="hero-title">Recetas</div>
        <div class="hero-text">
            Busca, guarda y organiza tus recetas en un solo lugar.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

busqueda = st.text_input(
    "Que queres cocinar hoy?",
    placeholder="Buscar por titulo, ingrediente, preparacion o nota"
)

if busqueda.strip():
    st.subheader("Resultados de busqueda")
    recetas = filtrar_recetas(busqueda)

    if not recetas:
        st.info("No se encontraron recetas.")
    else:
        columnas = st.columns(3)

        for columna, receta in zip(columnas, recetas[:3]):
            receta_id, titulo, imagen_principal, tiempo, porciones, dificultad, favorita, categoria = receta

            with columna:
                with st.container(border=True):
                    if imagen_principal:
                        st.image(imagen_principal, use_container_width=True)

                    st.subheader(titulo)
                    st.caption(categoria)

                    if tiempo:
                        st.write(f"Tiempo: {tiempo}")

st.divider()

favoritas = obtener_recetas_favoritas()

st.subheader("Favoritas")

if not favoritas:
    st.info("Todavia no hay recetas favoritas.")
else:
    columnas = st.columns(3)

    for columna, receta in zip(columnas, favoritas[:3]):
        receta_id, titulo, imagen_principal, tiempo, porciones, dificultad, favorita, categoria = receta

        with columna:
            with st.container(border=True):
                if imagen_principal:
                    st.image(imagen_principal, use_container_width=True)

                st.subheader(titulo)
                st.caption(categoria)

                detalles = []

                if tiempo:
                    detalles.append(f"Tiempo: {tiempo}")

                if dificultad:
                    detalles.append(f"Dificultad: {dificultad}")

                if detalles:
                    st.write(" | ".join(detalles))

st.divider()

ultimas = obtener_ultimas_recetas()

st.subheader("Ultimas recetas agregadas")

if not ultimas:
    st.info("Todavia no hay recetas cargadas.")
else:
    columnas = st.columns(3)

    for columna, receta in zip(columnas, ultimas[:3]):
        receta_id, titulo, imagen_principal, tiempo, porciones, dificultad, favorita, categoria = receta

        with columna:
            with st.container(border=True):
                if imagen_principal:
                    st.image(imagen_principal, use_container_width=True)

                st.subheader(titulo)
                st.caption(categoria)

                detalles = []

                if tiempo:
                    detalles.append(f"Tiempo: {tiempo}")

                if dificultad:
                    detalles.append(f"Dificultad: {dificultad}")

                if detalles:
                    st.write(" | ".join(detalles))

st.divider()

st.subheader("Accesos rapidos")

col1, col2, col3 = st.columns(3)

with col1:
    st.page_link("pages/1_Recetas.py", label="Ver recetas")

with col2:
    st.page_link("pages/3_Importar.py", label="Importar Word o PDF")

with col3:
    st.page_link("pages/2_Categorias.py", label="Organizar categorias")