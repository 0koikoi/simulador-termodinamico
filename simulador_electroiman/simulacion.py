"""Integración temporal del sistema acoplado eléctrico-térmico-magnético."""
from dataclasses import dataclass
from typing import Optional

import numpy as np
from scipy.integrate import solve_ivp

from modelo_electrico import dI_dt, resistencia
from modelo_magnetico import flujo_y_campo, fuerza
from modelo_termico import dT_dt, potencia_joule
from parametros import ParametrosElectroiman


@dataclass
class ConfigCiclo:
    t_on: float                 # tiempo encendido por ciclo [s]
    t_off: float                # tiempo apagado por ciclo [s]
    n_ciclos: Optional[int] = None
    t_total: Optional[float] = None
    dt: float = 0.2             # paso de muestreo de salida [s]

    def __post_init__(self):
        if self.t_on < 0 or self.t_off < 0 or (self.t_on + self.t_off) <= 0:
            raise ValueError("t_on >= 0, t_off >= 0 y t_on + t_off > 0 son obligatorios.")
        if self.dt <= 0:
            raise ValueError("dt debe ser positivo.")
        if self.n_ciclos is None and self.t_total is None:
            raise ValueError("Debe especificar n_ciclos o t_total.")
        if self.n_ciclos is not None:
            if self.n_ciclos <= 0:
                raise ValueError("n_ciclos debe ser mayor que 0.")
            self.t_total = self.n_ciclos * self.periodo
        elif self.t_total <= 0:
            raise ValueError("t_total debe ser mayor que 0.")

    @property
    def periodo(self) -> float:
        return self.t_on + self.t_off

    @property
    def duty_cycle(self) -> float:
        return self.t_on / self.periodo


def _t_eval_segmento(dur: float, dt: float) -> np.ndarray:
    n_pts = max(2, int(np.ceil(dur / dt)) + 1)
    return np.linspace(0.0, dur, n_pts)


def _integrar_tramo(
    y0: np.ndarray,
    dur: float,
    encendido: bool,
    p: ParametrosElectroiman,
    dt: float,
    rtol: float,
    atol: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Integra un tramo (ON u OFF) usando RK45 y manejando extinción en I=0 al apagar."""
    def rhs(_t, y):
        return [dI_dt(y[0], y[1], encendido, p), dT_dt(y[0], y[1], p)]

    t_eval = _t_eval_segmento(dur, dt)

    if encendido or y0[0] <= 1e-9:
        y_init = np.array([max(0.0, y0[0]), y0[1]], dtype=float)
        if not encendido:
            def rhs_cero(_t, y):
                return [0.0, dT_dt(0.0, y[1], p)]
            sol = solve_ivp(rhs_cero, (0.0, dur), y_init, method="LSODA",
                            t_eval=t_eval, rtol=rtol, atol=atol)
        else:
            sol = solve_ivp(rhs, (0.0, dur), y_init, method="LSODA",
                            t_eval=t_eval, rtol=rtol, atol=atol)
        if not sol.success:
            raise RuntimeError(f"Error en solve_ivp: {sol.message}")
        return sol.t, sol.y

    # Tramo OFF con corriente inicial > 0: detener descarga al llegar a I = 0
    def evento_cero(_t, y):
        return y[0]
    evento_cero.terminal = True
    evento_cero.direction = -1

    sol1 = solve_ivp(rhs, (0.0, dur), y0, method="LSODA", events=evento_cero,
                     rtol=rtol, atol=atol, dense_output=True)
    if not sol1.success:
        raise RuntimeError(f"Error en solve_ivp (descarga): {sol1.message}")

    if sol1.t_events[0].size == 0:
        y_eval = sol1.sol(t_eval)
        y_eval[0] = np.maximum(y_eval[0], 0.0)
        return t_eval, y_eval

    t_corte = float(sol1.t_events[0][0])
    t1_mask = t_eval <= t_corte + 1e-12
    t1 = t_eval[t1_mask]
    y1 = sol1.sol(t1) if t1.size else np.empty((2, 0))
    if y1.size:
        y1[0] = np.maximum(y1[0], 0.0)

    t2 = t_eval[~t1_mask]
    if not t2.size:
        return t1, y1

    T_corte = float(sol1.y_events[0][0][1])
    def rhs_cero(_t, y):
        return [0.0, dT_dt(0.0, y[1], p)]

    sol2 = solve_ivp(rhs_cero, (t_corte, dur), [0.0, T_corte], method="LSODA",
                     t_eval=t2, rtol=rtol, atol=atol)
    if not sol2.success:
        raise RuntimeError(f"Error en solve_ivp (enfriamiento): {sol2.message}")
    return np.concatenate([t1, sol2.t]), np.hstack([y1, sol2.y])


def simular(
    p: ParametrosElectroiman,
    cfg: ConfigCiclo,
    I0: float = 0.0,
    T0: Optional[float] = None,
    rtol: float = 1e-6,
    atol: float = 1e-8,
) -> dict:
    """Ejecuta la simulación acoplada hasta cfg.t_total."""
    valido, errores, _ = p.validar()
    if not valido:
        raise ValueError("Parámetros inválidos: " + "; ".join(errores))

    y = np.array([max(0.0, I0), p.T_amb if T0 is None else T0], dtype=float)
    t_actual = 0.0
    t_lista, I_lista, T_lista, on_lista = [], [], [], []

    while t_actual < cfg.t_total - 1e-12:
        for encendido, dur_nom in ((True, cfg.t_on), (False, cfg.t_off)):
            if t_actual >= cfg.t_total - 1e-12:
                break
            dur = min(dur_nom, cfg.t_total - t_actual)
            if dur <= 1e-12:
                continue

            t_seg, y_seg = _integrar_tramo(y, dur, encendido, p, cfg.dt, rtol, atol)
            sl = slice(1, None) if t_lista else slice(None)
            t_lista.append(t_actual + t_seg[sl])
            I_lista.append(y_seg[0, sl])
            T_lista.append(y_seg[1, sl])
            on_lista.append(np.full(t_seg[sl].shape, encendido, dtype=bool))

            y = y_seg[:, -1]
            t_actual += dur

    t = np.concatenate(t_lista)
    I = np.maximum(np.concatenate(I_lista), 0.0)
    T = np.concatenate(T_lista)
    on = np.concatenate(on_lista)

    R = resistencia(T, p)
    P_J = potencia_joule(I, R)
    Phi, B = flujo_y_campo(I, p)
    F = fuerza(B, p)

    return {
        "t": t,
        "I": I,
        "T": T,
        "R": R,
        "P_J": P_J,
        "Phi": Phi,
        "B": B,
        "F": F,
        "on": on,
    }
