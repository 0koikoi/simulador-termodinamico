"""Parámetros físicos, geométricos, límites operativos y validación."""
from dataclasses import dataclass
from typing import Optional

import numpy as np

MU0 = 4.0e-7 * np.pi


@dataclass
class ParametrosElectroiman:
    # Alimentación y bobinado (base calibrada de PROYECTO.md: AWG 16, 600 espiras)
    V0: float = 24.0            # tensión de alimentación [V]
    R0: float = 2.70            # resistencia de referencia a T0 [ohm]
    T0: float = 20.0            # temperatura de referencia [°C]
    alpha: float = 0.00393      # coeficiente térmico del cobre [1/°C]
    N: int = 600                # número de espiras [-]
    L: Optional[float] = None   # inductancia [H]; si es None se estima como N² / R_m
    V_diodo: float = 0.7        # caída del diodo de rueda libre en apagado [V]

    # Modelo térmico concentrado (m=2.46 kg, cp=385 J/(kg·°C), h=15, As=0.12 m²)
    T_amb: float = 20.0         # temperatura ambiente [°C]
    C_th: float = 947.1         # capacidad térmica equivalente [J/K]
    R_th: float = 1.0 / 1.8     # resistencia térmica equivalente [K/W] (1 / (h·As))

    # Circuito magnético
    mu_r: float = 1000.0        # permeabilidad relativa del núcleo [-]
    l_c: float = 0.25           # longitud media del camino magnético [m]
    g: float = 0.004            # entrehierro efectivo total [m]
    A: float = 0.005            # área polar efectiva [m²]
    B_sat: float = 1.60         # densidad de flujo de saturación [T]
    modo_saturacion: str = "min"  # "min" o "tanh"

    # Límites operativos
    T_max: float = 130.0        # temperatura máxima permitida (aislamiento clase B) [°C]
    F_min: float = 3500.0       # fuerza mínima requerida [N]

    @property
    def reluctancia_total(self) -> float:
        r_nucleo = self.l_c / (MU0 * self.mu_r * self.A)
        r_aire = self.g / (MU0 * self.A)
        return r_nucleo + r_aire

    @property
    def inductancia_efectiva(self) -> float:
        if self.L is not None:
            return self.L
        return (self.N ** 2) / self.reluctancia_total

    @property
    def tau_termica(self) -> float:
        return self.C_th * self.R_th

    def validar(self) -> tuple[bool, list[str], list[str]]:
        """Valida los parámetros físicos y devuelve (valido, errores, advertencias)."""
        errores: list[str] = []
        advertencias: list[str] = []

        positivos = {
            "V0": self.V0,
            "R0": self.R0,
            "N": self.N,
            "C_th": self.C_th,
            "R_th": self.R_th,
            "mu_r": self.mu_r,
            "l_c": self.l_c,
            "A": self.A,
            "B_sat": self.B_sat,
            "F_min": self.F_min,
        }
        for nombre, valor in positivos.items():
            if valor is None or not np.isfinite(valor) or valor <= 0:
                errores.append(f"{nombre} debe ser finito y mayor que 0.")

        if self.g is None or not np.isfinite(self.g) or self.g < 0:
            errores.append("g (entrehierro) debe ser mayor o igual que 0.")
        if self.L is not None and (not np.isfinite(self.L) or self.L <= 0):
            errores.append("L (inductancia) debe ser mayor que 0.")
        if self.V_diodo < 0:
            errores.append("V_diodo no puede ser negativo.")
        if self.alpha < 0:
            errores.append("alpha no puede ser negativo.")
        if self.T_max <= self.T_amb:
            errores.append("T_max debe ser mayor que T_amb.")
        if self.modo_saturacion not in ("min", "tanh"):
            errores.append("modo_saturacion debe ser 'min' o 'tanh'.")

        if self.L is None:
            advertencias.append(
                f"Inductancia L estimada automáticamente desde la reluctancia: "
                f"{self.inductancia_efectiva:.3f} H."
            )
        advertencias.append(
            "Modelo térmico concentrado (un solo nodo): no representa gradientes internos."
        )
        advertencias.append(
            "Modelo magnético simplificado: sin flujo de dispersión, efecto de borde ni histéresis."
        )
        return (len(errores) == 0), errores, advertencias
