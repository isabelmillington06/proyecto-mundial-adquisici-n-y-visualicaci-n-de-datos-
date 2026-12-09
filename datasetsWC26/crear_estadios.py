from pathlib import Path
import pandas as pd

CARPETA = Path(__file__).parent

partidos = pd.read_excel(CARPETA / "partidosWC26.xlsx")
estadios = partidos[["estadio", "ciudad_partido"]].drop_duplicates("estadio")
estadios = estadios.rename(columns={"ciudad_partido": "ciudad"})
estadios["nombre_fifa"] = estadios["estadio"]  # el dashboard usa esta columna
estadios.to_excel(CARPETA / "estadios.xlsx", index=False)
print(estadios)