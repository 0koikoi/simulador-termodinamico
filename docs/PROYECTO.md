# Descripción del proyecto

**Efecto del calentamiento Joule en la evolución temporal de la corriente, el flujo magnético y la fuerza de un electroimán de elevación: un enfoque de simulación computacional**

Curso de Electromagnetismo · Universidad Tecnológica del Perú (UTP)

Este documento resume la especificación técnica del simulador alineada con [`Guia_completa_simulador_electroiman.md`](Guia_completa_simulador_electroiman.md) y con la implementación modular en `simulador_electroiman/`.

---

## 1. Problema

Un electroimán de elevación permanece energizado durante periodos largos para sostener cargas ferrosas. Si se alimenta a **tensión constante**, la corriente depende de la resistencia de la bobina, y esa resistencia **sube con la temperatura** por el propio calentamiento (efecto Joule). Se forma así un lazo de realimentación:

```text
más corriente → más calor (I²R) → más temperatura → más resistencia
      ↑                                                      │
      └── menos corriente → menos B → menos fuerza ←─────────┘
```

**Pregunta de investigación:** ¿cómo influye el calentamiento Joule de las bobinas de un electroimán de elevación alimentado a tensión constante en la evolución temporal de su corriente, densidad de flujo magnético y fuerza de elevación, y qué combinación de tiempos de encendido y apagado (`t_on`, `t_off`) permite mantener esas variables dentro de límites operativos?

**Hipótesis:** el calentamiento Joule aumenta la resistencia de la bobina, modifica la corriente a tensión constante y, con ello, el campo y la fuerza. Existe un régimen cíclico (`t_on`, `t_off`) que limita la acumulación térmica y mantiene la capacidad de elevación dentro de los límites establecidos.

## 2. Objetivos

| Código      | Objetivo                                                                                                                                         | Qué entrega el programa                                                                     |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| **General** | Determinar por simulación la evolución temporal de I, R, T, B y F bajo calentamiento Joule y los ciclos admisibles dentro de límites seguros     | Curvas `I(t)`, `T(t)`, `R(t)`, `B(t)`, `F(t)` y clasificación de escenarios                 |
| **OE1**     | Modelar la variación de la resistencia con la temperatura y la dinámica de corriente RL a tensión constante                                      | `R(T)` y `dI/dt` con inductancia `L` y descarga por diodo de rueda libre                    |
| **OE2**     | Simular la evolución temporal de `B` y `F` a partir del modelo térmico-eléctrico acoplado                                                        | `B(t)`, `Phi(t)` y `F(t)` acopladas con `T(t)`                                              |
| **OE3**     | Evaluar combinaciones de `t_on` y `t_off` frente a límites térmicos y de fuerza, y analizar sensibilidad paramétrica                             | Evaluación (`Admisible` / `No admisible` / `Indeterminado`), tabla comparativa y sensibilidad |

## 3. Especificación técnica del simulador

### 3.1 Entradas (parámetros base calibrados)

| Grupo                   | Parámetro                                      | Símbolo               | Valor      | Unidad    |
| ----------------------- | ---------------------------------------------- | --------------------- | ---------- | --------- |
| Alimentación            | Tensión constante                              | V₀                    | 24.0       | V         |
| Bobinado (cobre AWG 16) | Espiras                                        | N                     | 600        | –         |
|                         | Longitud media por espira                      | l_espira              | 0.35       | m         |
|                         | Longitud total de cable                        | L_cable = N·l_espira  | 210        | m         |
|                         | Sección del cable                              | A_cable               | 1.309×10⁻⁶ | m²        |
|                         | Resistividad del cobre (20 °C)                 | ρ₀                    | 1.68×10⁻⁸  | Ω·m       |
|                         | Coeficiente térmico del cobre                  | α                     | 0.00393    | 1/°C      |
|                         | Resistencia inicial (20 °C)                    | R₀                    | 2.70       | Ω         |
|                         | Inductancia efectiva (`N² / 𝓡_tot`, editable)  | L                     | ≈ 0.532    | H         |
|                         | Caída de tensión del diodo de rueda libre      | V_diodo               | 0.7        | V         |
| Térmicos                | Temperatura ambiente (= T₀)                    | T_amb                 | 20.0       | °C        |
|                         | Masa de cobre / calor específico               | m, c_p                | 2.46, 385  | kg, J/(kg·°C) |
|                         | Capacidad térmica equivalente (`m·c_p`)        | C_th                  | 947.1      | J/K       |
|                         | Área de disipación / convección                | A_s, h                | 0.12, 15.0 | m², W/(m²·°C) |
|                         | Resistencia térmica equivalente (`1/(h·A_s)`)  | R_th                  | 0.5556     | K/W       |
|                         | Temperatura límite (aislamiento clase B)       | T_max                 | 130.0      | °C        |
| Magnéticos              | Permeabilidad relativa del núcleo              | μᵣ                    | 1000       | –         |
|                         | Longitud del camino magnético                  | l_c                   | 0.25       | m         |
|                         | Entrehierro efectivo total                     | g                     | 0.004      | m         |
|                         | Área polar efectiva                            | A                     | 0.005      | m²        |
|                         | Densidad de flujo de saturación                | B_sat                 | 1.60       | T         |
| Carga                   | Fuerza mínima requerida (carga nominal)        | F_min                 | 3500       | N         |

