from pathlib import Path

import pandas as pd

COLUMNAS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]
COLUMNAS_DE_TEXTO = ["sexo", "tipo_de_emprendimiento", "idea_negocio", "barrio", "línea_credito"]


def _limpiar_texto(serie):
    """Minúsculas, guiones y guiones bajos como espacios, y un solo espacio entre palabras."""
    return (
        serie.str.lower()
        .str.replace(r"[_-]", " ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def _unificar_fechas(serie):
    """Las fechas vienen como DD/MM/AAAA o AAAA/MM/DD; se dejan todas como AAAA-MM-DD."""
    fechas = pd.to_datetime(serie, format="%d/%m/%Y", errors="coerce")
    fechas = fechas.fillna(pd.to_datetime(serie, format="%Y/%m/%d", errors="coerce"))
    return fechas.dt.strftime("%Y-%m-%d")


def _limpiar_monto(serie):
    """'$ 4,130,000.00' -> 4130000."""
    texto = serie.astype(str).str.replace(r"[$,\s]", "", regex=True)
    return pd.to_numeric(texto, errors="coerce").round().astype("Int64")


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    # La primera columna del archivo es un índice que no pertenece a los datos.
    datos = pd.read_csv("data/solicitudes_de_credito.csv.gz", sep=";", index_col=0)
    datos = datos[COLUMNAS].copy()

    for columna in COLUMNAS_DE_TEXTO:
        datos[columna] = _limpiar_texto(datos[columna])
    datos["estrato"] = pd.to_numeric(datos["estrato"], errors="coerce").astype("Int64")
    datos["comuna_ciudadano"] = pd.to_numeric(datos["comuna_ciudadano"], errors="coerce").astype("Int64")
    datos["fecha_de_beneficio"] = _unificar_fechas(datos["fecha_de_beneficio"])
    datos["monto_del_credito"] = _limpiar_monto(datos["monto_del_credito"])

    # Se eliminan registros incompletos, salvo los faltantes originales de comuna_ciudadano.
    datos = datos.dropna(subset=[columna for columna in COLUMNAS if columna != "comuna_ciudadano"])
    # Los duplicados se buscan después de unificar formatos, cuando ya son idénticos.
    datos = datos.drop_duplicates()

    Path("submission").mkdir(exist_ok=True)
    datos.to_csv("submission/solicitudes_de_credito.csv", sep=";", index=False)


if __name__ == "__main__":
    pregunta_01()
