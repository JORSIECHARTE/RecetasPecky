from pathlib import Path
from datetime import datetime
import shutil

import streamlit as st
from style import aplicar_estilos

aplicar_estilos()

from db import (
    crear_receta,
    obtener_recetas,
    obtener_rutas_categorias,
    obtener_receta_por_id,
    eliminar_receta,
    actualizar_receta,
    obtener_receta_para_editar,
    buscar_recetas,
    filtrar_recetas,
    agregar_imagen_receta,
    obtener_imagenes_receta,
    eliminar_imagen_receta
)

IMAGES_DIR = Path("uploads/imagenes")
IMAGES_DIR.mkdir(parents=True, exist_ok=True)


def guardar_imagen(imagen, titulo):
    if imagen is None:
        return None

    extension = Path(imagen.name).suffix.lower()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    nombre_limpio = titulo.strip().replace(" ", "_").lower()
    nombre_archivo = f"{timestamp}_{nombre_limpio}{extension}"
    ruta_imagen = IMAGES_DIR / nombre_archivo

    with open(ruta_imagen, "wb") as buffer:
        shutil.copyfileobj(imagen, buffer)

    return str(ruta_imagen)


st.title("Recetas")

st.markdown(
    """
    <style>
    div[data-testid="stImage"] img {
        height: 180px;
        object-fit: cover;
        border-radius: 10px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        min-height: 430px;
    }

    button {
        white-space: nowrap;
    }
    </style>
    """,
    unsafe_allow_html=True
)

if st.session_state.get("receta_guardada"):
    st.success("Receta guardada correctamente.")
    st.session_state["receta_guardada"] = False

if st.session_state.get("receta_actualizada"):
    st.success("Receta actualizada correctamente.")
    st.session_state["receta_actualizada"] = False

tab1, tab2 = st.tabs(["Ver recetas", "Nueva / editar receta"])

