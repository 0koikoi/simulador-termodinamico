# Guía del simulador de calentamiento Joule en un electroimán de elevación

## 1. Propósito

Desarrollar un simulador computacional para estudiar cómo el calentamiento Joule de la bobina de un electroimán de elevación afecta la corriente, la temperatura, el comportamiento magnético y la fuerza de elevación durante ciclos de encendido y apagado. El objetivo final es evaluar qué combinaciones de tiempos de encendido y apagado cumplen simultáneamente los límites térmicos y de fuerza establecidos.

El equipo de referencia planteado es un electroimán cilíndrico con núcleo de hierro dulce y alimentación de tensión. El aumento de temperatura eleva la resistencia del conductor; con tensión constante, esto puede reducir la corriente y, por consiguiente, el flujo y la fuerza magnética. Hay que distinguir este efecto térmico del transitorio eléctrico inicial: al encender, la inductancia impide que la corriente aumente instantáneamente.

## 2. Modelo matemático

### 2.1 Resistencia dependiente de la temperatura

\[
R(T)=R_0[1+\alpha(T-T_0)]
\]

- \(R(T)\): resistencia a temperatura \(T\), en Ω.
- \(R_0\): resistencia de referencia, en Ω.
- \(\alpha\): coeficiente térmico del conductor, en 1/°C o 1/K.
- \(T_0\): temperatura de referencia.

Es una aproximación lineal válida en un intervalo limitado. Se debe justificar el material y el valor de \(\alpha\).

### 2.2 Dinámica eléctrica

Para el circuito RL:

\[
V(t)=I(t)R(T(t))+L\frac{dI}{dt}
\]

\[
\frac{dI}{dt}=\frac{u(t)V_0-I(t)R(T(t))}{L}
\]

\(L\) es la inductancia (H), \(V_0\) la tensión de alimentación y \(u(t)\) la señal de control (1 encendido, 0 apagado en el modelo ideal). No confundir \(L\), inductancia, con la longitud física del solenoide, que puede llamarse \(l_s\).

**Apagado:** esta ecuación simplifica la desconexión. En un circuito real la corriente no desaparece instantáneamente; depende del camino de descarga, por ejemplo, un diodo de rueda libre o una resistencia. Si se conoce el circuito real, debe modelarse.

### 2.3 Calentamiento Joule

\[
P_J(t)=I(t)^2R(T(t))
\]

La potencia depende tanto de la corriente como de la resistencia instantánea.

### 2.4 Modelo térmico concentrado

\[
C_{th}\frac{dT}{dt}=P_J(t)-\frac{T(t)-T_{amb}}{R_{th}}
\]

\[
\frac{dT}{dt}=
\frac{I(t)^2R(T(t))-\frac{T(t)-T_{amb}}{R_{th}}}{C_{th}}
\]

- \(C_{th}\): capacidad térmica equivalente (J/K).
- \(R_{th}\): resistencia térmica equivalente (K/W).
- \(T_{amb}\): temperatura ambiente.

Supone una temperatura uniforme equivalente; no representa gradientes térmicos en bobina, núcleo o aislamiento. \(R_{th}\) y \(C_{th}\) deben justificarse con bibliografía, datos de fabricante, cálculos o mediciones, no elegirse arbitrariamente para afirmar seguridad real.

### 2.5 Modelo magnético

Para un solenoide largo ideal:

\[
B\approx\mu_0\mu_r\frac{NI}{l_s}
\]

Esta aproximación no describe necesariamente un electroimán real con entrehierro, fugas de flujo, geometría compleja o saturación.

Alternativamente, puede emplearse un circuito magnético:

\[
\Phi=\frac{NI}{\mathcal R_m},\qquad B=\frac{\Phi}{A}
\]

Se deben definir la geometría, el área efectiva \(A\), la reluctancia equivalente \(\mathcal R_m\) y el entrehierro si existe.

### 2.6 Fuerza aproximada

\[
F\approx\frac{B^2A}{2\mu_0}
\]

Es una aproximación de presión magnética en un entrehierro bajo supuestos específicos. Se debe definir el área efectiva y usar el valor de \(B\) correspondiente al entrehierro. Saturación, fugas de flujo y geometría pueden alterar la fuerza real.

### 2.7 Ciclo de trabajo

\[
D=\frac{t_{on}}{t_{on}+t_{off}}
\]

Dos ciclos con el mismo \(D\) pueden producir temperaturas diferentes si sus periodos absolutos son distintos. Por ello, el usuario debe configurar \(t_{on}\) y \(t_{off}\), no solo un porcentaje.

## 3. Criterio de admisibilidad

Un escenario cumple los criterios del modelo si, durante el intervalo relevante:

\[
T(t)\leq T_{max},\qquad F(t)\geq F_{min}
\]

Clasificación propuesta:
- **Admisible según el modelo:** satisface ambos límites.
- **No admisible:** incumple al menos uno.
- **Indeterminado:** faltan parámetros o condiciones para evaluar.

