
from pathlib import Path

import numpy as np
import pandas as pd

PLAZO_EN_DIAS_HABILES = 15
DIAS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
ARCHIVOS = {
    "letter": "data/historical_requests_letter.csv.gz",
    "web": "data/historical_requests_web.csv.gz",
}


def _leer_solicitudes():
    """Une los dos canales; las filas idénticas se eliminan dentro de cada canal."""
    canales = []
    for canal, archivo in ARCHIVOS.items():
        datos = pd.read_csv(archivo).drop_duplicates()
        datos.insert(0, "channel", canal)
        canales.append(datos)
    solicitudes = pd.concat(canales, ignore_index=True)
    solicitudes["in_date"] = pd.to_datetime(solicitudes["in_date"])
    solicitudes["out_date"] = pd.to_datetime(solicitudes["out_date"])
    return solicitudes


def _dias_de_respuesta(solicitudes):
    """Días calendario y días hábiles (lunes a viernes después de la entrada, hasta la respuesta)."""
    respondida = solicitudes["out_date"].notna()
    entrada = solicitudes.loc[respondida, "in_date"].to_numpy(dtype="datetime64[D]")
    salida = solicitudes.loc[respondida, "out_date"].to_numpy(dtype="datetime64[D]")

    solicitudes["answered"] = respondida
    solicitudes["calendar_days"] = (solicitudes["out_date"] - solicitudes["in_date"]).dt.days
    solicitudes["business_days"] = np.nan
    # busday_count cuenta el intervalo [inicio, fin): se corre un día para que sea (entrada, salida].
    solicitudes.loc[respondida, "business_days"] = np.busday_count(entrada + 1, salida + 1)
    solicitudes["on_time"] = respondida & (solicitudes["business_days"] <= PLAZO_EN_DIAS_HABILES)
    return solicitudes




def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

    solicitudes = _dias_de_respuesta(_leer_solicitudes())
    solicitudes["year"] = solicitudes["in_date"].dt.year

    canales = (
        solicitudes.groupby("channel")
        .agg(
            requests=("answered", "size"),
            answered=("answered", "sum"),
            median_business_days=("business_days", "median"),
            on_time_rate=("on_time", "mean"),
        )
        .reset_index()
    )
    canales["pending"] = canales["requests"] - canales["answered"]
    canales = canales[
        ["channel", "requests", "answered", "pending", "median_business_days", "on_time_rate"]
    ]

    anual = (
        solicitudes.groupby(["year", "channel"])
        .agg(
            requests=("answered", "size"),
            answered=("answered", "sum"),
            on_time_rate=("on_time", "mean"),
        )
        .reset_index()
    )
    anual["pending"] = anual["requests"] - anual["answered"]
    anual = anual[["year", "channel", "requests", "pending", "on_time_rate"]]

    dias = (
        solicitudes.groupby("day_name")
        .agg(
            requests=("answered", "size"),
            median_calendar_days=("calendar_days", "median"),
            median_business_days=("business_days", "median"),
        )
        .reindex(DIAS)
        .rename_axis("day_name")
        .reset_index()
    )

    Path("submission").mkdir(exist_ok=True)
    canales.to_csv("submission/channel_summary.csv", index=False)
    anual.to_csv("submission/yearly_summary.csv", index=False)
    dias.to_csv("submission/entry_day_summary.csv", index=False)

    return canales, anual, dias


if __name__ == "__main__":
    for tabla in pregunta_01():
        print(tabla, end="\n\n")
