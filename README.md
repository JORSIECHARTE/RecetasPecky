# Recetas Pecky

Aplicación de escritorio desarrollada en Python y Streamlit para organizar, almacenar y consultar recetas de cocina de forma simple, visual y centralizada.

## Características

* Crear, editar y eliminar recetas.
* Organización mediante categorías jerárquicas.
* Imágenes principales y múltiples imágenes adicionales.
* Búsqueda de recetas por contenido.
* Sistema de recetas favoritas.
* Importación de recetas desde archivos Word (.docx).
* Importación de recetas desde archivos PDF.
* Exportación de recetas a PDF.
* Copias de seguridad (backup).
* Restauración de backups.
* Limpieza de imágenes huérfanas.
* Interfaz moderna desarrollada con Streamlit.

## Tecnologías utilizadas

* Python
* Streamlit
* SQLite
* Pillow
* python-docx
* pdfplumber
* reportlab

## Instalación

1. Clonar el repositorio:

```bash
git clone https://github.com/USUARIO/RecetasPecky.git
cd RecetasPecky
```

2. Crear un entorno virtual:

```bash
python -m venv .venv
```

3. Activar el entorno virtual:

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

4. Instalar dependencias:

```bash
pip install -r requirements.txt
```

5. Ejecutar la aplicación:

```bash
streamlit run app.py
```

## Estructura del proyecto

```text
RecetasPecky
├── app.py
├── db.py
├── style.py
├── requirements.txt
├── pages/
├── assets/
├── uploads/
└── data/
```

## Notas

Las carpetas `data` y `uploads` contienen información generada por el usuario y no forman parte del repositorio público.

## Licencia

Proyecto desarrollado con fines educativos y personales.
