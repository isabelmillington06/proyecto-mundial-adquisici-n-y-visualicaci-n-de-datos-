import requests
import pandas as pd
import matplotlib.pyplot as plt
import re


HEADERS = {"X-Auth-Token": "d703e9275efc44d29f438b56fd38bd74"} 
sesion = requests.Session()
sesion.headers.update(HEADERS)

URL = "https://api.football-data.org/v4/competitions/WC/teams"

r = sesion.get(URL, params= {"season" :2026})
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
            fila = {"seleccion": team["name"], "jugador": p["name"], "nacimiento": p["dateOfBirth"]}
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


## 4) 