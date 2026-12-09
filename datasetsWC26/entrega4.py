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


## 3) Algunos estudios sugieren que existe relación entre el éxito deportivo y la fecha de nacimiento, 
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


## 4) Utilice los datos de las APIs mencionadas para extraer los jugadores que juegan en esas ligas y comprobar cuántos de ellos han disputado el Mundial 2026.  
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