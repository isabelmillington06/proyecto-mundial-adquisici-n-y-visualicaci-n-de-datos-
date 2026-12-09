import requests
import pandas as pd
import matplotlib.pyplot as plt
import re
import time

HEADERS = {"X-Auth-Token": "d703e9275efc44d29f438b56fd38bd74"} 
sesion = requests.Session()
sesion.headers.update(HEADERS)

URL = "https://api.football-data.org/v4/competitions/"

r = sesion.get(f"{URL}WC/teams", params= {"season" :2026})
r.raise_for_status()

if r.status_code != 200:
    print("La API ha respondido con un error:")
    print(r.text[:500])


## EJERCICIO 2

## URL : "https://api.football-data.org/v4/competitions/" --> Devuelve datos de fútbol en formato JSON. Hay que registrarse para obtener un token
## Autenticación: el token se envía en la cabecera HTTP "X-Auth-Token"en cada petición (usamos requests.Session para no repetirla).
## 1) Usamos /WC/teams para obbtener las selecciones del mundial, cada una con su plantilla.
##    Para cada jugadore tenemos; id, name, dateOfBirth
## 2) Usamos /{codigo de la liga}/teams para obtener los clubes de las grades ligas, identificado por el 'codigo' de liga
## Usamos los parámetrso de season = 2026 para el mundila y season = 2025 para las ligas


## EJERCICIO 3

## Algunos estudios sugieren que existe relación entre el éxito deportivo y la fecha de nacimiento, 
## de manera que el primero es mayor para los nacidos en los primeros meses del año. 
## Analice la distribución de la fecha de nacimiento de todos los jugadores del Mundial 2026 y 
## muestre la información en forma de gráfico utilizando el formato que considere más adecuado. ¿Qué conclusiones puede obtener?

if r.status_code == 200:
    datos = r.json() ## convertimos la respuesta de la API a un diccionario de formato json
    rows = []
    for team in datos["teams"]:
        for p in team["squad"]:
            fila = {"id":p["id"],"seleccion": team["name"], "jugador": p["name"], "nacimiento": p["dateOfBirth"]}
            rows.append(fila)

    jugadores_nacimiento = pd.DataFrame(rows)


## limpiamos un poco el dataframe de jugadores_nacimiento

jugadores_nacimiento["nacimiento"] = pd.to_datetime(jugadores_nacimiento["nacimiento"], errors = "coerce") ## convertimos la fecha de nacimiento a tipo fecha
jugadores_nacimiento = jugadores_nacimiento.dropna(subset= ["nacimiento"]) ## eliminamos las filas que no tienen valores en nacimiento
jugadores_nacimiento = jugadores_nacimiento.drop_duplicates() 

## para analizar las fechas de nacimiento de los jugadores, vamos a añadir otra columna al df que se llame mes y de esta manera ver cuantos jugadores nacen en cada mes

patron = re.compile(r"^\d{4}-(\d{2})-\d{2}") ## mes en paréntesis para capturarlo

def mes(fecha):
    m = patron.match(str(fecha))
    if m: ## si hay match, devolvemos el mes
        return int(m.group(1))
    else:
        return None ## si no hay match devolvemos None

jugadores_nacimiento["mes"] =jugadores_nacimiento["nacimiento"].apply(mes) ## creamos una nueva columna que devuelva el mes de una fecha aplicando la funcion creada
jugadores_nacimiento = jugadores_nacimiento.dropna(subset="mes")
jugadores_nacimiento["mes"] = jugadores_nacimiento["mes"].astype(int)## lo convertimos a entero 