### 3.2 Modelo matemático acoplado

| Componente | Ecuación | Descripción |
| --- | --- | --- |
| Resistencia | `R(T) = R₀ [1 + α (T − T₀)]` | Variación lineal de resistencia del cobre con la temperatura |
| Dinámica eléctrica (ON) | `dI/dt = [V₀ − I·R(T)] / L` | Circuito RL a tensión constante (`u(t) = 1`) |
| Dinámica eléctrica (OFF) | `dI/dt = −[I·R(T) + V_diodo] / L` (hasta `I = 0`) | Descarga por diodo de rueda libre (`V_diodo = 0.7 V`); bloquea corriente inversa |
| Potencia Joule | `P_J(t) = I(t)² · R(T(t))` | Generación térmica instantánea (`P_J ≥ 0`) |
| Balance térmico | `C_th · dT/dt = P_J(t) − (T − T_amb) / R_th` | Modelo térmico concentrado de un nodo |
| Circuito magnético | `𝓡_tot = l_c/(μ₀μᵣA) + g/(μ₀A)`; `B = mín(N·I/(𝓡_tot·A), B_sat)` | Reluctancia núcleo + entrehierro con saturación (`min` o `tanh`) |
| Fuerza | `F = B²·A / (2μ₀)` | Fuerza aproximada en el entrehierro |
| Ciclo de trabajo | `D = t_on / (t_on + t_off)` | Configurado por `t_on` y `t_off` absolutos |

### 3.3 Decisiones de modelado del equipo

- **Circuito de apagado (Secc. 2.2, 8 y 13 de la guía):** se adopta un **diodo de rueda libre de silicio (`V_diodo = 0.7 V`)** en antiparalelo con la bobina. Al abrir el interruptor, la corriente no cae instantáneamente a cero, sino que decae de forma controlada según `dI/dt = -(I·R + V_diodo)/L` hasta extinguirse (`I = 0`), momento en el que el diodo deja de conducir y el sistema continúa enfriándose por convección.
- **Inductancia `L`:** cuando el usuario no introduce un valor medido, se estima de manera consistente con el circuito magnético como `L = N² / 𝓡_tot ≈ 0.532 H` (`τ_RL = L/R₀ ≈ 0.20 s`).
- **Integrador numérico:** se emplea `scipy.integrate.solve_ivp` con `method="LSODA"` (adaptativo de orden superior con detección de rigidez y evento terminal en `I = 0` durante el apagado), por la diferencia de escalas entre `τ_RL ≈ 0.2 s` y `τ_th = C_th·R_th ≈ 526 s`.
- **Sustento de límites operativos (`T_max` y `F_min`):**
  - `T_max = 130 °C` corresponde a la clase térmica B de aislamiento de bobinados (IEC 60085).
  - `F_min = 3500 N` corresponde al peso nominal de la carga objetivo **sin factor de seguridad adicional (`FS = 1.0`)**. En el escenario cíclico base (`t_on = 200 s`, `t_off = 400 s`), `F_min_ON ≈ 3501 N` (margen de apenas `~1 N`). Para diseño o operación real se debe justificar un factor de seguridad explícito (p. ej. `FS = 1.25` → `F_min = 4375 N`) en el informe final.

### 3.4 Valores de control (verificación del código)

| Estado | T (°C) | R (Ω) | I (A) | B (T) | F (N) | Carga `F_min = 3500 N` |
| --- | --- | --- | --- | --- | --- | --- |
| Inicial energizado (régimen eléctrico) | 20.0 | 2.70 | 8.89 | 1.58 | 4947 | Sostenida |
| Estacionario continuo (`t → ∞`) | 108.1 | 3.63 | 6.60 | 1.17 | 2731 | Colapso |

