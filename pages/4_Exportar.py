from pathlib import Path

import streamlit as st
from style import aplicar_estilos

aplicar_estilos()
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from db import (
    obtener_recetas,
    obtener_receta_por_id
)

EXPORTS_DIR = Path("exports")
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

st.title("Exportar recetas")


def limpiar_nombre_archivo(texto):
    texto = texto.strip().lower()
    texto = texto.replace(" ", "_")
    texto = "".join(c for c in texto if c.isalnum() or c in ["_", "-"])
    return texto or "receta"


def exportar_receta_pdf(receta):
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
    ) = receta

    nombre_archivo = limpiar_nombre_archivo(titulo) + ".pdf"
    ruta_pdf = EXPORTS_DIR / nombre_archivo

    c = canvas.Canvas(str(ruta_pdf), pagesize=A4)
    ancho, alto = A4

    y = alto - 60

    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, y, titulo)
    y -= 35

    if imagen_principal and Path(imagen_principal).exists():
        try:
            c.drawImage(
                imagen_principal,
                50,
                y - 200,
                width=250,
                height=180,
                preserveAspectRatio=True,
                mask="auto"
            )

            y -= 220

        except Exception:
            pass

    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Categoria: {categoria}")
    y -= 18
    c.drawString(50, y, f"Tiempo: {tiempo or '-'}")
    y -= 18
    c.drawString(50, y, f"Porciones: {porciones or '-'}")
    y -= 18
    c.drawString(50, y, f"Dificultad: {dificultad or '-'}")
    y -= 35

    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, "Ingredientes")
    y -= 20

    c.setFont("Helvetica", 10)

    for linea in (ingredientes or "-").splitlines():
        c.drawString(60, y, linea[:90])
        y -= 15

        if y < 80:
            c.showPage()
            y = alto - 60
            c.setFont("Helvetica", 10)

    y -= 15

    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, "Preparacion")
    y -= 20

    c.setFont("Helvetica", 10)

    for linea in (preparacion or "-").splitlines():
        c.drawString(60, y, linea[:90])
        y -= 15

        if y < 80:
            c.showPage()
            y = alto - 60
            c.setFont("Helvetica", 10)

    if notas:
        y -= 15

        if y < 100:
            c.showPage()
            y = alto - 60

        c.setFont("Helvetica-Bold", 13)
        c.drawString(50, y, "Notas")
        y -= 20

        c.setFont("Helvetica", 10)

        for linea in notas.splitlines():
            c.drawString(60, y, linea[:90])
            y -= 15

            if y < 80:
                c.showPage()
                y = alto - 60
                c.setFont("Helvetica", 10)

    c.save()

    return ruta_pdf


recetas = obtener_recetas()

if not recetas:
    st.info("Todavia no hay recetas para exportar.")
else:
    opciones = {
        titulo: receta_id
        for receta_id, titulo, imagen_principal, tiempo, porciones, dificultad, favorita, categoria in recetas
    }

    receta_nombre = st.selectbox(
        "Seleccionar receta",
        list(opciones.keys())
    )

    if st.button("Exportar a PDF"):
        receta = obtener_receta_por_id(opciones[receta_nombre])

        if receta:
            ruta_pdf = exportar_receta_pdf(receta)
            st.success("PDF exportado correctamente.")

            with open(ruta_pdf, "rb") as archivo_pdf:
                st.download_button(
                    "Descargar PDF",
                    data=archivo_pdf,
                    file_name=ruta_pdf.name,
                    mime="application/pdf"
                )