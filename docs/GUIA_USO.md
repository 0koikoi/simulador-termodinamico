# Guía de uso del simulador de electroimán

Esta guía explica cómo iniciar el simulador, configurar parámetros, interpretar las salidas y ejecutar pruebas comparativas para documentar y evidenciar resultados.

---

## 1. Inicio rápido

Desde la raíz del repositorio:

```powershell
.\.venv\Scripts\streamlit run simulador_electroiman/main.py
```

Para ejecutar las pruebas unitarias y de validación física:

```powershell
.\.venv\Scripts\python -m unittest -v tests/test_simulador.py
```

---

## 2. Descripción de la interfaz

### Panel lateral izquierdo

1. **A. Parámetros del electroimán**:
   - **Eléctricos**: `V0` (tensión), `R0` (resistencia a `T0`), `T0`, `alpha`, `N` (espiras), `L` (estimada automáticamente desde la reluctancia o ingresada manualmente) y `V_diodo` (caída del diodo de rueda libre al apagar).
   - **Térmicos y magnéticos**: `T_amb`, `C_th`, `R_th`, `A` (área polar), `l_c`, `g` (entrehierro), `mu_r`, `B_sat` y modelo de saturación (`min` o `tanh`).
   - **Límites operativos**: `T_max` (temperatura máxima del aislamiento) y `F_min` (fuerza mínima requerida).
2. **B. Configuración del ciclo**:
   - `t_on [s]` y `t_off [s]`: tiempos de encendido y apagado por ciclo (la aplicación calcula automáticamente `D = t_on / (t_on + t_off)` y el periodo).
   - `Número de ciclos` y `Paso de muestreo Δt [s]`.
   - `Evaluar límites en el último ciclo`: evalúa `T_max` y `F_min` en el último periodo simulado (régimen casi permanente).

### Panel principal

- **Resumen superior**: muestra `D`, periodo, duración total y `L` efectiva.
- **Métricas y clasificación**:
  - **`Admisible según el modelo`**: cumple `T(t) <= T_max` y `F(t) >= F_min` (después del transitorio RL inicial de encendido).
  - **`No admisible`**: incumple al menos un límite e indica el instante de incumplimiento.
  - **`Indeterminado`**: faltan parámetros válidos para simular.
- **Gráficas**: `I(t)`, `T(t)`, `R(t)`, `B(t)` y `F(t)` con líneas de referencia para `T_max`, `B_sat` y `F_min`.
- **Tabla comparativa**: botón **"Guardar escenario en tabla comparativa"** para registrar y comparar múltiples corridas lado a lado.
- **Advertencias y supuestos del modelo**: desplegable inferior con los supuestos físicos activos.

---

## 3. Tipos de pruebas recomendadas

1. **Operación continua vs. intermitente (`t_on`, `t_off`)**: comprobar cómo el calentamiento Joule hace caer `F(t)` bajo `F_min` en continuo y qué ciclo recupera la admisibilidad.
2. **Mismo `D` con distinto periodo absoluto**: verificar que un mismo porcentaje `D` produce temperaturas distintas si cambia la duración de `t_on`.
3. **Sensibilidad paramétrica**: variar `g`, `R_th`, `V0` o `T_amb` para observar su efecto en `T_max` y `F_min_ON`.
4. **Transitorio RL y descarga**: usar `Δt = 0.05 s` en 1–2 ciclos cortos para visualizar la subida exponencial de `I(t)` y la extinción de corriente por el diodo de rueda libre.
5. **Validación de entradas (`Indeterminado`)**: probar valores inválidos (p. ej. `T_max <= T_amb`) para confirmar que la aplicación bloquea la evaluación.

---

## 4. Ejemplos paso a paso para evidenciar

### Ejemplo 1: Operación continua vs. ciclo intermitente

1. **Escenario A (continuo, `D = 100 %`)**:
   - Mantén los parámetros del electroimán por defecto.
   - Configura: `t_on = 3600.0`, `t_off = 0.0`, `Número de ciclos = 1`, `Δt = 1.0`.
   - Observa que `T(t)` y `R(t)` suben, `I(t)` y `F(t)` caen, la clasificación resulta **`No admisible`** y se reporta el instante en que `F < 3500 N`.
   - Haz clic en **"Guardar escenario en tabla comparativa"**.

2. **Escenario B (cíclico, `D = 33.3 %`)**:
   - Cambia el ciclo a: `t_on = 200.0`, `t_off = 400.0`, `Número de ciclos = 12`, `Δt = 1.0`.
   - Observa que la clasificación cambia a **`Admisible según el modelo`** (`T <= 130 °C` y `F >= 3500 N` en encendido).
   - Haz clic en **"Guardar escenario en tabla comparativa"**.

### Ejemplo 2: Mismo `D` (`33.3 %`) con distinto periodo absoluto

1. **Escenario A (periodo `600 s`)**:
   - Configura `t_on = 200.0`, `t_off = 400.0`, `Número de ciclos = 12`, `Δt = 1.0`.
   - Verifica `D = 33.33%` y guarda el escenario en la tabla comparativa.

2. **Escenario B (periodo `1800 s`, mismo `D = 33.33 %`)**:
   - Configura `t_on = 600.0`, `t_off = 1200.0`, `Número de ciclos = 4`, `Δt = 1.0`.
   - Observa que, pese a tener el mismo `D`, el pulso encendido más largo eleva más la temperatura y hace caer `F_min_ON` por debajo de `3500 N` (**`No admisible`**).
   - Guarda el escenario para documentar la comparación en la tabla.
