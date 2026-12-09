# EJERCICIOS 5, 6 y 7 - Estadios del Mundial 2026

#
# EJERCICIO 5: API de OpenStreetMap (v0.6)
# La API v0.6 consulta elementos (node, way, relation) por su identificador y no
# requiere usuario ni clave, pero no permite buscar por nombre. Por eso usamos
# antes Nominatim (buscador sobre datos de OpenStreetMap), que traduce el nombre
# del estadio a tipo e identificador. La posición es el centro del rectángulo
# que envuelve los nodos del elemento.

import re
import time
from pathlib import Path

import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from streamlit import runtime

'''
CARPETA = Path(__file__).parent
CABECERAS = {"User-Agent": "practica-estadios/1.0"}  # lo exige Nominatim


def coordenadas(nombre):
    # 1. Nominatim: del nombre al tipo e identificador
    r = requests.get("https://nominatim.openstreetmap.org/search",
                     params={"q": nombre, "format": "json", "limit": 1},
                     headers=CABECERAS, timeout=60)
    r.raise_for_status()
    time.sleep(1.1)  # respetar el límite de uso
    if not r.json():
        return None, None, "NO ENCONTRADO"
    estadio = r.json()[0]
    tipo, ident = estadio["osm_type"], estadio["osm_id"]

    # 2. API v0.6: nodos que forman el elemento
    sufijo = "" if tipo == "node" else "/full"
    r = requests.get(f"https://api.openstreetmap.org/api/0.6/{tipo}/{ident}{sufijo}.json",
                     headers=CABECERAS, timeout=60)
    r.raise_for_status()
    nodos = [e for e in r.json()["elements"] if e["type"] == "node"]
    lats = [n["lat"] for n in nodos]
    lons = [n["lon"] for n in nodos]

    # 3. Centro del estadio
    return (min(lats) + max(lats)) / 2, (min(lons) + max(lons)) / 2, estadio["display_name"]


# Las consultas solo se hacen la primera vez, si no existe el fichero de salida
if not (CARPETA / "estadios_geo.xlsx").exists():

    # Ejemplo del ejercicio 5
    print("Estadio Azteca:", coordenadas("Estadio Azteca"))

    # EJERCICIO 6

    # Si no existe la lista de estadios, la sacamos de los partidos
    if not (CARPETA / "estadios.xlsx").exists():
        lista = pd.read_excel(CARPETA / "partidosWC26.xlsx")
        lista = lista[["estadio", "ciudad_partido"]].drop_duplicates("estadio")
        lista = lista.rename(columns={"ciudad_partido": "ciudad"})
        lista.to_excel(CARPETA / "estadios.xlsx", index=False)

    df = pd.read_excel(CARPETA / "estadios.xlsx")

    latitudes, longitudes, encontrados = [], [], []
    for nombre in df["estadio"]:
        m = re.search(r"\((.+)\)", nombre)
        lat, lon, texto = coordenadas(m.group(1) if m else nombre)
        print(nombre, "->", lat, lon)
        latitudes.append(lat)
        longitudes.append(lon)
        encontrados.append(texto)

    df["lat"] = latitudes
    df["lon"] = longitudes
    df["resultado_osm"] = encontrados
    df.to_excel(CARPETA / "estadios_geo.xlsx", index=False)
    print("Guardado en estadios_geo.xlsx")

else:  # lanzado con "streamlit run": EJERCICIO 7

    st.set_page_config(page_title="Mundial 2026", layout="wide")
    st.title("Mundial 2026: partidos y goles por estadio")

    estadios = pd.read_excel(CARPETA / "estadios_geo.xlsx")
    partidos = pd.read_excel(CARPETA / "partidosWC26.xlsx")
    # La tanda de penaltis va en columnas aparte y no se suma
    partidos["goles"] = partidos["marcador_local"] + partidos["marcador_visitante"]

    # Selector de ronda
    rondas = list(partidos.sort_values("index_partido")["ronda"].dropna().unique())
    eleccion = st.selectbox("Ronda", ["Todas"] + rondas)
    if eleccion != "Todas":
        partidos = partidos[partidos["ronda"] == eleccion]

    # Partidos y goles por estadio
    resumen = partidos.groupby("estadio").agg(
        partidos=("ronda", "size"), goles=("goles", "sum")).reset_index()
    datos = resumen.merge(estadios, on="estadio").dropna(subset=["lat", "lon"])

    if len(datos) < len(resumen):
        st.warning(f"{len(resumen) - len(datos)} estadios sin coordenadas")

    # Mapa
    fig = px.scatter_geo(datos, lat="lat", lon="lon", size="partidos",
                         color="goles", hover_name="estadio",
                         hover_data={"partidos": True, "goles": True,
                                     "lat": False, "lon": False},
                         size_max=30, color_continuous_scale="Viridis")
    fig.update_geos(scope="north america", showcountries=True, showland=True,
                    lataxis_range=[14, 56], lonaxis_range=[-130, -60])
    fig.update_layout(height=600, margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(datos[["estadio", "ciudad", "partidos", "goles"]], hide_index=True)

'''



