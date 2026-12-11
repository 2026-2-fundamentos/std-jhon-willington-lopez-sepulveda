

import json
import re
from pathlib import Path

import pandas as pd

COLUMNAS_REQUERIDAS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]
PATRON_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _normalizar_encabezado(nombre):
    return nombre.replace("\ufeff", "").strip().lower().replace(" ", "_")


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

    # Todo se lee como texto y sin convertir faltantes, para no modificar los valores.
    datos = pd.read_csv("data/ventas.csv.gz", dtype=str, keep_default_na=False)
    datos.columns = [_normalizar_encabezado(columna) for columna in datos.columns]

    faltantes = datos.apply(lambda columna: columna.str.strip().isin(["", "N/A"]))

    unidades = pd.to_numeric(datos["units"].where(~faltantes["units"]), errors="coerce").dropna()
    unidades_invalidas = int(((unidades <= 0) | (unidades % 1 != 0)).sum())

    emails_invalidos = int(
        (~datos["contact_email"].apply(lambda valor: bool(PATRON_EMAIL.match(valor)))).sum()
    )

    reporte = {
        "row_count": int(len(datos)),
        "column_count": int(datos.shape[1]),
        "missing_required_columns": sorted(set(COLUMNAS_REQUERIDAS) - set(datos.columns)),
        "unexpected_columns": sorted(set(datos.columns) - set(COLUMNAS_REQUERIDAS)),
        "duplicate_row_count": int(datos.duplicated().sum()),
        "duplicate_supplier_id_row_count": int(datos.duplicated("supplier_id", keep=False).sum()),
        "missing_value_count_by_column": {
            columna: int(faltantes[columna].sum()) for columna in datos.columns
        },
        "invalid_email_count": emails_invalidos,
        "invalid_unit_count": unidades_invalidas,
        "country_values": sorted(datos["country"].unique().tolist()),
    }

    Path("submission").mkdir(exist_ok=True)
    with open("submission/data_quality_report.json", "w", encoding="utf-8") as archivo:
        json.dump(reporte, archivo, indent=2, ensure_ascii=False)

    return reporte


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, ensure_ascii=False))
