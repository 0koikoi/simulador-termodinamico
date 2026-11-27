"""Modelo eléctrico: resistencia dependiente de T y dinámica RL."""
import numpy as np

from parametros import ParametrosElectroiman


def resistencia(T, p: ParametrosElectroiman):
    """R(T) = R0 * [1 + alpha * (T - T0)]."""
    return p.R0 * (1.0 + p.alpha * (T - p.T0))


def dI_dt(I: float, T: float, encendido: bool, p: ParametrosElectroiman) -> float:
    """Derivada temporal de la corriente considerando inductancia L y descarga por diodo."""
    R = float(resistencia(T, p))
    L_eff = p.inductancia_efectiva
    if encendido:
        return (p.V0 - I * R) / L_eff
    # En apagado, la corriente circula por el diodo de rueda libre hasta extinguirse en I = 0
    if I <= 0.0:
        return 0.0
    return -(I * R + p.V_diodo) / L_eff


def corriente_regimen_dc(T, p: ParametrosElectroiman):
    """Corriente estacionaria si dI/dt = 0 con bobina energizada."""
    return p.V0 / np.maximum(resistencia(T, p), 1e-12)
