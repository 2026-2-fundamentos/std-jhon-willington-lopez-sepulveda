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


def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
    """

    valores = {}
    for fila in _leer_registros():
        for clave, valor in _pares(fila[4]):
            valores.setdefault(clave, []).append(valor)
    return [(clave, min(lista), max(lista)) for clave, lista in sorted(valores.items())]


if __name__ == "__main__":
    print(pregunta_06())
