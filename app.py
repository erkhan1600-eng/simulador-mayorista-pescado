from pathlib import Path

import pandas as pd
import streamlit as st

CARPETA = Path(__file__).parent
KM_LIMITE = 5
ROJO = "#d62728"
AZUL = "#1f77b4"

st.set_page_config(
    page_title="¿Dónde pongo el próximo mayorista de pescado?",
    page_icon="🐟",
    layout="wide",
)


@st.cache_data
def cargar_datos():
    unidades = pd.read_csv(CARPETA / "unidades_pesca_yucatan.csv")
    mayoristas = pd.read_csv(CARPETA / "mayoristas_pescado_yucatan.csv")
    sitios = pd.read_csv(CARPETA / "sitios_candidatos.csv")
    km_sitios = pd.read_csv(CARPETA / "km_carretera_sitios.csv")
    return unidades, mayoristas, sitios, km_sitios


# sitios y km_sitios se usarán en los siguientes pasos del simulador.
unidades, mayoristas, sitios, km_sitios = cargar_datos()

st.title("¿Dónde pongo el próximo mayorista de pescado?")

radio_km = st.slider(
    "Un mayorista queda lejos a partir de (km por carretera)",
    min_value=1,
    max_value=30,
    value=KM_LIMITE,
)
lejanas = unidades[unidades["km_carretera"] >= radio_km]

col_personas, col_unidades = st.columns(2)
col_personas.metric(
    "Personas ocupadas en unidades lejos de un mayorista",
    f"{lejanas['personal_est'].sum():,}",
)
col_unidades.metric(
    "Unidades lejos de un mayorista",
    f"{len(lejanas):,} de {len(unidades):,}",
)

st.markdown(
    f":red[●] Unidades a {radio_km} km o más ({len(lejanas):,})"
    f" &nbsp;&nbsp; :blue[●] Mayoristas de pescado ({len(mayoristas):,})"
)

# Los mayoristas van al final para que se dibujen encima de las unidades.
puntos = pd.concat(
    [
        lejanas[["lat", "lon"]].assign(color=ROJO),
        mayoristas[["lat", "lon"]].assign(color=AZUL),
    ],
    ignore_index=True,
)
st.map(puntos, latitude="lat", longitude="lon", color="color", size=400)

st.caption(
    "Personas ocupadas: estimación con el punto medio del rango de personal del "
    "DENUE. Fuentes: DENUE, INEGI (corte 25/11/2026). Distancias por la ruta más corta "
    "sobre la Red Nacional de Caminos 2025, INEGI."
)