meses = ["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]
dias = [31,28.25,31,30,31,30,31,31,30,31,30,31]

esperado = []
for d in dias: 
    dias_esperados = ((len(jugadores_nacimiento)*d)/365.25) ## aqui creamos una lsita con el número de nacimientos esperados por mes 
    esperado.append(dias_esperados)

jugadores_por_mes = jugadores_nacimiento["mes"].value_counts().sort_index()

fig, ax = plt.subplots(figsize=(10,5))
ax.plot(meses, jugadores_por_mes, marker="o", color="#4C78A8", label="Observados")
ax.plot(meses, esperado, marker="o", color="red", linestyle="--", label="Esperados")
ax.set_title("Nacimientos por mes: observados vs esperados")
ax.set_xlabel("Mes de nacimiento")
ax.set_ylabel("Nº de jugadores")
ax.legend()

plt.show()

### ¿QUÉ CONCLUSIONES PUEDE OBTENER?
## En el gráfico observado vemos que el número de jugadores nacidos por mes es mucho más alto que el esperado para una persona normal.
## El los primeros tres meses el núemro de jugadores nacidos supera claramente las expectativas por bastante - unas 15/20 personas
## En cambio, en los ultimos cuatro meses el número de jugadores nacidos es bastante más najo que lo esperado. 
## Podemos asumir que los jugadores de futbol son jugadores buenos, con alto rendimiento (ya que estan jugando en el mundial), en comparación con la persona media.
## Es decir, podemos asumir que las fechas de nacimiento que estamos analizando pertenezen a personas con exito deportivo.
## Con esto asumido, vemos que aquellas personas con exito deportivo son, efectivamente, aquellos que cumplen en los primeros meses del año ya que hay muchos más que lo esperado que cumplen en los primeros meses.
## De la misma manera podríamos decir que aquellos que cumplen en los ultimos meses van a tenerlo más dificil para tener exito deportivo. 
## Esto tiene sentido ya que los nacido en los primeros meses del año son los mayores de su categoria y por ello tinene una ventaja física sobre los demás de su categoria
## Por esto van a avanzar más dentro de su categoria y van a tener más oportunidades. 

##  EJERCICIO 4

## Utilice los datos de las APIs mencionadas para extraer los jugadores que juegan en esas ligas y comprobar cuántos de ellos han disputado el Mundial 2026.  
## Analice cuáles son las ligas más representadas y, para cada selección, la distribución de sus jugadores entre esas ligas y cualquier otra. ¿Qué conclusiones puede obtener?

LIGAS = {"PL":"Premier League","PD": "LaLiga", "BL1": "Bundesliga","SA": "Serie A", "FL1": "Ligue 1"}

rows = []
## aquí lo que hacemos es crear un dataframe con el identificador de cad ajugadore de las ligas para luego hacer merge con el datafrmae que hemos creado antes
for codigo, nombre in LIGAS.items():
    r = sesion.get(f"{URL}{codigo}/teams", params = {"season": 2025}) ## cogemos la temporada previa al mundial
    r.raise_for_status()
    datos = r.json()
    for club in datos["teams"]:
        for p in club["squad"]: 
            row = {"id": p["id"], "club":club["name"], "liga":nombre}
            rows.append(row)

ligas = pd.DataFrame(rows).drop_duplicates("id") ## lo convertimos en tipo dataframe y eliminamos los duplicados
print(ligas)

print(ligas["liga"].value_counts())

jugadores_nacimiento = jugadores_nacimiento.merge(ligas, on="id", how="left")
jugadores_nacimiento["liga"] = jugadores_nacimiento["liga"].fillna("Otras")## para los jugadores que no vienen de las top5 ligas poner su vlaor de liga como 'Otras'
jugadores_nacimiento["Grandes_ligas"] = jugadores_nacimiento["liga"] != 'Otras' ## añadimos otra columna con un vlaor booleano que nos indica si un jugador pertence a una liga que está en la sGrandes ligas

print("Jugadores totales:", len(jugadores_nacimiento)) ## número de jugadores en el mundial
print("En las 5 grandes:", jugadores_nacimiento["Grandes_ligas"].sum()) ## núemro de jugadores que ha jugado en el mundial Y estan en una liga 'Grnade'

## Las ligas más representadas en el mundial 
ranking = jugadores_nacimiento["liga"].value_counts() ## número de jugadores por liga 

fig, ax = plt.subplots(figsize=(10, 6))
barras = ax.bar(ranking.index, ranking.values, color="red")
ax.bar_label(barras)
ax.set_title("Jugadores del Mundial 2026 por liga")
ax.set_ylabel("Nº de jugadores")
plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

## Viendo el gráfico de barras vemos qu, de las Grandes ligas, la más representada es la Premier League, 
## luego la Bundesliga, luego con casi igual representacion La Liga y Ligue1, en ultimo tenemos la Serie A.


## La distribución de los jugadores entre las top 5 ligas y Otra por selección 

selecciones = sorted(jugadores_nacimiento["seleccion"].unique())
n = len(selecciones)
columnas = len(LIGAS)
ligas = list(LIGAS.values()) +  ["Otras"]

for i in range(n): 
    nombre = selecciones[i]
    grupo = jugadores_nacimiento[jugadores_nacimiento["seleccion"]==nombre] ## usamos el dataframe reducido de solo esa seleccion
    conteo = grupo["liga"].value_counts().reindex(ligas, fill_value=0)

    plt.figure(figsize=(8, 5))
    plt.bar(ligas, conteo.values)
    plt.title(nombre)
    plt.xlabel("Liga")
    plt.ylabel("Nº de jugadores")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.show()


## El Mundial de 2026 amplió el número de selecciones; a raíz de los datos indicados debajo de los Mundiales previos
## ¿ha habido algún impacto en la distribución de los jugadores en las ligas? 
print(f"Mundial: 2026, Jugadores totales: {len(jugadores_nacimiento)}, Jugadores liga:{int(jugadores_nacimiento["Grandes_ligas"].sum())}")
## Aquí vemos que hay 1248 jugadores totales en el mundial de 2026 y 485 que son jugadores de las Grandes Ligas
## En los dos ultimos mundiales; 2022 y 2018, el porcentaje de jugadores que eran de las grandes ligas era de un 50% más o menos.
## Ahora que se han ampliado el número de selecciones y, por lo tanto, el número de jugadores el porcentaje de jugadores de grandes ligas ha bajado a un 39%
## Con esto podemos concluir que sí que ha habido un impacto en la distribución de los jugadores en las ligas ya que ha bajado un 10%

<<<<<<< HEAD
=======

# EJERCICIO 5

import time
import requests

'''
Para obtener las coordenadas de los estadios se utiliza OpenStreetMap. La API v0.6 permite consultar elementos (nodos, vías y relaciones) a partir de su identificador,
pero no ofrece una búsqueda de lugares por nombre. Como el punto de partida es un fichero Excel con nombres de estadios, se necesita un paso previo que traduzca cada 
nombre a su identificador.

Para ello usamos Nominatim, el servicio de búsqueda basado en datos de OpenStreetMap: busca el estadio por su nombre y devuelve su tipo e identificador.
Luego, la API v0.6 devuelve el elemento y los nodos que forman su geometría. La posición se calcula como el centro del rectángulo que envuelve esos nodos.

De esta forma el proceso es automático ya que si no lo utilizáramos habría que buscar cada estadio de uno en uno

'''
# Identificación del programa (la pide Nominatim) calculamos la información para un estadio concreto
cabeceras = {"User-Agent": "practica-estadios/1.0"}

# Buscamos el estadio por su nombre (Nominatim)
r = requests.get("https://nominatim.openstreetmap.org/search",
                 params={"q": "Estadio Azteca", "format": "json", "limit": 1},
                 headers=cabeceras, timeout=30)
r.raise_for_status()
estadio = r.json()[0] # tomamos el primer elemento de la lista 

# Mostramos su posición
print("Nombre:", estadio["display_name"])
print("Latitud:", estadio["lat"])
print("Longitud:", estadio["lon"])
print("Tipo:", estadio["osm_type"], "· id:", estadio["osm_id"])


# Obtenemos las coordenadas con la API v0.6
# guardamos el tipo y el numero del usuario
tipo, ident = estadio["osm_type"], estadio["osm_id"]

# su es un node (un solo punto), no añade nada. Si es un conjunto,
# añadimos /full para recibir también sus puntos
if tipo == "node":
    sufijo = ""
else:
    sufijo = "/full" 

url = f"https://api.openstreetmap.org/api/0.6/{tipo}/{ident}{sufijo}.json"
r = requests.get(url, headers=cabeceras, timeout=60)
r.raise_for_status()

# pasamos los datos a un diccionario y seleccionamos los elementos
datos = r.json()                  
elementos = datos["elements"]   

# Nos quedamos solo con los nodos
nodos = []                        
for e in elementos:              
    if e["type"] == "node":       
        nodos.append(e)           

# sacamos las latitudes 
lats = []
for n in nodos:
    lats.append(n["lat"])

# 3. sacamos las longitudes
lons = []
for n in nodos:
    lons.append(n["lon"])

print("URL:", url)
print("Latitud (API v0.6):", (min(lats) + max(lats)) / 2) # calculamos el punto medio entre la latitud más baja y la más alta, es decir, la latitud del centro del estadio
print("Longitud (API v0.6):", (min(lons) + max(lons)) / 2) # lo mismo para la longitud


# EJERCICIO 6: Excel con estadios -> latitud y longitud
import time
import pandas as pd
import requests

cabeceras = {"User-Agent": "practica-estadios/1.0"}

def pedir(url, params=None):
    """Hace una petición, comprueba errores y devuelve el JSON."""
    r = requests.get(url, params=params, headers=cabeceras, timeout=60)
    r.raise_for_status()
    time.sleep(1.1)  # pausa para respetar el límite de uso
    return r.json()

def coordenadas(nombre):
    # 1. Nominatim: del nombre al tipo e identificador
    resultados = pedir("https://nominatim.openstreetmap.org/search",
                       {"q": nombre, "format": "json", "limit": 1})
    if not resultados:
        return None, None, "NO ENCONTRADO"
    estadio = resultados[0]
    tipo, ident = estadio["osm_type"], estadio["osm_id"]

    # 2. API v0.6: nodos del elemento
    sufijo = "" if tipo == "node" else "/full"
    datos = pedir(f"https://api.openstreetmap.org/api/0.6/{tipo}/{ident}{sufijo}.json")
    nodos = [e for e in datos["elements"] if e["type"] == "node"]
    lats = [n["lat"] for n in nodos]
    lons = [n["lon"] for n in nodos]

    # 3. Centro del estadio
    lat = (min(lats) + max(lats)) / 2
    lon = (min(lons) + max(lons)) / 2
    return lat, lon, estadio["display_name"]

# Leer el Excel
df = pd.read_excel("estadios.xlsx")

latitudes, longitudes, encontrados = [], [], []
for _, fila in df.iterrows():
    lat, lon, texto = coordenadas(f"{fila['estadio']}, {fila['ciudad']}")
    print(fila["estadio"], "->", lat, lon)
    latitudes.append(lat)
    longitudes.append(lon)
    encontrados.append(texto)

# Guardar el resultado
df["lat"] = latitudes
df["lon"] = longitudes
df["resultado_osm"] = encontrados
df.to_excel("estadios_geo.xlsx", index=False)
print("Guardado en estadios_geo.xlsx")

# EJERCICIO 7: dashboard del Mundial 2026
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Mundial 2026", layout="wide")
st.title("Mundial 2026: partidos y goles por estadio")

# 1. Leer los datos
estadios = pd.read_excel("estadios_geo.xlsx")              # del ejercicio 6
partidos = pd.read_csv("partidos.csv", sep=None, engine="python")

# Admitir también el nombre FIFA de cada estadio
if "nombre_fifa" in estadios.columns:
    cambios = dict(zip(estadios["nombre_fifa"], estadios["estadio"]))
    partidos["estadio"] = partidos["estadio"].replace(cambios)

# 2. Selector de ronda
rondas = {"Todas": None, "Fase de Grupos": "GROUP_STAGE", "16avos": "LAST_32",
          "Octavos": "LAST_16", "Cuartos": "QUARTER_FINALS",
          "Semifinales": "SEMI_FINALS", "Tercer puesto": "THIRD_PLACE",
          "Final": "FINAL"}
eleccion = st.selectbox("Ronda", list(rondas))
if rondas[eleccion]:
    partidos = partidos[partidos["ronda"] == rondas[eleccion]]

# Avisar si algún partido no coincide con ningún estadio
sin_estadio = (~partidos["estadio"].isin(estadios["estadio"])).sum()
if sin_estadio:
    st.warning(f"{sin_estadio} partidos sin estadio reconocido")

# 3. Contar partidos y sumar goles por estadio
resumen = partidos.groupby("estadio").agg(
    partidos=("ronda", "size"),
    goles=("goles", "sum"),
).reset_index()
datos = resumen.merge(estadios, on="estadio").dropna(subset=["lat", "lon"])

# 4. Mapa
if datos.empty:
    st.info("No hay datos para esta ronda.")
else:
    fig = px.scatter_geo(datos, lat="lat", lon="lon",
                         size="partidos", color="goles",
                         hover_name="estadio",
                         hover_data={"partidos": True, "goles": True,
                                     "lat": False, "lon": False},
                         size_max=30, color_continuous_scale="Viridis")
    fig.update_geos(scope="north america", showcountries=True, showland=True,
                    lataxis_range=[14, 56], lonaxis_range=[-130, -60])
    fig.update_layout(height=600, margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(datos[["estadio", "ciudad", "partidos", "goles"]], hide_index=True)
>>>>>>> ae2a9a937cc1043a5e9c4edc612236a8da2f1b0e
