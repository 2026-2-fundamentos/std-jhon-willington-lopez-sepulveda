from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # sin ventana: solo se guarda el archivo

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

# Escala secuencial de un solo tono (azul claro = baja retención, azul oscuro = alta).
AZULES = LinearSegmentedColormap.from_list(
    "azules", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
)


def _guardar_mapa_de_calor(retencion, ruta):
    """Mapa de calor cohorte x período; los períodos aún no observables quedan vacíos."""
    matriz = retencion.pivot(index="cohort_month", columns="period_index", values="retention_rate")
    valores = np.ma.masked_invalid(matriz.to_numpy(dtype=float))

    figura, ejes = plt.subplots(figsize=(9, 5.5))
    imagen = ejes.imshow(valores, cmap=AZULES, vmin=0, vmax=1, aspect="auto")

    for fila in range(matriz.shape[0]):
        for columna in range(matriz.shape[1]):
            valor = matriz.iat[fila, columna]
            if pd.notna(valor):
                color = "white" if valor >= 0.5 else "#191919"
                ejes.text(columna, fila, f"{valor:.0%}", ha="center", va="center",
                          fontsize=9, color=color)

    ejes.set_xticks(range(matriz.shape[1]), [str(p) for p in matriz.columns])
    ejes.set_yticks(range(matriz.shape[0]), matriz.index.tolist())
    ejes.set_xlabel("Meses desde la primera compra (period_index)", color="#666666")
    ejes.set_ylabel("Cohorte (mes de la primera compra)", color="#666666")
    ejes.set_title("Retención de clientes por cohorte", color="#191919", loc="left")
    ejes.tick_params(colors="#666666", length=0)
    for borde in ejes.spines.values():
        borde.set_visible(False)
    barra = figura.colorbar(imagen, ax=ejes, format=lambda x, _: f"{x:.0%}")
    barra.outline.set_visible(False)
    barra.ax.tick_params(colors="#666666", length=0)

    figura.tight_layout()
    figura.savefig(ruta, dpi=150)
    plt.close(figura)




def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

    ordenes = pd.read_csv("data/sales.csv.gz", parse_dates=["OrderDate"])
    ordenes["order_month"] = ordenes["OrderDate"].dt.to_period("M")
    ordenes["cohort"] = ordenes.groupby("CustomerID")["order_month"].transform("min")

    # Meses transcurridos entre el mes de la orden y el de la primera compra.
    ordenes["period_index"] = (
        (ordenes["order_month"].dt.year - ordenes["cohort"].dt.year) * 12
        + (ordenes["order_month"].dt.month - ordenes["cohort"].dt.month)
    )

    retencion = (
        ordenes.groupby(["cohort", "period_index"])["CustomerID"]
        .nunique()
        .rename("active_customers")
        .reset_index()
        .sort_values(["cohort", "period_index"])
    )
    tamano = retencion[retencion["period_index"] == 0].set_index("cohort")["active_customers"]
    retencion["cohort_size"] = retencion["cohort"].map(tamano)
    retencion["retention_rate"] = retencion["active_customers"] / retencion["cohort_size"]
    retencion["cohort_month"] = retencion["cohort"].astype(str)
    retencion = retencion[
        ["cohort_month", "period_index", "active_customers", "cohort_size", "retention_rate"]
    ].reset_index(drop=True)

    Path("submission").mkdir(exist_ok=True)
    retencion.to_csv("submission/cohort_retention.csv", index=False)
    _guardar_mapa_de_calor(retencion, "submission/cohort_retention_heatmap.png")

    return retencion


if __name__ == "__main__":
    print(build_cohort_analysis())
