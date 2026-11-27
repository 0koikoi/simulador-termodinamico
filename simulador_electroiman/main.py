"""Interfaz Streamlit del simulador de calentamiento Joule en electroimán."""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from evaluacion import evaluar_escenario
from parametros import ParametrosElectroiman
from simulacion import ConfigCiclo, simular


def graficar_resultados(sim: dict, p: ParametrosElectroiman):
    """Genera las 5 gráficas mínimas requeridas por la especificación."""
    fig, axes = plt.subplots(5, 1, figsize=(9, 11), sharex=True)
    t_min = sim["t"] / 60.0

    series = [
        (sim["I"], "Corriente I [A]", None, None),
        (sim["T"], "Temperatura T [°C]", p.T_max, "T_max"),
        (sim["R"], "Resistencia R [Ω]", None, None),
        (sim["B"], "Densidad de flujo B [T]", p.B_sat, "B_sat"),
        (sim["F"], "Fuerza F [N]", p.F_min, "F_min"),
    ]
    for ax, (y, ylabel, ref, ref_label) in zip(axes, series):
        ax.plot(t_min, y, lw=1.1, color="tab:blue")
        if ref is not None:
            ax.axhline(ref, color="r", ls="--", lw=0.9, label=ref_label)
            ax.legend(loc="upper right", fontsize=8)
        ax.set_ylabel(ylabel, fontsize=9)
        ax.grid(alpha=0.3)

    axes[-1].set_xlabel("Tiempo [min]")
    fig.tight_layout()
    return fig


