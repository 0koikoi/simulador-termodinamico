# Simulador de calentamiento Joule en electroimán de elevación

Simulador computacional del comportamiento **eléctrico (RL + diodo de rueda libre)**, **térmico concentrado** y **magnético (reluctancia + saturación)** de un electroimán de elevación alimentado a tensión constante bajo ciclos configurables de encendido (`t_on`) y apagado (`t_off`).

Proyecto del curso de Electromagnetismo, Universidad Tecnológica del Perú (UTP).

- Guía técnica completa: [`docs/Guia_completa_simulador_electroiman.md`](docs/Guia_completa_simulador_electroiman.md)
- Especificación y decisiones de modelado: [`docs/PROYECTO.md`](docs/PROYECTO.md)
- Guía de uso y ejemplos de prueba: [`docs/GUIA_USO.md`](docs/GUIA_USO.md)

## Modelo y decisiones clave

- **Dinámica eléctrica:** circuito RL acoplado `dI/dt = (V₀ − I·R(T)) / L` en encendido (con `L` estimada como `N²/𝓡_tot ≈ 0.532 H` o editable) y descarga controlada por **diodo de rueda libre (`V_diodo = 0.7 V`)** al apagar hasta `I = 0`.
- **Integración numérica:** `scipy.integrate.solve_ivp` con `method="LSODA"` y detección de evento terminal en `I = 0`.
- **Límites operativos base:** `T_max = 130 °C` (aislamiento clase B) y `F_min = 3500 N` (carga nominal sin factor de seguridad adicional; en el escenario `200 s / 400 s` el margen es de `~1 N`, por lo que en el informe conviene evaluar un margen `FS > 1`).

## Estructura del proyecto

```text
.
├── docs/
│   ├── Guia_completa_simulador_electroiman.md
│   ├── GUIA_USO.md
│   └── PROYECTO.md
├── simulador_electroiman/
│   ├── main.py                # Interfaz Streamlit (5 gráficas, métricas y tabla)
│   ├── parametros.py          # Parámetros físicos, límites y validación
│   ├── modelo_electrico.py    # R(T) y dinámica RL con diodo de rueda libre
│   ├── modelo_termico.py      # Potencia Joule y balance térmico concentrado
│   ├── modelo_magnetico.py    # Reluctancia, flujo, B (saturación) y fuerza
│   ├── simulacion.py          # Integración acoplada (LSODA en SciPy)
│   ├── evaluacion.py          # Clasificación (Admisible / No admisible / Indeterminado)
│   ├── sensibilidad.py        # Análisis de sensibilidad (g, R_th, V0, T_amb)
│   └── requirements.txt       # Dependencias de Python
├── tests/
│   └── test_simulador.py      # Pruebas unitarias y validación física
└── README.md
```

## Requisitos e instalación

- Python 3.10 o superior

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r simulador_electroiman/requirements.txt
```

## Uso

Ejecutar la aplicación interactiva en Streamlit:

```powershell
.\.venv\Scripts\streamlit run simulador_electroiman/main.py
```

Ejecutar el análisis de sensibilidad paramétrica (`g`, `R_th`, `V₀`, `T_amb`):

```powershell
.\.venv\Scripts\python simulador_electroiman/sensibilidad.py
```

Ejecutar las pruebas unitarias:

```powershell
.\.venv\Scripts\python -m unittest -v tests/test_simulador.py
```

Empaquetar el proyecto en `.zip` excluyendo `.venv` y `__pycache__`:

```powershell
$tmp = "simulador_export"
Remove-Item -Recurse -Force -ErrorAction SilentlyContinue $tmp, simulador_proyecto.zip
Copy-Item -Recurse simulador_electroiman, tests, docs, README.md, .gitignore (New-Item -ItemType Directory $tmp)
Get-ChildItem $tmp -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
Compress-Archive -Path "$tmp\*" -DestinationPath simulador_proyecto.zip -Force
Remove-Item -Recurse -Force $tmp
```

## Referencias

**Principales (electroimanes cilíndricos y modelado térmico/magnético):**
- Hashemi, A., Yazdanpanah Qaraei, P., & Shabanian, M. (2023). Thermal modeling of the cylindrical electromagnets in transient and steady-state modes. _COMPEL, 42_(6), 1594–1608. https://doi.org/10.1108/COMPEL-12-2022-0410
- Hashemi, A., Yazdanpanah Qaraei, P., Dehghani, M., & Taheri, H. (2024). Optimum design and manufacturing of the lifting cylindrical electromagnets considering magnetic, thermal, and mechanical limitations. _IJIDeM, 18_(4), 2345–2357. https://doi.org/10.1007/s12008-023-01491-6

**Comparativa (otro sistema; solo contraste metodológico de ciclo de trabajo):**
- Lee, C.-H., Cheng, P.-H., Leou, K.-C., Hsieh, C.-M., & Su, Y.-C. (2025). Calculation of the optimal magnetic duty cycle for a graded coaxial magnet of a rotary type magnetic refrigerator. _Energies, 18_(2), 289. https://doi.org/10.3390/en18020289

**Apoyo introductorio (verificar autoridad antes de uso cuantitativo):**
- Haney, R. M. (2022a, 2022b). Notas técnicas sobre resistencia de bobinas vs. temperatura y ciclo de trabajo. Electric Solenoid Valves.

## Autores

D. S. Salazar, J. K. Escobal, G. N. Zavala, L. E. Ñato, P. S. Mateo, Z. T. Tello. Escuela de Ingeniería de Software e Industrial, UTP.