Los límites deben tener sustento técnico. El simulador académico no certifica la seguridad de un equipo real sin validación experimental y datos confiables.

## 4. Objetivos

**General:** desarrollar un simulador que analice el efecto del calentamiento Joule sobre el comportamiento eléctrico, térmico y magnético de un electroimán de elevación sometido a ciclos de encendido y apagado.

**Específicos:**
1. Modelar la resistencia en función de la temperatura.
2. Simular la corriente considerando inductancia y resistencia variable.
3. Implementar el modelo térmico transitorio.
4. Estimar flujo o densidad de flujo y fuerza mediante un modelo magnético simplificado.
5. Simular distintas combinaciones de \(t_{on}\) y \(t_{off}\).
6. Evaluar el cumplimiento de los límites térmicos y de fuerza.
7. Comparar escenarios mediante gráficas y tablas.

## 5. Diseño funcional de la aplicación

### A. Configuración del electroimán

Parámetros propuestos:

| Parámetro | Descripción | Unidad |
|---|---|---|
| \(V_0\) | Tensión de alimentación | V |
| \(R_0\) | Resistencia de referencia | Ω |
| \(L\) | Inductancia | H |
| \(N\) | Número de espiras | — |
| \(T_0\) | Temperatura de referencia | °C o K |
| \(\alpha\) | Coeficiente térmico | 1/°C o 1/K |
| \(T_{amb}\) | Temperatura ambiente | °C o K |
| \(R_{th}\) | Resistencia térmica | K/W |
| \(C_{th}\) | Capacidad térmica | J/K |
| \(A\) | Área efectiva | m² |
| \(\mathcal R_m\) | Reluctancia magnética (si aplica) | A/Wb |
| \(T_{max}\) | Temperatura máxima permitida | °C o K |
| \(F_{min}\) | Fuerza mínima requerida | N |

### B. Configuración del ciclo

Entradas: \(t_{on}\), \(t_{off}\), número de ciclos o tiempo total y paso temporal \(\Delta t\). La aplicación calcula \(D\).

### C. Resultados

Gráficas mínimas:
- Corriente \(I(t)\).
- Temperatura \(T(t)\).
- Resistencia \(R(t)\).
- Densidad de flujo \(B(t)\) o flujo \(\Phi(t)\).
- Fuerza estimada \(F(t)\).

Añadir líneas de referencia para \(T_{max}\) y \(F_{min}\).

### D. Evaluación

Mostrar el ciclo de trabajo, temperatura máxima, fuerza mínima durante el intervalo de interés, instantes de incumplimiento, resultado y advertencias del modelo.

## 6. Arquitectura recomendada

Tecnologías sugeridas: Python, Streamlit, NumPy, SciPy y Matplotlib.

```text
simulador_electroiman/
├── main.py
├── modelo_electrico.py
├── modelo_termico.py
├── modelo_magnetico.py
├── simulacion.py
├── evaluacion.py
├── parametros.py
└── requirements.txt
```

- `main.py`: interfaz y coordinación.
- `modelo_electrico.py`: resistencia y ecuación de corriente.
- `modelo_termico.py`: potencia Joule y temperatura.
- `modelo_magnetico.py`: flujo, densidad de flujo y fuerza.
- `simulacion.py`: integración temporal y conmutación.
- `evaluacion.py`: comprobación de límites.
- `parametros.py`: parámetros, unidades y validaciones.
- `requirements.txt`: dependencias.

Mantener los cálculos físicos separados de la interfaz facilita probar ecuaciones y cambiar el modelo.

## 7. Flujo de funcionamiento

```text
Ingresar parámetros
       ↓
Validar valores y unidades
       ↓
Configurar ton, toff y duración
       ↓
Calcular duty cycle
       ↓
Resolver modelo eléctrico-térmico
       ↓
Calcular variables magnéticas
       ↓
Evaluar Tmax y Fmin
       ↓
Mostrar gráficas, métricas y clasificación
```

En cada paso temporal se actualizan corriente y temperatura; después se calcula la resistencia y potencia del estado y se estiman las variables magnéticas.

## 8. Método numérico

Resolver el sistema acoplado:

\[
\frac{dI}{dt}=\frac{u(t)V_0-I R(T)}{L}
\]

\[
\frac{dT}{dt}=
\frac{I^2R(T)-\frac{T-T_{amb}}{R_{th}}}{C_{th}}
\]

Se recomienda un integrador Runge-Kutta de orden superior, por ejemplo, uno disponible en SciPy. El paso temporal debe representar los transitorios eléctricos y los cambios de conmutación. Comprobar convergencia repitiendo la simulación con un paso menor.

Definir condiciones iniciales \(I(0)\), \(T(0)\) y estado inicial del interruptor. No asumir que la corriente es cero inmediatamente al apagar sin justificar el circuito de descarga.

