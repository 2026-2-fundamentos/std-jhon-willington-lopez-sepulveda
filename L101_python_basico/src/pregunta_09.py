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


def pregunta_09():
    """
    Cuente cuántas veces aparece cada clave en la quinta columna (`metrics`)
    de todo el archivo. Retorne un diccionario `{clave: cantidad}` con las
    claves en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"aaa": 13, "bbb": 16, "ccc": 23, ...}
    """

    conteo = {}
    for fila in _leer_registros():
        for clave, _ in _pares(fila[4]):
            conteo[clave] = conteo.get(clave, 0) + 1
    return dict(sorted(conteo.items()))


if __name__ == "__main__":
    print(pregunta_09())