with tab1:
    if st.session_state.get("receta_seleccionada"):
        receta_detalle = obtener_receta_por_id(
            st.session_state["receta_seleccionada"]
        )

        if receta_detalle:
            (
                receta_id,
                titulo,
                imagen_principal,
                ingredientes,
                preparacion,
                tiempo,
                porciones,
                dificultad,
                notas,
                favorita,
                categoria
            ) = receta_detalle

            if st.button("Volver al listado"):
                st.session_state["receta_seleccionada"] = None
                st.rerun()

            
            st.markdown(
                """
                <style>
                .receta-detalle {
                    max-width: 900px;
                    margin: auto;
                }

                .receta-titulo {
                    text-align: center;
                    margin-bottom: 20px;
                }

                .receta-info {
                    text-align: center;
                    font-size: 1.05rem;
                    margin-top: 15px;
                    margin-bottom: 25px;
                }
                </style>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                f"<h1 class='receta-titulo'>{titulo}</h1>",
                unsafe_allow_html=True
            )

            if imagen_principal:
                col1, col2, col3 = st.columns([1, 3, 1])

                with col2:
                    st.image(
                        imagen_principal,
                        use_container_width=True
                    )

            st.markdown(
                f"""
                <div class="receta-info">
                    {categoria}<br>
                    {tiempo or '-'} | {porciones or '-'} | {dificultad or '-'}
                </div>
                """,
                unsafe_allow_html=True
            )

            st.divider()

            st.subheader("Ingredientes")
            st.write(ingredientes or "-")

            st.divider()

            st.subheader("Preparacion")
            st.write(preparacion or "-")

            if notas:
                st.divider()
                st.subheader("Notas")
                st.write(notas)
            st.stop()

    busqueda = st.text_input(
        "Buscar receta",
        placeholder="Buscar por titulo, ingrediente, preparacion o nota"
    )

    rutas_filtro = obtener_rutas_categorias()
    opciones_filtro = {"Todas": None}

    for categoria_id, ruta in rutas_filtro:
        opciones_filtro[ruta] = categoria_id

    col_filtro1, col_filtro2 = st.columns([3, 1])

    with col_filtro1:
        categoria_filtro_nombre = st.selectbox(
            "Filtrar por categoria",
            list(opciones_filtro.keys())
        )

    with col_filtro2:
        solo_favoritas = st.checkbox("Solo favoritas")

    recetas = filtrar_recetas(
        busqueda,
        opciones_filtro[categoria_filtro_nombre],
        solo_favoritas
    )

    if not recetas:
        st.info("Todavia no hay recetas cargadas.")
    else:
        columnas_por_fila = 3

        for i in range(0, len(recetas), columnas_por_fila):
            columnas = st.columns(columnas_por_fila)

            for columna, receta in zip(columnas, recetas[i:i + columnas_por_fila]):
                (
                    receta_id,
                    titulo,
                    imagen_principal,
                    tiempo,
                    porciones,
                    dificultad,
                    favorita,
                    categoria
                ) = receta

                with columna:
                    with st.container(border=True):
                        imagenes_extra_db = obtener_imagenes_receta(receta_id)

                        imagenes_tarjeta = []

                        if imagen_principal:
                            imagenes_tarjeta.append(imagen_principal)

                        for _, ruta_extra in imagenes_extra_db:
                            imagenes_tarjeta.append(ruta_extra)

                        indice_key = f"imagen_actual_{receta_id}"

                        if indice_key not in st.session_state:
                            st.session_state[indice_key] = 0

                        if imagenes_tarjeta:
                            total_imagenes = len(imagenes_tarjeta)

                            if st.session_state[indice_key] >= total_imagenes:
                                st.session_state[indice_key] = 0

                            st.image(
                                imagenes_tarjeta[st.session_state[indice_key]],
                                use_container_width=True
                            )

                            if total_imagenes > 1:
                                nav1, nav2, nav3 = st.columns([1, 1, 1])

                                with nav1:
                                    if st.button(
                                        "<",
                                        key=f"img_prev_{receta_id}",
                                        use_container_width=True
                                    ):
                                        st.session_state[indice_key] = (
                                            st.session_state[indice_key] - 1
                                        ) % total_imagenes
                                        st.rerun()

                                with nav2:
                                    st.caption(
                                        f"{st.session_state[indice_key] + 1}/{total_imagenes}"
                                    )

                                with nav3:
                                    if st.button(
                                        ">",
                                        key=f"img_next_{receta_id}",
                                        use_container_width=True
                                    ):
                                        st.session_state[indice_key] = (
                                            st.session_state[indice_key] + 1
                                        ) % total_imagenes
                                        st.rerun()

                        st.subheader(titulo)
                        st.caption(categoria)

                        detalles = []

                        if tiempo:
                            detalles.append(f"Tiempo: {tiempo}")

                        if porciones:
                            detalles.append(f"Porciones: {porciones}")

                        if dificultad:
                            detalles.append(f"Dificultad: {dificultad}")

                        if detalles:
                            st.write(" | ".join(detalles))

                        if favorita:
                            st.write("Favorita")

                        btn1, btn2, btn3 = st.columns(3)

                        with btn1:
                            if st.button(
                                "Ver",
                                key=f"ver_{receta_id}",
                                use_container_width=True
                            ):
                                st.session_state["receta_seleccionada"] = receta_id
                                st.rerun()

                        with btn2:
                            if st.button(
                                "Editar",
                                key=f"editar_{receta_id}",
                                use_container_width=True
                            ):
                                st.session_state["receta_editando"] = receta_id
                                st.rerun()

                        with btn3:
                            if st.button(
                                "Eliminar",
                                key=f"eliminar_{receta_id}",
                                use_container_width=True
                            ):
                                eliminar_receta(receta_id)
                                st.rerun()
with tab2:
    receta_editando = None

    if st.session_state.get("receta_editando"):
        receta_editando = obtener_receta_para_editar(
            st.session_state["receta_editando"]
        )

    rutas = obtener_rutas_categorias()
    opciones_categorias = {"Sin categoria": None}

    for categoria_id, ruta in rutas:
        opciones_categorias[ruta] = categoria_id

    opciones_nombres = list(opciones_categorias.keys())

    valores = {
        "id": None,
        "titulo": "",
        "categoria_id": None,
        "imagen_principal": None,
        "ingredientes": "",
        "preparacion": "",
        "tiempo": "",
        "porciones": "",
        "dificultad": "",
        "notas": "",
        "favorita": 0
    }

    if receta_editando:
        (
            valores["id"],
            valores["titulo"],
            valores["categoria_id"],
            valores["imagen_principal"],
            valores["ingredientes"],
            valores["preparacion"],
            valores["tiempo"],
            valores["porciones"],
            valores["dificultad"],
            valores["notas"],
            valores["favorita"]
        ) = receta_editando

        st.subheader("Editar receta")
    else:
        st.subheader("Nueva receta")

    categoria_actual = "Sin categoria"

    for nombre_opcion, categoria_id in opciones_categorias.items():
        if categoria_id == valores["categoria_id"]:
            categoria_actual = nombre_opcion
            break

    categoria_index = opciones_nombres.index(categoria_actual)

    form_key = (
        "form_receta_editar"
        if receta_editando
        else f"form_receta_nueva_{st.session_state.get('form_version', 0)}"
    )

    with st.form(form_key):
        titulo = st.text_input(
            "Titulo",
            value=valores["titulo"] or ""
        )

        if valores["imagen_principal"]:
            st.write("Imagen actual")
            st.image(valores["imagen_principal"], width=250)

        imagen = st.file_uploader(
            "Imagen principal",
            type=["jpg", "jpeg", "png", "webp"]
        )

        imagenes_extra = st.file_uploader(
            "Imagenes adicionales",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True
        )

        categoria_nombre = st.selectbox(
            "Categoria",
            opciones_nombres,
            index=categoria_index
        )

        ingredientes = st.text_area(
            "Ingredientes",
            value=valores["ingredientes"] or ""
        )

        preparacion = st.text_area(
            "Preparacion",
            value=valores["preparacion"] or ""
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            tiempo = st.text_input(
                "Tiempo",
                value=valores["tiempo"] or ""
            )

        with col2:
            porciones = st.text_input(
                "Porciones",
                value=valores["porciones"] or ""
            )

        dificultades = ["", "Facil", "Media", "Dificil"]
        dificultad_actual = valores["dificultad"] or ""

        if dificultad_actual not in dificultades:
            dificultad_actual = ""

        with col3:
            dificultad = st.selectbox(
                "Dificultad",
                dificultades,
                index=dificultades.index(dificultad_actual)
            )

        notas = st.text_area(
            "Notas",
            value=valores["notas"] or ""
        )

        favorita = st.checkbox(
            "Marcar como favorita",
            value=bool(valores["favorita"])
        )

        guardar = st.form_submit_button(
            "Actualizar receta" if receta_editando else "Guardar receta"
        )

        if guardar and titulo.strip():
            nueva_imagen = guardar_imagen(imagen, titulo)

            if receta_editando:
                imagen_final = nueva_imagen or valores["imagen_principal"]

                actualizar_receta(
                    valores["id"],
                    titulo.strip(),
                    opciones_categorias[categoria_nombre],
                    imagen_final,
                    ingredientes.strip(),
                    preparacion.strip(),
                    tiempo.strip(),
                    porciones.strip(),
                    dificultad,
                    notas.strip(),
                    favorita
                )

                for imagen_extra in imagenes_extra:
                    ruta_extra = guardar_imagen(imagen_extra, titulo)
                    agregar_imagen_receta(valores["id"], ruta_extra)

                st.session_state["receta_editando"] = None
                st.session_state["receta_actualizada"] = True
                st.rerun()

            else:
                receta_id_nueva = crear_receta(
                    titulo.strip(),
                    opciones_categorias[categoria_nombre],
                    nueva_imagen,
                    ingredientes.strip(),
                    preparacion.strip(),
                    tiempo.strip(),
                    porciones.strip(),
                    dificultad,
                    notas.strip(),
                    favorita
                )

                for imagen_extra in imagenes_extra:
                    ruta_extra = guardar_imagen(imagen_extra, titulo)
                    agregar_imagen_receta(receta_id_nueva, ruta_extra)

                st.session_state["form_version"] = (
                    st.session_state.get("form_version", 0) + 1
                )
                st.session_state["receta_guardada"] = True
                st.rerun()

    if receta_editando:
        if st.button("Cancelar edicion"):
            st.session_state["receta_editando"] = None
            st.rerun()