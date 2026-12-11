import csv
import gzip


def _leer_registros():
    """Lee data/data.csv.gz (separado por tabuladores y sin encabezado)."""
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8", newline="") as archivo:
        return [fila for fila in csv.reader(archivo, delimiter="\t") if fila]


def _pares(texto):
    """Convierte 'aaa:1,bbb:2' en [('aaa', 1), ('bbb', 2)]."""
    pares = []
    for elemento in texto.split(","):
        clave, valor = elemento.split(":")
        pares.append((clave, int(valor)))
    return pares


def pregunta_12():
    """
    Para cada letra de la primera columna (`letter`), sume todos los valores
    numéricos de los pares `clave:valor` de la quinta columna (`metrics`).
    Retorne un diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"A": 177, "B": 187, "C": 114, ...}
    """

    sumas = {}
    for fila in _leer_registros():
        total = sum(valor for _, valor in _pares(fila[4]))
        sumas[fila[0]] = sumas.get(fila[0], 0) + total
    return dict(sorted(sumas.items()))


if __name__ == "__main__":
    print(pregunta_12())
