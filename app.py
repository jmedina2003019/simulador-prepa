import numpy as np
import pandas as pd
import streamlit as st

UMBRAL_KM = 5
ROJO = "#E0352B"
AZUL = "#1F6FEB"

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    prepas = pd.read_csv("preparatorias_yucatan.csv")
    return localidades, prepas


localidades, prepas = cargar_datos()

lejanas = localidades[localidades["km_prepa"] > UMBRAL_KM]

puntos_lejanas = pd.DataFrame(
    {
        "lat": lejanas["lat"],
        "lon": lejanas["lon"],
        "color": ROJO,
        "tamano": 150 + 20 * np.sqrt(lejanas["jovenes_15a17"]),
    }
)
puntos_prepas = pd.DataFrame(
    {
        "lat": prepas["lat"],
        "lon": prepas["lon"],
        "color": AZUL,
        "tamano": 250,
    }
)
puntos = pd.concat([puntos_lejanas, puntos_prepas], ignore_index=True)

col1, col2, col3 = st.columns(3)
col1.metric(f"Localidades a más de {UMBRAL_KM} km", f"{len(lejanas):,}")
col2.metric("Jóvenes de 15 a 17 en ellas", f"{int(lejanas['jovenes_15a17'].sum()):,}")
col3.metric("Preparatorias", f"{len(prepas):,}")

st.markdown(
    f"🔴 Localidades a más de {UMBRAL_KM} km de una preparatoria "
    "(más grande = más jóvenes de 15 a 17) · 🔵 Preparatorias"
)
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")
