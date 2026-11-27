"""Análisis de sensibilidad paramétrica del simulador de electroimán.

Varía g (entrehierro), R_th (resistencia térmica), V0 (tensión) y T_amb (temp. ambiente)
alrededor del escenario base (t_on=200 s, t_off=400 s, 12 ciclos) y reporta su impacto
sobre T_max_sim y F_min_ON.

Uso:
    python simulador_electroiman/sensibilidad.py
"""
from dataclasses import replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from evaluacion import evaluar_escenario
from parametros import ParametrosElectroiman
from simulacion import ConfigCiclo, simular


def correr_sensibilidad(
    p_base: ParametrosElectroiman | None = None,
    cfg: ConfigCiclo | None = None,
) -> pd.DataFrame:
    """Ejecuta el barrido univariado de sensibilidad sobre g, R_th, V0 y T_amb."""
    p_base = p_base or ParametrosElectroiman()
    cfg = cfg or ConfigCiclo(t_on=200.0, t_off=400.0, n_ciclos=12, dt=1.0)

    barridos = {
        "g [m]": ("g", np.array([0.0030, 0.0035, 0.0040, 0.0045, 0.0050])),
        "R_th [K/W]": ("R_th", np.array([0.40, 0.48, p_base.R_th, 0.65, 0.75])),
        "V0 [V]": ("V0", np.array([20.0, 22.0, 24.0, 26.0, 28.0])),
        "T_amb [°C]": ("T_amb", np.array([10.0, 15.0, 20.0, 30.0, 40.0])),
    }

    filas = []
    for etiqueta, (campo, valores) in barridos.items():
        for val in valores:
            p = replace(p_base, **{campo: float(val)})
            sim = simular(p, cfg)
            ev = evaluar_escenario(p, cfg, sim, solo_ultimo_ciclo=True)
            filas.append({
                "parametro": etiqueta,
                "campo": campo,
                "valor": float(val),
                "T_max_sim [°C]": round(ev.T_max_sim, 2),
                "F_min_ON [N]": round(ev.F_min_on, 1),
                "margen_F [N]": round(ev.F_min_on - p.F_min, 1),
                "clasificacion": ev.clasificacion,
            })

    return pd.DataFrame(filas)


def graficar_sensibilidad(
    df: pd.DataFrame,
    p_base: ParametrosElectroiman | None = None,
    ruta_salida: str | Path = "sensibilidad_electroiman.png",
):
    """Genera figura 2x2 comparando T_max_sim y F_min_ON frente a cada parámetro."""
    p_base = p_base or ParametrosElectroiman()
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
    grupos = list(df["parametro"].unique())

    for ax, nombre in zip(axes.flat, grupos):
        sub = df[df["parametro"] == nombre]
        x = sub["valor"].to_numpy()
        y_T = sub["T_max_sim [°C]"].to_numpy()
        y_F = sub["F_min_ON [N]"].to_numpy()

        ax2 = ax.twinx()
        l1 = ax.plot(x, y_T, "o-", color="tab:red", lw=1.4, label="T máx. [°C]")
        ax.axhline(p_base.T_max, color="tab:red", ls=":", lw=0.9)
        l2 = ax2.plot(x, y_F, "s-", color="tab:blue", lw=1.4, label="F mín. ON [N]")
        ax2.axhline(p_base.F_min, color="tab:blue", ls="--", lw=0.9)

        ax.set_xlabel(nombre)
        ax.set_ylabel("T máx. [°C]", color="tab:red")
        ax2.set_ylabel("F mín. ON [N]", color="tab:blue")
        ax.grid(alpha=0.3)

        lineas = l1 + l2
        etiquetas = [l.get_label() for l in lineas]
        ax.legend(lineas, etiquetas, loc="best", fontsize=8)

    fig.suptitle(
        "Análisis de sensibilidad (escenario base: t_on=200 s, t_off=400 s, D=33.3 %)",
        fontsize=11,
        fontweight="bold",
    )
    fig.tight_layout()
    fig.savefig(ruta_salida, dpi=150)
    return fig


if __name__ == "__main__":
    p0 = ParametrosElectroiman()
    df_res = correr_sensibilidad(p0)
    print(df_res.to_string(index=False))
    fig = graficar_sensibilidad(df_res, p0)
    if plt.get_backend().lower() != "agg":
        plt.show()
    else:
        plt.close(fig)
