"""Evaluación de admisibilidad según límites térmicos y de fuerza."""
from dataclasses import dataclass
from typing import Optional

import numpy as np

from parametros import ParametrosElectroiman
from simulacion import ConfigCiclo


@dataclass
class ResultadoEvaluacion:
    clasificacion: str          # "Admisible según el modelo" | "No admisible" | "Indeterminado"
    duty_cycle: float
    T_max_sim: Optional[float]
    F_min_on: Optional[float]
    I_max_sim: Optional[float]
    B_max_sim: Optional[float]
    t_incumplimiento_T: Optional[float]
    t_incumplimiento_F: Optional[float]
    advertencias: list[str]


def evaluar_escenario(
    p: ParametrosElectroiman,
    cfg: ConfigCiclo,
    sim: Optional[dict],
    solo_ultimo_ciclo: bool = True,
) -> ResultadoEvaluacion:
    """Evalúa T(t) <= T_max y F(t) >= F_min en el intervalo relevante."""
    valido, errores, advertencias = p.validar()
    if not valido or sim is None or len(sim["t"]) == 0:
        return ResultadoEvaluacion(
            clasificacion="Indeterminado",
            duty_cycle=cfg.duty_cycle,
            T_max_sim=None,
            F_min_on=None,
            I_max_sim=None,
            B_max_sim=None,
            t_incumplimiento_T=None,
            t_incumplimiento_F=None,
            advertencias=errores + advertencias,
        )

    t = sim["t"]
    if solo_ultimo_ciclo and t[-1] > cfg.periodo:
        mask = t >= (t[-1] - cfg.periodo - 1e-9)
    else:
        mask = np.ones_like(t, dtype=bool)

    t_int = t[mask]
    T_int = sim["T"][mask]
    I_int = sim["I"][mask]
    B_int = sim["B"][mask]
    F_int = sim["F"][mask]
    on_int = sim["on"][mask]

    T_max_sim = float(T_int.max())
    I_max_sim = float(I_int.max())
    B_max_sim = float(B_int.max())

    idx_T = np.flatnonzero(T_int > p.T_max)
    t_inc_T = float(t_int[idx_T[0]]) if idx_T.size else None

    # Excluye el transitorio eléctrico RL inicial de cada pulso ON (5 * L / R0)
    tau_rl = p.inductancia_efectiva / max(p.R0, 1e-9)
    margen_rl = min(5.0 * tau_rl, 0.5 * cfg.t_on) if cfg.t_on > 0 else 0.0
    t_en_ciclo = np.mod(t_int, cfg.periodo)
    mask_fuerza = on_int & (t_en_ciclo >= margen_rl - 1e-9)
    if not np.any(mask_fuerza):
        mask_fuerza = on_int

    if np.any(mask_fuerza):
        F_eval = F_int[mask_fuerza]
        t_eval_f = t_int[mask_fuerza]
        F_min_on = float(F_eval.min())
        idx_F = np.flatnonzero(F_eval < p.F_min)
        t_inc_F = float(t_eval_f[idx_F[0]]) if idx_F.size else None
        cumple_F = F_min_on >= p.F_min
    else:
        F_min_on = 0.0
        t_inc_F = float(t_int[0])
        cumple_F = False

    cumple_T = T_max_sim <= p.T_max
    clasificacion = (
        "Admisible según el modelo" if (cumple_T and cumple_F) else "No admisible"
    )

    return ResultadoEvaluacion(
        clasificacion=clasificacion,
        duty_cycle=cfg.duty_cycle,
        T_max_sim=T_max_sim,
        F_min_on=F_min_on,
        I_max_sim=I_max_sim,
        B_max_sim=B_max_sim,
        t_incumplimiento_T=t_inc_T,
        t_incumplimiento_F=t_inc_F,
        advertencias=advertencias,
    )
