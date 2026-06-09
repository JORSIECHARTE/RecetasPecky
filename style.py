import streamlit as st


def aplicar_estilos():
    st.markdown(
        """
        <style>
        .stApp {
            background: #fffaf3;
        }
                  
        h1, h2, h3 {
            color: #3f2f24;
        }

        div[data-testid="stImage"] img {
            object-fit: cover;
            border-radius: 16px;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 18px;
            border-color: #f0d8c2;
            box-shadow: 0 4px 16px rgba(120, 80, 40, 0.06);
            background: #ffffff;
        }

        button {
            white-space: nowrap;
            border-radius: 10px !important;
        }

        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea {
            border-radius: 12px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )