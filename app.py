import numpy as np
import pandas as pd
import streamlit as st

ROJO = "#E0352B"
AZUL = "#1F6FEB"
VERDE = "#2EA043"
AMARILLO = "#F2CC0C"
RADIO_TIERRA_KM = 6371.0
POBLACION_MINIMA = 200

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    prepas = pd.read_csv("preparatorias_yucatan.csv")
    return localidades, prepas


def haversine_km(lat1, lon1, lat2, lon2):
    """Distancia en línea recta (km) sobre la superficie de la Tierra."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * RADIO_TIERRA_KM * np.arcsin(np.sqrt(a))


def simular(localidades, radio_km, nueva=None):
    """Agrega km_nuevo y las columnas lejos_hoy, lejos_nuevo y acercada.

    nueva es la fila de la localidad donde se pone la prepa nueva (o None).
    """
    df = localidades.copy()
    if nueva is None:
        df["km_nuevo"] = df["km_prepa"]
    else:
        distancia = haversine_km(df["lat"], df["lon"], nueva["lat"], nueva["lon"])
        df["km_nuevo"] = np.minimum(df["km_prepa"], distancia)
    df["lejos_hoy"] = df["km_prepa"] >= radio_km
    df["lejos_nuevo"] = df["km_nuevo"] >= radio_km
    df["acercada"] = df["lejos_hoy"] & ~df["lejos_nuevo"]
    return df


localidades, prepas = cargar_datos()

radio_km = st.slider(
    "Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5
)

candidatas = (
    localidades[localidades["poblacion"] >= POBLACION_MINIMA]
    .sort_values(["localidad", "municipio"])
)
indice_nueva = st.selectbox(
    f"¿Dónde pongo la prepa nueva? (localidades de {POBLACION_MINIMA} habitantes o más)",
    options=candidatas.index,
    format_func=lambda i: f"{candidatas.at[i, 'localidad']}, {candidatas.at[i, 'municipio']}",
    index=None,
    placeholder="Elige una localidad",
)
nueva = None if indice_nueva is None else localidades.loc[indice_nueva]

sim = simular(localidades, radio_km, nueva)
jovenes_hoy = int(sim.loc[sim["lejos_hoy"], "jovenes_15a17"].sum())
jovenes_nuevo = int(sim.loc[sim["lejos_nuevo"], "jovenes_15a17"].sum())
jovenes_acercados = jovenes_hoy - jovenes_nuevo

col1, col2, col3 = st.columns(3)
col1.metric(f"Jóvenes lejos hoy (a {radio_km} km o más)", f"{jovenes_hoy:,}")
col2.metric(
    "Jóvenes lejos con la prepa nueva",
    f"{jovenes_nuevo:,}",
    delta=f"-{jovenes_acercados:,}" if jovenes_acercados else None,
    delta_color="inverse",
)
col3.metric("Jóvenes que acercaste", f"{jovenes_acercados:,}")

siguen_lejos = sim[sim["lejos_nuevo"]]
acercadas = sim[sim["acercada"]]


def capa(df, color, tamano):
    return pd.DataFrame(
        {"lat": df["lat"], "lon": df["lon"], "color": color, "tamano": tamano}
    )


# El orden importa: lo último se dibuja encima. La prepa nueva va antes que
# las localidades acercadas para que su halo amarillo no las tape.
capas = [
    capa(siguen_lejos, ROJO, 150 + 20 * np.sqrt(siguen_lejos["jovenes_15a17"])),
    capa(prepas, AZUL, 250),
]
if nueva is not None:
    capas.append(capa(nueva.to_frame().T, AMARILLO, 1300))
capas.append(capa(acercadas, VERDE, 150 + 20 * np.sqrt(acercadas["jovenes_15a17"])))
puntos = pd.concat(capas, ignore_index=True)

st.markdown(
    f"🔴 Siguen a {radio_km} km o más de una prepa · "
    "🟢 Localidades que acercaste · "
    "🔵 Preparatorias · "
    "🟡 Prepa nueva  \n"
    "<small>El tamaño de los puntos rojos y verdes crece con los jóvenes de 15 a 17. "
    "Distancias en línea recta.</small>",
    unsafe_allow_html=True,
)
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")
