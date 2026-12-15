from pathlib import Path

import pandas as pd
import streamlit as st

CARPETA = Path(__file__).parent
KM_LIMITE = 5
ROJO = "#d62728"
VERDE = "#2ca02c"
AZUL = "#1f77b4"
AMARILLO = "#ffd700"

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


unidades, mayoristas, sitios, km_sitios = cargar_datos()

st.title("¿Dónde pongo el próximo mayorista de pescado?")

radio_km = st.slider(
    "Un mayorista queda lejos a partir de (km por carretera)",
    min_value=1,
    max_value=30,
    value=KM_LIMITE,
)
unidades_por_sitio = sitios.set_index("sitio")["unidades"]
sitio = st.selectbox(
    "Sitio donde colocar el mayorista nuevo",
    sitios["sitio"],
    format_func=lambda s: f"{s} ({unidades_por_sitio[s]:,} unidades)",
)

# Distancia de cada unidad al sitio elegido; la nueva es la menor entre
# el mayorista actual más cercano y el mayorista nuevo.
km_al_sitio = (
    km_sitios.loc[km_sitios["sitio"] == sitio, ["id", "km_carretera"]]
    .rename(columns={"km_carretera": "km_sitio"})
)
datos = unidades.merge(km_al_sitio, on="id", how="left", validate="one_to_one")
datos["km_nuevo"] = datos[["km_carretera", "km_sitio"]].min(axis=1)

lejos_hoy = datos["km_carretera"] >= radio_km
lejos_con_nuevo = datos["km_nuevo"] >= radio_km
acercadas = lejos_hoy & ~lejos_con_nuevo

personas_hoy = datos.loc[lejos_hoy, "personal_est"].sum()
personas_con_nuevo = datos.loc[lejos_con_nuevo, "personal_est"].sum()
personas_acercadas = datos.loc[acercadas, "personal_est"].sum()

col_hoy, col_nuevo, col_acercadas = st.columns(3)
col_hoy.metric(
    "Personas lejos hoy",
    f"{personas_hoy:,}",
    help=f"{lejos_hoy.sum():,} de {len(datos):,} unidades",
)
col_nuevo.metric(
    "Personas lejos con el mayorista nuevo",
    f"{personas_con_nuevo:,}",
    delta=f"{-personas_acercadas:,}" if personas_acercadas else None,
    delta_color="inverse",
    help=f"{lejos_con_nuevo.sum():,} de {len(datos):,} unidades",
)
col_acercadas.metric(
    "Personas que acercaste",
    f"{personas_acercadas:,}",
    help=f"{acercadas.sum():,} unidades",
)

st.markdown(
    f":red[●] Siguen lejos ({lejos_con_nuevo.sum():,} unidades)"
    f" &nbsp;&nbsp; :green[●] Acercaste ({acercadas.sum():,} unidades)"
    f" &nbsp;&nbsp; :blue[●] Mayoristas actuales ({len(mayoristas):,})"
    " &nbsp;&nbsp; :yellow[●] Mayorista nuevo"
)

# El orden decide qué se dibuja encima. El mayorista nuevo va primero y más
# grande, como un halo, para no tapar las unidades que acerca en su localidad.
sitio_elegido = sitios.loc[sitios["sitio"] == sitio, ["lat", "lon"]]
puntos = pd.concat(
    [
        sitio_elegido.assign(color=AMARILLO, tamano=3000),
        datos.loc[lejos_con_nuevo, ["lat", "lon"]].assign(color=ROJO, tamano=400),
        datos.loc[acercadas, ["lat", "lon"]].assign(color=VERDE, tamano=400),
        mayoristas[["lat", "lon"]].assign(color=AZUL, tamano=400),
    ],
    ignore_index=True,
)
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")

st.caption(
    "Personas ocupadas: estimación con el punto medio del rango de personal del "
    "DENUE. Fuentes: DENUE, INEGI (corte 25/11/2026). Distancias por la ruta más "
    "corta sobre la Red Nacional de Caminos 2025, INEGI."
)
