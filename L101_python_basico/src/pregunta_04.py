import csv
import gzip


def _leer_registros():
    """Lee data/data.csv.gz (separado por tabuladores y sin encabezado)."""
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8", newline="") as archivo:
        return [fila for fila in csv.reader(archivo, delimiter="\t") if fila]


def pregunta_04():
    """
    Cuente cuántos registros hay en cada mes, usando la fecha de la tercera
    columna (`date`). Represente el mes como un texto de dos dígitos y retorne
    una lista de tuplas `(mes, cantidad)` ordenada por el mes.

    Ejemplo del formato de la respuesta:

        [("01", 3), ("02", 4), ("03", 2), ...]
    """

    conteo = {}
    for fila in _leer_registros():
        mes = fila[2].split("-")[1]
        conteo[mes] = conteo.get(mes, 0) + 1
    return sorted(conteo.items())


if __name__ == "__main__":
    print(pregunta_04())
