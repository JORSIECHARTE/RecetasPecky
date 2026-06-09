from pathlib import Path
import shutil
from datetime import datetime
from db import (
    obtener_estadisticas,
    obtener_rutas_imagenes_usadas
)

import streamlit as st
from style import aplicar_estilos

aplicar_estilos()

DB_PATH = Path("data/recetas.db")
BACKUP_DIR = Path("exports/backups")
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

st.title("Configuracion")
stats = obtener_estadisticas()

st.subheader("Informacion de la base")

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Recetas",
        stats["recetas"]
    )

    st.metric(
        "Categorias",
        stats["categorias"]
    )

with col2:
    st.metric(
        "Recetas con imagen",
        stats["recetas_con_imagen"]
    )

    st.metric(
        "Imagenes adicionales",
        stats["imagenes_adicionales"]
    )

st.divider()

st.subheader("Copia de seguridad")

st.write(
    "Desde esta seccion podes descargar una copia de seguridad de todas las recetas."
)

if DB_PATH.exists():
    with open(DB_PATH, "rb") as archivo_db:
        st.download_button(
            "Descargar backup",
            data=archivo_db,
            file_name="backup_recetas.db",
            mime="application/octet-stream"
        )
else:
    st.warning("Todavia no existe una base de datos para respaldar.")

st.divider()

st.subheader("Restaurar copia de seguridad")

st.warning(
    "Restaurar un backup reemplaza la base actual. Usalo solo si estas seguro."
)

archivo_backup = st.file_uploader(
    "Seleccionar archivo backup",
    type=["db"]
)

if archivo_backup is not None:
    if st.button("Restaurar backup"):
        if DB_PATH.exists():
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            copia_seguridad_actual = BACKUP_DIR / f"recetas_antes_de_restaurar_{fecha}.db"
            shutil.copy(DB_PATH, copia_seguridad_actual)

        with open(DB_PATH, "wb") as archivo_destino:
            shutil.copyfileobj(archivo_backup, archivo_destino)

        st.success("Backup restaurado correctamente. Reinicia la aplicacion para ver los cambios.")

st.divider()

st.subheader("Limpiar imagenes huerfanas")

st.write(
    "Busca imagenes guardadas en la carpeta de imagenes que ya no estan asociadas a ninguna receta."
)

IMAGES_DIR = Path("uploads/imagenes")

if IMAGES_DIR.exists():
    archivos_imagenes = {
        str(ruta)
        for ruta in IMAGES_DIR.iterdir()
        if ruta.is_file()
    }

    rutas_usadas = obtener_rutas_imagenes_usadas()

    imagenes_huerfanas = sorted(archivos_imagenes - rutas_usadas)

    st.write(f"Imagenes huerfanas encontradas: {len(imagenes_huerfanas)}")

    if imagenes_huerfanas:
        with st.expander("Ver imagenes huerfanas"):
            for ruta in imagenes_huerfanas:
                st.write(ruta)

        if st.button("Eliminar imagenes huerfanas"):
            for ruta in imagenes_huerfanas:
                Path(ruta).unlink(missing_ok=True)

            st.success("Imagenes huerfanas eliminadas correctamente.")
            st.rerun()
else:
    st.info("Todavia no existe la carpeta de imagenes.")