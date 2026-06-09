import streamlit as st
from style import aplicar_estilos

aplicar_estilos()

from db import (
    crear_categoria,
    obtener_categorias,
    eliminar_categoria,
    construir_arbol_categorias,
    obtener_rutas_categorias
)

st.title("Categorias")

st.write("Crea categorias principales y subcategorias en forma de arbol.")

categorias = obtener_categorias()
rutas = obtener_rutas_categorias()

opciones_padre = {"Sin categoria superior": None}

for categoria_id, ruta in rutas:
    opciones_padre[ruta] = categoria_id

with st.form("form_categoria"):
    nombre = st.text_input("Nombre")
    categoria_padre = st.selectbox(
        "Ubicar dentro de",
        list(opciones_padre.keys())
    )

    guardar = st.form_submit_button("Guardar")

    if guardar and nombre.strip():
        crear_categoria(
            nombre.strip(),
            opciones_padre[categoria_padre]
        )
        st.rerun()

st.divider()

categorias = obtener_categorias()
arbol = construir_arbol_categorias(categorias)


def mostrar_categoria(item, nivel=0):
    sangria = "&nbsp;" * (nivel * 6)

    col1, col2 = st.columns([6, 1])

    with col1:
        st.markdown(
            f"{sangria}{item['nombre']}",
            unsafe_allow_html=True
        )

    with col2:
        if st.button("Eliminar", key=f"del_cat_{item['id']}"):
            eliminar_categoria(item["id"])
            st.rerun()

    for child in item["children"]:
        mostrar_categoria(child, nivel + 1)


if not arbol:
    st.info("Todavia no hay categorias cargadas.")
else:
    for item in arbol:
        mostrar_categoria(item)