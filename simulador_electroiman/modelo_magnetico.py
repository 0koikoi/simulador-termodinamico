"""Modelo magnético: circuito magnético con reluctancia, saturación y fuerza."""
import numpy as np

from parametros import MU0, ParametrosElectroiman


def flujo_y_campo(I, p: ParametrosElectroiman):
    """Calcula (Phi [Wb], B [T]) a partir de la corriente I."""
    I_pos = np.maximum(I, 0.0)
    B_lin = (p.N * I_pos) / (p.reluctancia_total * p.A)
    if p.modo_saturacion == "tanh":
        B = p.B_sat * np.tanh(B_lin / p.B_sat)
    else:
        B = np.minimum(B_lin, p.B_sat)
    Phi = B * p.A
    return Phi, B


def fuerza(B, p: ParametrosElectroiman):
    """Fuerza aproximada en el entrehierro: F = B^2 * A / (2 * mu0)."""
    return (B ** 2) * p.A / (2.0 * MU0)
