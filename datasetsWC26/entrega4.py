import requests
import pandas as pd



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
        print(jugadores_nacimiento)


## limpiamos un poco el dataframe de jugadores_nacimiento

jugadores_nacimiento["nacimiento"] = pd.to_datetime(jugadores_nacimiento["nacimiento"], errors = "coerce") ## convertimos la fecha de nacimiento a tipo fecha
jugadores_nacimiento = jugadores_nacimiento.dropna(subset= ["nacimiento"]) ## eliminamos las filas que no tienen valores en nacimiento
jugadores_nacimiento = jugadores_nacimiento.drop_duplicates() 