## 9. Plan de desarrollo

**Etapa 1 — Eléctrica y térmica**
- Implementar \(R(T)\), ecuación de corriente y modelo térmico.
- Simular encendido y apagado.
- Graficar \(I(t)\), \(R(t)\) y \(T(t)\).
- Revisar que las tendencias sean físicamente razonables.

**Etapa 2 — Magnética**
- Elegir y documentar el modelo magnético.
- Definir geometría, área, entrehierro y propiedades del núcleo.
- Calcular \(B(t)\) o \(\Phi(t)\), y estimar \(F(t)\).
- Declarar limitaciones del modelo.

**Etapa 3 — Ciclo de trabajo**
- Configurar \(t_{on}\) y \(t_{off}\).
- Simular varios escenarios.
- Calcular \(D\), evaluar límites y comparar resultados.
- Presentar gráficas y tablas.

## 10. Parámetros pendientes

Antes de obtener resultados defendibles, seleccionar un electroimán de referencia y documentar:
- \(V_0\), \(R_0\), \(T_0\), \(\alpha\), \(L\) y \(N\).
- Geometría de núcleo, bobina y polos.
- Material del núcleo y propiedades magnéticas.
- Área efectiva \(A\), entrehierro y reluctancia \(\mathcal R_m\), si aplica.
- \(R_{th}\), \(C_{th}\) y \(T_{amb}\).
- \(T_{max}\) y \(F_{min}\).
- Circuito real de apagado/descarga.

Es preferible un conjunto pequeño de parámetros trazables a muchos valores arbitrarios.

## 11. Validación y limitaciones

1. Comprobar unidades y consistencia dimensional.
2. Verificar un transitorio de encendido coherente con RL.
3. Comprobar que \(P_J\) no sea negativa.
4. Verificar que la temperatura suba cuando la generación supera la disipación y baje cuando ocurre lo contrario.
5. Comparar con casos analíticos sencillos.
6. Realizar análisis de sensibilidad.
7. Comprobar convergencia al reducir \(\Delta t\).
8. Comparar con bibliografía, fabricante o mediciones si existen.

El modelo térmico concentrado no representa gradientes. El modelo magnético simplificado puede no capturar saturación, histéresis, fugas de flujo ni geometría tridimensional. Estas limitaciones deben comunicarse en el informe y en la interfaz.

## 12. Referencias mencionadas en el planteamiento inicial

Verificar los textos completos y comprobar que cada afirmación atribuida esté respaldada:

1. Hashemi et al. (2023), “Thermal modeling of the cylindrical electromagnets in transient and steady-state modes”. https://doi.org/10.1108/COMPEL-12-2022-0410
2. Hashemi et al. (2024), “Optimum design and manufacturing of the lifting cylindrical electromagnets considering magnetic, thermal, and mechanical limitations”. https://doi.org/10.1007/s12008-023-01491-6
3. Lee et al. (2025), “Calculation of the optimal magnetic duty cycle for a graded coaxial magnet of a rotary type magnetic refrigerator”. *Energies*, 18(2), 289. https://doi.org/10.3390/en18020289
4. Haney (2022a, 2022b), notas técnicas sobre válvulas de solenoide (*Electric Solenoid Valves*); completar los datos bibliográficos y verificar pertinencia.

**Pertinencia preliminar:** Hashemi et al. (2023) es relevante para el modelado térmico de electroimanes; Hashemi et al. (2024), para electroimanes cilíndricos de elevación y limitaciones magnéticas, térmicas y mecánicas. Lee et al. (2025) estudia otro sistema y solo debe utilizarse como referencia comparativa, no como evidencia directa del electroimán de elevación. Las notas de Haney son apoyo introductorio; comprobar su autoridad antes de usarlas para resultados cuantitativos.

No repetir porcentajes de error ni cifras de validación atribuidas a artículos sin revisar el contexto, modelo y condiciones experimentales.

## 13. Lista de decisiones del equipo

- [ ] Seleccionar el electroimán o geometría de referencia.
- [ ] Elegir el modelo magnético.
- [ ] Definir cómo representar el entrehierro.
- [ ] Definir el modelo de apagado eléctrico.
- [ ] Determinar el origen de \(R_{th}\) y \(C_{th}\).
- [ ] Justificar \(T_{max}\) y \(F_{min}\).
- [ ] Definir rangos de ciclos y periodos.
- [ ] Elegir integrador numérico y paso temporal.
- [ ] Establecer cómo se validarán los resultados.

## 14. Recomendación de trabajo

No empezar construyendo una interfaz extensa ni buscando un ciclo de trabajo “seguro” con parámetros inventados. Primero seleccionar un electroimán de referencia y documentar sus parámetros. Después implementar y probar el modelo eléctrico-térmico; cuando sea consistente, incorporar el modelo magnético y finalmente la evaluación de ciclos. La conclusión debe derivarse de los resultados y límites definidos, no redactarse antes de simular.
