"""Pruebas unitarias y de validación física para la arquitectura modular."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "simulador_electroiman"))

import numpy as np

from evaluacion import evaluar_escenario
from modelo_electrico import resistencia
from modelo_magnetico import flujo_y_campo, fuerza
from parametros import ParametrosElectroiman
from sensibilidad import correr_sensibilidad
from simulacion import ConfigCiclo, simular


class TestSimuladorModular(unittest.TestCase):
    def test_validacion_parametros_indeterminado(self):
        p = ParametrosElectroiman(V0=-5.0)
        valido, errores, _ = p.validar()
        self.assertFalse(valido)
        self.assertTrue(len(errores) > 0)
        cfg = ConfigCiclo(t_on=10.0, t_off=10.0, n_ciclos=1, dt=0.5)
        ev = evaluar_escenario(p, cfg, None)
        self.assertEqual(ev.clasificacion, "Indeterminado")

    def test_transitorio_rl_encendido(self):
        """Con alpha=0 y sin calentamiento relevante, I(t) sigue V0/R0*(1 - exp(-t*R0/L))."""
        p = ParametrosElectroiman(alpha=0.0, L=0.5)
        cfg = ConfigCiclo(t_on=2.0, t_off=0.0, n_ciclos=1, dt=0.05)
        sim = simular(p, cfg, rtol=1e-7, atol=1e-9)
        tau_rl = p.L / p.R0
        I_teorica = (p.V0 / p.R0) * (1.0 - np.exp(-sim["t"] / tau_rl))
        self.assertTrue(np.allclose(sim["I"], I_teorica, atol=1e-3))

    def test_descarga_apagado_no_negativa_y_potencia_positiva(self):
        p = ParametrosElectroiman()
        cfg = ConfigCiclo(t_on=2.0, t_off=3.0, n_ciclos=1, dt=0.05)
        sim = simular(p, cfg)
        self.assertTrue(np.all(sim["I"] >= 0.0))
        self.assertTrue(np.all(sim["P_J"] >= 0.0))
        # Al final de 3 s de apagado (tau_rl ~ 0.2 s), la corriente debe haberse extinguido
        self.assertAlmostEqual(sim["I"][-1], 0.0, places=5)

    def test_modelo_termico_caso_lineal_analitico(self):
        """Sin inductancia pequeña (L=1e-3) y alpha=0, T(t) sigue la exponencial térmica."""
        p = ParametrosElectroiman(alpha=0.0, L=1e-3)
        cfg = ConfigCiclo(t_on=1000.0, t_off=0.0, n_ciclos=1, dt=5.0)
        sim = simular(p, cfg, rtol=1e-6, atol=1e-8)
        I_ss = p.V0 / p.R0
        delta_T = (I_ss ** 2 * p.R0) * p.R_th
        T_analitica = p.T_amb + delta_T * (1.0 - np.exp(-sim["t"][-1] / p.tau_termica))
        self.assertAlmostEqual(sim["T"][-1], T_analitica, delta=0.2)

    def test_convergencia_paso_temporal(self):
        p = ParametrosElectroiman()
        cfg1 = ConfigCiclo(t_on=200.0, t_off=400.0, n_ciclos=3, dt=1.0)
        cfg2 = ConfigCiclo(t_on=200.0, t_off=400.0, n_ciclos=3, dt=0.2)
        s1 = simular(p, cfg1)
        s2 = simular(p, cfg2)
        self.assertAlmostEqual(s1["T"][-1], s2["T"][-1], delta=0.05)

    def test_evaluacion_ciclo_admisible_vs_continuo(self):
        p = ParametrosElectroiman()
        # Continuo 1 h debe ser No admisible por caída de fuerza (F < 3500 N)
        cfg_cont = ConfigCiclo(t_on=3600.0, t_off=0.0, n_ciclos=1, dt=1.0)
        sim_cont = simular(p, cfg_cont)
        ev_cont = evaluar_escenario(p, cfg_cont, sim_cont, solo_ultimo_ciclo=True)
        self.assertEqual(ev_cont.clasificacion, "No admisible")
        self.assertIsNotNone(ev_cont.t_incumplimiento_F)

        # Ciclo 200 s ON / 400 s OFF (D=33.3%) durante 2 h debe ser Admisible
        cfg_ok = ConfigCiclo(t_on=200.0, t_off=400.0, n_ciclos=12, dt=1.0)
        sim_ok = simular(p, cfg_ok)
        ev_ok = evaluar_escenario(p, cfg_ok, sim_ok, solo_ultimo_ciclo=True)
        self.assertEqual(ev_ok.clasificacion, "Admisible según el modelo")

    def test_resistencia_y_magnetico_basicos(self):
        p = ParametrosElectroiman()
        self.assertAlmostEqual(resistencia(p.T0, p), p.R0)
        I0 = p.V0 / p.R0
        _, B = flujo_y_campo(I0, p)
        F = fuerza(B, p)
        self.assertAlmostEqual(B, 1.58, delta=0.02)
        self.assertAlmostEqual(F, 4947.0, delta=10.0)

    def test_temperatura_sube_con_generacion_y_baja_al_disipar(self):
        """Punto 4 de validación: T sube cuando P_J > Q_disipada y baja al contrario."""
        p = ParametrosElectroiman()
        # Encendido desde T_amb: P_J > 0, Q_disipada = 0 -> T debe subir
        sim_cal = simular(p, ConfigCiclo(t_on=30.0, t_off=0.0, n_ciclos=1, dt=1.0))
        self.assertGreater(sim_cal["T"][-1], sim_cal["T"][0])

        # Apagado desde T0 = 90 °C > T_amb: P_J = 0, Q_disipada > 0 -> T debe bajar
        sim_enf = simular(p, ConfigCiclo(t_on=0.0, t_off=60.0, n_ciclos=1, dt=1.0), T0=90.0)
        self.assertLess(sim_enf["T"][-1], sim_enf["T"][0])
        self.assertTrue(np.all(np.diff(sim_enf["T"]) <= 0.0))

    def test_sensibilidad_monotona_g_y_Rth(self):
        """Punto 6 de validación: mayor entrehierro reduce F; mayor R_th eleva T."""
        df = correr_sensibilidad(
            cfg=ConfigCiclo(t_on=200.0, t_off=400.0, n_ciclos=6, dt=2.0)
        )
        sub_g = df[df["campo"] == "g"]
        self.assertTrue(np.all(np.diff(sub_g["F_min_ON [N]"].to_numpy()) < 0.0))

        sub_rth = df[df["campo"] == "R_th"]
        self.assertTrue(np.all(np.diff(sub_rth["T_max_sim [°C]"].to_numpy()) > 0.0))


if __name__ == "__main__":
    unittest.main()