Constante de tiempo térmica: `τ_th = C_th · R_th ≈ 526 s (8.8 min)`.

### 3.5 Criterios de aceptación y clasificación

En el intervalo relevante (por defecto, el último ciclo simulado), excluyendo el transitorio de magnetización RL inicial de cada pulso encendido (`min(5·L/R₀, 0.5·t_on)`):

- **Admisible según el modelo:** `T(t) ≤ T_max` y `F(t) ≥ F_min` durante `ON`.
- **No admisible:** incumple al menos uno de los dos límites (se reporta el instante de incumplimiento).
- **Indeterminado:** faltan parámetros válidos o existen inconsistencias físicas (p. ej. `T_max ≤ T_amb`).

## 4. Alcances y limitaciones

**Dentro del alcance**
- Simulación acoplada eléctrico–térmico–magnética (RL + diodo de rueda libre + nodo térmico + circuito magnético) de un electroimán cilíndrico a tensión constante.
- Evaluación de combinaciones de `t_on` y `t_off` y análisis de sensibilidad paramétrica (`simulador_electroiman/sensibilidad.py`).

**Fuera del alcance (en esta etapa)**
- Construcción y validación experimental de un prototipo físico.
- Enfriamiento activo y alimentación conmutada de alta frecuencia (PWM).

**Supuestos y advertencias del modelo**
- Modelo térmico concentrado de un solo nodo (no captura gradientes internos en bobina, núcleo ni aislamiento).
- Circuito magnético simplificado sin flujo de dispersión, efecto de borde, histéresis ni remanencia.
- Durante `t_off` la carga no se sostiene: el ciclo representa maniobras de elevación seguidas de reposo sin energizar.
- El simulador es una herramienta académica y **no certifica la seguridad de un equipo real** sin validación experimental.

## 5. Validación y análisis de sensibilidad

La suite [`tests/test_simulador.py`](../tests/test_simulador.py) y [`simulador_electroiman/sensibilidad.py`](../simulador_electroiman/sensibilidad.py) cubren:
- Validación de parámetros y clasificación `Indeterminado`.
- Transitorio RL de encendido frente a la solución analítica `I(t) = (V₀/R₀)(1 − e^(−t·R₀/L))`.
- Descarga en apagado con `I ≥ 0` y potencia Joule no negativa (`P_J ≥ 0`).
- Comportamiento térmico: `T` sube cuando `P_J > Q_disipada` y baja cuando la disipación supera la generación.
- Contraste térmico lineal frente a la exponencial analítica.
- Convergencia al reducir `Δt`.
- Análisis de sensibilidad variando `g`, `R_th`, `V₀` y `T_amb` sobre `T_max_sim` y `F_min_ON`.

## 6. Referencias clasificadas

### Referencias principales (sistema directamente relevante)
- Hashemi, A., Yazdanpanah Qaraei, P., & Shabanian, M. (2023). Thermal modeling of the cylindrical electromagnets in transient and steady-state modes. _COMPEL, 42_(6), 1594–1608. https://doi.org/10.1108/COMPEL-12-2022-0410
- Hashemi, A., Yazdanpanah Qaraei, P., Dehghani, M., & Taheri, H. (2024). Optimum design and manufacturing of the lifting cylindrical electromagnets considering magnetic, thermal, and mechanical limitations. _International Journal on Interactive Design and Manufacturing (IJIDeM), 18_(4), 2345–2357. https://doi.org/10.1007/s12008-023-01491-6

### Referencia comparativa (otro sistema; no usar como evidencia directa)
- Lee, C.-H., Cheng, P.-H., Leou, K.-C., Hsieh, C.-M., & Su, Y.-C. (2025). Calculation of the optimal magnetic duty cycle for a graded coaxial magnet of a rotary type magnetic refrigerator. _Energies, 18_(2), 289. https://doi.org/10.3390/en18020289 *(estudia un refrigerador magnético rotatorio; útil solo como contraste metodológico de ciclo de trabajo)*.

### Apoyo introductorio (verificar autoridad antes de uso cuantitativo)
- Haney, R. M. (2022a). _Solenoid coil resistance vs. temperature_ [Nota técnica]. Electric Solenoid Valves. https://www.electricsolenoidvalves.com/blog/solenoid-coil-resistance-vs-temperature/
- Haney, R. M. (2022b). _Solenoid valve duty cycle_ [Nota técnica]. Electric Solenoid Valves. https://www.electricsolenoidvalves.com/blog/solenoid-valve-duty-cycle/