def main():
    st.set_page_config(page_title="Simulador de Electroimán", layout="wide")
    st.title("Simulador de calentamiento Joule en electroimán de elevación")
    st.caption(
        "Modelo acoplado RL + térmico concentrado + circuito magnético "
        "(integración adaptativa LSODA con SciPy)."
    )

    if "escenarios" not in st.session_state:
        st.session_state["escenarios"] = []

    with st.sidebar:
        st.header("A. Parámetros del electroimán")
        V0 = st.number_input("Tensión V₀ [V]", value=24.0, min_value=0.1, step=1.0)
        R0 = st.number_input("Resistencia R₀ [Ω]", value=2.70, min_value=0.01, step=0.1)
        T0 = st.number_input("Temp. referencia T₀ [°C]", value=20.0, step=1.0)
        alpha = st.number_input("Coef. térmico α [1/°C]", value=0.00393, format="%.5f")
        N = st.number_input("Espiras N", value=600, min_value=1, step=10)
        estimar_L = st.checkbox("Estimar inductancia L desde reluctancia", value=True)
        L_val = None if estimar_L else st.number_input("Inductancia L [H]", value=0.53, min_value=0.001, step=0.05)
        V_diodo = st.number_input("Caída diodo descarga [V]", value=0.7, min_value=0.0, step=0.1)

        st.subheader("Térmicos y magnéticos")
        T_amb = st.number_input("Temp. ambiente T_amb [°C]", value=20.0, step=1.0)
        C_th = st.number_input("Capacidad térmica C_th [J/K]", value=947.1, min_value=1.0, step=10.0)
        R_th = st.number_input("Resistencia térmica R_th [K/W]", value=0.5556, min_value=0.01, format="%.4f")
        A = st.number_input("Área polar A [m²]", value=0.005, min_value=1e-5, format="%.4f")
        l_c = st.number_input("Longitud núcleo l_c [m]", value=0.25, min_value=0.01, step=0.01)
        g = st.number_input("Entrehierro g [m]", value=0.004, min_value=0.0, format="%.4f")
        mu_r = st.number_input("Permeabilidad relativa μᵣ", value=1000.0, min_value=1.0, step=50.0)
        B_sat = st.number_input("Saturación B_sat [T]", value=1.60, min_value=0.1, step=0.05)
        modo_sat = st.selectbox("Modelo de saturación", ["min", "tanh"])

        st.subheader("Límites operativos")
        T_max = st.number_input("Temperatura máxima T_max [°C]", value=130.0, step=5.0)
        F_min = st.number_input("Fuerza mínima F_min [N]", value=3500.0, min_value=1.0, step=100.0)

        st.header("B. Configuración del ciclo")
        t_on = st.number_input("Tiempo encendido t_on [s]", value=200.0, min_value=0.0, step=10.0)
        t_off = st.number_input("Tiempo apagado t_off [s]", value=400.0, min_value=0.0, step=10.0)
        n_ciclos = st.number_input("Número de ciclos", value=18, min_value=1, step=1)
        dt = st.number_input("Paso de muestreo Δt [s]", value=0.5, min_value=0.01, step=0.1)
        solo_ult = st.checkbox("Evaluar límites en el último ciclo", value=True)

    p = ParametrosElectroiman(
        V0=V0, R0=R0, T0=T0, alpha=alpha, N=int(N), L=L_val, V_diodo=V_diodo,
        T_amb=T_amb, C_th=C_th, R_th=R_th, mu_r=mu_r, l_c=l_c, g=g, A=A,
        B_sat=B_sat, modo_saturacion=modo_sat, T_max=T_max, F_min=F_min,
    )
    cfg = ConfigCiclo(t_on=t_on, t_off=t_off, n_ciclos=int(n_ciclos), dt=dt)

    st.info(
        f"Ciclo de trabajo calculado: **D = {cfg.duty_cycle:.2%}** | "
        f"Periodo = **{cfg.periodo:.1f} s** | "
        f"Duración total = **{cfg.t_total/60:.1f} min** | "
        f"L efectiva = **{p.inductancia_efectiva:.3f} H**"
    )

    valido, errores, _ = p.validar()
    if not valido:
        ev = evaluar_escenario(p, cfg, None, solo_ultimo_ciclo=solo_ult)
        st.error(f"Clasificación: **{ev.clasificacion}**")
        for err in errores:
            st.warning(err)
        return

    sim = simular(p, cfg)
    ev = evaluar_escenario(p, cfg, sim, solo_ultimo_ciclo=solo_ult)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Clasificación", ev.clasificacion)
    col2.metric("T máxima", f"{ev.T_max_sim:.1f} °C", f"límite {p.T_max:.0f} °C")
    col3.metric("F mínima (ON)", f"{ev.F_min_on:.0f} N", f"límite {p.F_min:.0f} N")
    col4.metric("I máxima", f"{ev.I_max_sim:.2f} A", f"B máx {ev.B_max_sim:.2f} T")

    alcance_txt = "en el último ciclo" if solo_ult else "en la simulación"
    if ev.t_incumplimiento_T is not None:
        st.warning(
            f"Incumplimiento térmico (T > T_max {alcance_txt}) desde "
            f"t = {ev.t_incumplimiento_T:.1f} s ({ev.t_incumplimiento_T / 60:.2f} min)."
        )
    if ev.t_incumplimiento_F is not None:
        st.warning(
            f"Incumplimiento de fuerza (F < F_min durante ON, {alcance_txt}) desde "
            f"t = {ev.t_incumplimiento_F:.1f} s ({ev.t_incumplimiento_F / 60:.2f} min)."
        )

    fig = graficar_resultados(sim, p)
    st.pyplot(fig)
    plt.close(fig)

    if st.button("Guardar escenario en tabla comparativa"):
        st.session_state["escenarios"].append({
            "t_on [s]": cfg.t_on,
            "t_off [s]": cfg.t_off,
            "D [%]": round(cfg.duty_cycle * 100, 1),
            "T_max [°C]": round(ev.T_max_sim, 1),
            "F_min_ON [N]": round(ev.F_min_on, 0),
            "I_max [A]": round(ev.I_max_sim, 2),
            "Clasificación": ev.clasificacion,
        })

    if st.session_state["escenarios"]:
        st.subheader("Comparación de escenarios")
        st.dataframe(pd.DataFrame(st.session_state["escenarios"]), use_container_width=True)

    with st.expander("Advertencias y supuestos del modelo"):
        for adv in ev.advertencias:
            st.write(f"- {adv}")


if __name__ == "__main__":
    main()
