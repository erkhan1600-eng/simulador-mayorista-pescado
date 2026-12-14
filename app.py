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
lejanas = unidades[unidades["km_carretera"] > KM_LIMITE]

st.title("¿Dónde pongo el próximo mayorista de pescado?")
st.markdown(
    f"**{len(lejanas):,} de {len(unidades):,}** unidades de pesca y acuicultura de "
    f"Yucatán están a más de {KM_LIMITE} km por carretera del mayorista de pescado "
    "más cercano."
)
st.markdown(
    f":red[●] Unidades a más de {KM_LIMITE} km ({len(lejanas):,})"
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
    "Fuentes: DENUE, INEGI (corte 25/11/2026). Distancias por la ruta más corta "
    "sobre la Red Nacional de Caminos 2025, INEGI."
)
