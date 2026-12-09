import numpy as np
import pandas as pd
import streamlit as st

ROJO = "#E0352B"
AZUL = "#1F6FEB"

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    prepas = pd.read_csv("preparatorias_yucatan.csv")
    return localidades, prepas


def jovenes_lejos(localidades, radio_km):
    """Localidades a radio_km o más de la prepa más cercana y sus jóvenes de 15 a 17."""
    lejanas = localidades[localidades["km_prepa"] >= radio_km]
    return lejanas, int(lejanas["jovenes_15a17"].sum())


localidades, prepas = cargar_datos()

radio_km = st.slider(
    "Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5
)

lejanas, total_jovenes = jovenes_lejos(localidades, radio_km)

col1, col2, col3 = st.columns(3)
col1.metric(f"Jóvenes de 15 a 17 que viven a {radio_km} km o más", f"{total_jovenes:,}")
col2.metric("Localidades lejos", f"{len(lejanas):,}")
col3.metric("Preparatorias", f"{len(prepas):,}")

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

st.markdown(
    f"🔴 Localidades a {radio_km} km o más de una preparatoria "
    "(más grande = más jóvenes de 15 a 17) · 🔵 Preparatorias"
)
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")
