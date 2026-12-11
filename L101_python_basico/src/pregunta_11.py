import csv
import gzip


def _leer_registros():
    """Lee data/data.csv.gz (separado por tabuladores y sin encabezado)."""
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8", newline="") as archivo:
        return [fila for fila in csv.reader(archivo, delimiter="\t") if fila]


def pregunta_11():
    """
    La cuarta columna (`codes`) contiene letras minúsculas separadas por
    comas. Para cada una de esas letras, sume los valores de la segunda
    columna (`value`) de los registros en los que aparece. Retorne un
    diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"a": 122, "b": 49, "c": 91, ...}
    """

    sumas = {}
    for fila in _leer_registros():
        for codigo in fila[3].split(","):
            sumas[codigo] = sumas.get(codigo, 0) + int(fila[1])
    return dict(sorted(sumas.items()))


if __name__ == "__main__":
    print(pregunta_11())
