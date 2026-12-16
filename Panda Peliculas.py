import unicodedata
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

CARPETA = Path(__file__).resolve().parent
ARCHIVO_ENTRADA = CARPETA / "peliculas.csv"
ARCHIVO_SALIDA = CARPETA / "peliculas_resultado.csv"
ANIO_CLASICA = 1995


def normalizar(nombre):
    nombre = unicodedata.normalize("NFKD", str(nombre))
    nombre = "".join(c for c in nombre if not unicodedata.combining(c))
    return nombre.strip().lower()


df = pd.read_csv(ARCHIVO_ENTRADA)
df.columns = [normalizar(c) for c in df.columns]

col_anio = next((c for c in ("ano", "anio", "year") if c in df.columns), None)
if col_anio is None:
    raise ValueError("No se encontró la columna del año de estreno.")

df["calificacion"] = pd.to_numeric(df["calificacion"], errors="coerce")
df[col_anio] = pd.to_numeric(df[col_anio], errors="coerce")
df = df.dropna(subset=["titulo", "genero", "calificacion", col_anio])

resultado = df[["titulo", "genero", "calificacion"]].copy()
resultado["clasica"] = df[col_anio] < ANIO_CLASICA
resultado["apreciacion"] = pd.cut(
    resultado["calificacion"],
    bins=[0.0, 3.0, 5.0, 7.0, 8.5, float("inf")],
    labels=["Pésima", "Mala", "Regular", "Buena", "Excelente"],
    include_lowest=True,
)

resultado = resultado.rename(
    columns={
        "titulo": "título",
        "genero": "género",
        "calificacion": "calificación",
        "clasica": "clásica",
        "apreciacion": "Apreciación",
    }
)

resultado.to_csv(ARCHIVO_SALIDA, index=False, encoding="utf-8-sig")
print(f"Archivo generado: {ARCHIVO_SALIDA}")
print(resultado.head())

promedio = (
    resultado.groupby("género")["calificación"].mean().sort_values(ascending=False)
)
ax = promedio.plot(kind="bar", color="steelblue", figsize=(10, 6))
ax.set_title("Promedio de calificación por género")
ax.set_xlabel("Género")
ax.set_ylabel("Calificación promedio")
ax.set_ylim(0, 10)
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(CARPETA / "generosCalificaciones.png", dpi=150)
plt.close()

cantidad = resultado["género"].value_counts()
ax = cantidad.plot(kind="bar", color="darkorange", figsize=(10, 6))
ax.set_title("Cantidad de películas por género")
ax.set_xlabel("Género")
ax.set_ylabel("Cantidad de películas")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(CARPETA / "generosCantidad.png", dpi=150)
plt.close()

print("Gráficas generadas: generosCalificaciones.png, generosCantidad.png")