#
# EJERCICIO 5: API de OpenStreetMap (v0.6)
# La API v0.6 consulta elementos (node, way, relation) por su identificador y no
# requiere usuario ni clave, pero no permite buscar por nombre. Por eso usamos
# antes Nominatim (buscador sobre datos de OpenStreetMap), que traduce el nombre
# del estadio a tipo e identificador. La posición es el centro del rectángulo
# que envuelve los nodos del elemento.

from pathlib import Path
CARPETA = Path(__file__).parent
CABECERAS = {"User-Agent": "practica-estadios/1.0"}  # lo exige Nominatim


def coordenadas(nombre):
    # 1. Nominatim: del nombre al tipo e identificador
    r = requests.get("https://nominatim.openstreetmap.org/search",
                     params={"q": nombre, "format": "json", "limit": 1},
                     headers=CABECERAS, timeout=60)
    r.raise_for_status()
    time.sleep(1.1)  # respetar el límite de uso
    if not r.json():
        return None, None, "NO ENCONTRADO"
    estadio = r.json()[0]
    tipo, ident = estadio["osm_type"], estadio["osm_id"]

    # 2. API v0.6: nodos que forman el elemento
    sufijo = "" if tipo == "node" else "/full"
    r = requests.get(f"https://api.openstreetmap.org/api/0.6/{tipo}/{ident}{sufijo}.json",
                     headers=CABECERAS, timeout=60)
    r.raise_for_status()
    nodos = [e for e in r.json()["elements"] if e["type"] == "node"]
    lats = [n["lat"] for n in nodos]
    lons = [n["lon"] for n in nodos]

    # 3. Centro del estadio
    return (min(lats) + max(lats)) / 2, (min(lons) + max(lons)) / 2, estadio["display_name"]


# Ejemplo del ejercicio 5
if "azteca" not in st.session_state:
    st.session_state["azteca"] = coordenadas("Estadio Azteca")

# Solo se consulta la primera vez; para repetirlo, borrar estadios_geo.xlsx
if not (CARPETA / "estadios_geo.xlsx").exists():
    # EJERCICIO 6

    # Si no existe la lista de estadios, la sacamos de los partidos
    if not (CARPETA / "estadios.xlsx").exists():
        lista = pd.read_excel(CARPETA / "partidosWC26.xlsx")
        lista = lista[["estadio", "ciudad_partido"]].drop_duplicates("estadio")
        lista = lista.rename(columns={"ciudad_partido": "ciudad"})
        lista.to_excel(CARPETA / "estadios.xlsx", index=False)

    df = pd.read_excel(CARPETA / "estadios.xlsx")

    latitudes, longitudes, encontrados = [], [], []
    for nombre in df["estadio"]:
        m = re.search(r"\((.+)\)", nombre)
        lat, lon, texto = coordenadas(m.group(1) if m else nombre)
        st.write(nombre, "->", lat, lon)
        latitudes.append(lat)
        longitudes.append(lon)
        encontrados.append(texto)

    df["lat"] = latitudes
    df["lon"] = longitudes
    df["resultado_osm"] = encontrados
    df.to_excel(CARPETA / "estadios_geo.xlsx", index=False)
    st.success("Guardado en estadios_geo.xlsx")



# EJERCICIO 7: dashboard
st.header("Ejercicio 7: partidos y goles por estadio")

estadios = pd.read_excel(CARPETA / "estadios_geo.xlsx")
partidos = pd.read_excel(CARPETA / "partidosWC26.xlsx")
# La tanda de penaltis va en columnas aparte y no se suma
partidos["goles"] = partidos["marcador_local"] + partidos["marcador_visitante"]

# Selector de ronda
rondas = list(partidos.sort_values("index_partido")["ronda"].dropna().unique())
eleccion = st.selectbox("Ronda", ["Todas"] + rondas)
if eleccion != "Todas":
    partidos = partidos[partidos["ronda"] == eleccion]

# Partidos y goles por estadio
resumen = partidos.groupby("estadio").agg(
    partidos=("ronda", "size"), goles=("goles", "sum")).reset_index()
datos = resumen.merge(estadios, on="estadio").dropna(subset=["lat", "lon"])

if len(datos) < len(resumen):
    st.warning(f"{len(resumen) - len(datos)} estadios sin coordenadas")

# Mapa
fig = px.scatter_geo(datos, lat="lat", lon="lon", size="partidos",
                     color="goles", hover_name="estadio",
                     hover_data={"partidos": True, "goles": True,
                                 "lat": False, "lon": False},
                     size_max=30, color_continuous_scale="Viridis")
fig.update_geos(scope="north america", showcountries=True, showland=True,
                lataxis_range=[14, 56], lonaxis_range=[-130, -60])
fig.update_layout(height=600, margin=dict(l=0, r=0, t=0, b=0))
st.plotly_chart(fig, use_container_width=True)
st.dataframe(datos[["estadio", "ciudad", "partidos", "goles"]], hide_index=True)
