import re

import pandas as pd


def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """

    with open("data/clusters_report.txt", encoding="utf-8") as archivo:
        lineas = archivo.read().splitlines()

    # El encabezado ocupa varias líneas y termina en la línea de guiones.
    inicio = next(i for i, linea in enumerate(lineas) if linea.strip().startswith("---")) + 1

    # Una línea que empieza con "número  cantidad  porcentaje %" abre un clúster nuevo;
    # las líneas indentadas que siguen continúan su lista de palabras clave.
    inicio_de_cluster = re.compile(r"^\s*(\d+)\s+(\d+)\s+([\d.,]+)\s*%\s*(.*)$")
    clusters = []
    for linea in lineas[inicio:]:
        coincidencia = inicio_de_cluster.match(linea)
        if coincidencia:
            numero, cantidad, porcentaje, texto = coincidencia.groups()
            clusters.append(
                {
                    "cluster": int(numero),
                    "cantidad_de_palabras_clave": int(cantidad),
                    "porcentaje_de_palabras_clave": float(porcentaje.replace(",", ".")),
                    "lineas": [texto],
                }
            )
        elif linea.strip() and clusters:
            clusters[-1]["lineas"].append(linea.strip())

    for cluster in clusters:
        texto = re.sub(r"\s+", " ", " ".join(cluster.pop("lineas"))).strip()
        texto = texto.rstrip(".")
        palabras = [palabra.strip() for palabra in texto.split(",") if palabra.strip()]
        cluster["principales_palabras_clave"] = ", ".join(palabras)

    return pd.DataFrame(
        clusters,
        columns=[
            "cluster",
            "cantidad_de_palabras_clave",
            "porcentaje_de_palabras_clave",
            "principales_palabras_clave",
        ],
    )


if __name__ == "__main__":
    print(pregunta_01())
