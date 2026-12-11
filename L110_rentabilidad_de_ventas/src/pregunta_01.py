

from pathlib import Path

import numpy as np
import pandas as pd

RANGOS_DE_DESCUENTO = ["0%", "1%-5%", "6%-10%", "más de 10%"]


def _rango_de_descuento(descuento):
    return np.select(
        [descuento == 0, descuento <= 0.05, descuento <= 0.10],
        RANGOS_DE_DESCUENTO[:3],
        default=RANGOS_DE_DESCUENTO[3],
    )


def _resumir(grupo):
    """Métricas de rentabilidad de un conjunto de líneas de pedido."""
    perdidas = grupo["Profit"] < 0
    ventas = grupo["Sales"].sum()
    utilidad = grupo["Profit"].sum()
    return pd.Series(
        {
            "lines": len(grupo),
            "orders": grupo["Order ID"].nunique(),
            "sales": ventas,
            "profit": utilidad,
            "profit_margin": utilidad / ventas,
            "loss_lines": int(perdidas.sum()),
            "loss_line_rate": perdidas.mean(),
            "lost_profit": -grupo.loc[perdidas, "Profit"].sum(),
        }
    )


def _resumir_por(lineas, columnas):
    """Aplica _resumir a cada grupo (compatible con cualquier versión de pandas)."""
    resumenes = {clave: _resumir(grupo) for clave, grupo in lineas.groupby(columnas)}
    tabla = pd.DataFrame(resumenes).T
    tabla.index.names = columnas if isinstance(columnas, list) else [columnas]
    return tabla.infer_objects()


def _redondear(tabla):
    columnas = tabla.select_dtypes("float").columns
    tabla[columnas] = tabla[columnas].round(4)
    for columna in ("lines", "orders", "loss_lines"):
        if columna in tabla:
            tabla[columna] = tabla[columna].astype(int)
    return tabla


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

    lineas = pd.read_csv(
        "data/superstore_orders.csv.gz", sep=";", decimal=",", encoding="utf-8-sig"
    )
    lineas["discount_band"] = _rango_de_descuento(lineas["Discount"])

    resumen = _redondear(_resumir(lineas).to_frame().T)
    resumen = resumen[
        ["lines", "orders", "sales", "profit", "profit_margin", "loss_lines",
         "loss_line_rate", "lost_profit"]
    ]

    descuentos = _resumir_por(lineas, "discount_band")
    descuentos = descuentos.reindex(RANGOS_DE_DESCUENTO).rename_axis("discount_band").reset_index()
    descuentos = _redondear(descuentos)[
        ["discount_band", "lines", "sales", "profit", "profit_margin",
         "loss_line_rate", "lost_profit"]
    ]

    segmentos = _resumir_por(lineas, ["Customer Segment", "Product Category"])
    segmentos = (
        segmentos[segmentos["lines"] >= 100]
        .sort_values("lost_profit", ascending=False)
        .head(5)
        .reset_index()
    )
    segmentos = _redondear(segmentos)[
        ["Customer Segment", "Product Category", "lines", "sales", "profit",
         "profit_margin", "lost_profit"]
    ]

    Path("submission").mkdir(exist_ok=True)
    resumen.to_csv("submission/profitability_summary.csv", index=False)
    descuentos.to_csv("submission/discount_summary.csv", index=False)
    segmentos.to_csv("submission/priority_segments.csv", index=False)

    return resumen, descuentos, segmentos


if __name__ == "__main__":
    for tabla in pregunta_01():
        print(tabla, end="\n\n")
