"""Modelo térmico concentrado: potencia Joule y balance de energía."""
from parametros import ParametrosElectroiman
from modelo_electrico import resistencia


def potencia_joule(I, R):
    """P_J(t) = I(t)^2 * R(T(t)) >= 0."""
    return (I ** 2) * R


def dT_dt(I: float, T: float, p: ParametrosElectroiman) -> float:
    """C_th * dT/dt = I^2 * R(T) - (T - T_amb) / R_th."""
    R = float(resistencia(T, p))
    p_j = float(potencia_joule(I, R))
    q_disipada = (T - p.T_amb) / p.R_th
    return (p_j - q_disipada) / p.C_th
