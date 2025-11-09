"""
integrator.py
=============
Implementación del método de Runge-Kutta de 4to orden (RK4) para resolver
el sistema de ecuaciones diferenciales ordinarias del movimiento balístico.

El método RK4 es un integrador numérico de alta precisión que proporciona
un error de truncamiento local de O(h^5) y global de O(h^4).
"""

import numpy as np
import sys
import os

# Agregar directorio padre al path para imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def rk4_step(state, dt, derivatives_func, *args):
    """
    Realiza un paso de integración usando el método Runge-Kutta de 4to orden.

    El método RK4 calcula el siguiente estado usando el promedio ponderado
    de cuatro estimaciones de la pendiente:

    k1 = f(t, y)
    k2 = f(t + h/2, y + h*k1/2)
    k3 = f(t + h/2, y + h*k2/2)
    k4 = f(t + h, y + h*k3)

    y(t+h) = y(t) + (h/6)*(k1 + 2*k2 + 2*k3 + k4)

    Args:
        state (ndarray): Vector de estado actual [x, y, z, vx, vy, vz]
        dt (float): Paso de tiempo en segundos
        derivatives_func (callable): Función que calcula derivadas del estado
        *args: Argumentos adicionales para derivatives_func

    Returns:
        ndarray: Nuevo vector de estado después de dt segundos

    Note:
        El método RK4 es explícito y de paso simple, lo que lo hace
        ideal para problemas de valor inicial bien comportados.
    """
    # Paso 1: Evaluar derivadas en el punto actual
    k1 = derivatives_func(state, *args)

    # Paso 2: Evaluar derivadas en el punto medio usando k1
    k2 = derivatives_func(state + 0.5 * dt * k1, *args)

    # Paso 3: Evaluar derivadas en el punto medio usando k2
    k3 = derivatives_func(state + 0.5 * dt * k2, *args)

    # Paso 4: Evaluar derivadas al final del intervalo usando k3
    k4 = derivatives_func(state + dt * k3, *args)

    # Combinar las cuatro estimaciones con pesos apropiados
    new_state = state + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)

    return new_state


def derivatives(state, constants, include_drag, include_coriolis):
    """
    Calcula las derivadas del vector de estado para el sistema balístico.

    El sistema de EDOs es:
    dx/dt = vx
    dy/dt = vy
    dz/dt = vz
    dvx/dt = ax
    dvy/dt = ay
    dvz/dt = az

    Args:
        state (ndarray): Vector de estado [x, y, z, vx, vy, vz]
        constants (PhysicsConstants): Parámetros físicos del problema
        include_drag (bool): Si True, incluye resistencia del aire
        include_coriolis (bool): Si True, incluye efecto Coriolis

    Returns:
        ndarray: Vector de derivadas [vx, vy, vz, ax, ay, az]
    """
    from src.physics import acceleration

    velocity = state[3:6]
    accel = acceleration(state, constants, include_drag, include_coriolis)

    return np.concatenate([velocity, accel])


def integrate_trajectory(initial_state, dt, max_steps, derivatives_func, *args):
    """
    Integra la trayectoria completa usando RK4 iterativamente.

    Args:
        initial_state (ndarray): Estado inicial [x0, y0, z0, vx0, vy0, vz0]
        dt (float): Paso de tiempo en segundos
        max_steps (int): Número máximo de pasos de integración
        derivatives_func (callable): Función que calcula derivadas
        *args: Argumentos para derivatives_func

    Returns:
        tuple: (times, states) donde:
            - times: array de tiempos
            - states: array de estados en cada tiempo
    """
    state = np.array(initial_state, dtype=float)
    states = [state.copy()]
    times = [0.0]

    t = 0.0
    for step in range(max_steps):
        # Detener si el proyectil está bajo tierra
        if state[2] < 0:
            break

        # Realizar un paso RK4
        state = rk4_step(state, dt, derivatives_func, *args)
        t += dt

        # Guardar estado
        states.append(state.copy())
        times.append(t)

        # Seguridad: detener si algo salió muy mal
        if state[2] < -1000 or np.any(np.isnan(state)):
            print("ADVERTENCIA: Simulacion detenida - valores invalidos")
            break

    return np.array(times), np.array(states)


# ============================================================================
# FUNCIONES DE VALIDACIÓN
# ============================================================================

def validate_free_fall(g=9.81, dt=0.01, t_max=2.0):
    """
    Valida RK4 con caída libre: z(t) = -0.5*g*t^2

    Args:
        g (float): Aceleración gravitacional
        dt (float): Paso de tiempo
        t_max (float): Tiempo de simulación

    Returns:
        tuple: (max_error, times, z_numerical, z_analytical)
    """
    from src.physics import PhysicsConstants

    const = PhysicsConstants(mass=1.0, area=0.01, cd=0.47)
    initial = np.array([0, 0, 100, 0, 0, 0])

    n_steps = int(t_max / dt)
    times, states = integrate_trajectory(
        initial, dt, n_steps, derivatives,
        const, False, False
    )

    z_numerical = states[:, 2]
    z_analytical = 100 - 0.5 * g * times**2

    error = np.abs(z_numerical - z_analytical)
    max_error = np.max(error)

    return max_error, times, z_numerical, z_analytical


def validate_projectile_motion(v0=100, angle_deg=45, g=9.81, dt=0.01):
    """
    Valida RK4 con movimiento parabólico sin resistencia.

    Alcance teórico: R = v0^2 * sin(2*theta) / g

    Args:
        v0 (float): Velocidad inicial en m/s
        angle_deg (float): Ángulo de lanzamiento
        g (float): Gravedad
        dt (float): Paso de tiempo

    Returns:
        tuple: (alcance_simulado, alcance_teorico, error_porcentual)
    """
    from src.physics import PhysicsConstants, velocity_from_angle

    const = PhysicsConstants(mass=1.0, area=0.01, cd=0.47)

    vel = velocity_from_angle(v0, angle_deg, 0)
    initial = np.array([0, 0, 0, vel[0], vel[1], vel[2]])

    # CORRECCION: Calcular tiempo de vuelo esperado y usar más pasos si es necesario
    angle_rad = np.radians(angle_deg)
    t_flight_expected = 2 * v0 * np.sin(angle_rad) / g
    max_steps = int(t_flight_expected / dt) * 3  # 3x para estar seguros

    times, states = integrate_trajectory(
        initial, dt, max_steps, derivatives,
        const, False, False
    )

    range_sim = np.linalg.norm(states[-1, 0:2])
    range_theory = (v0**2 * np.sin(2*angle_rad)) / g

    error_pct = 100 * abs(range_sim - range_theory) / range_theory

    return range_sim, range_theory, error_pct


# ============================================================================
# CÓDIGO DE PRUEBA
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("PRUEBAS DEL MODULO INTEGRATOR (RK4)")
    print("="*70)

    # Test 1: Caída libre
    print("\nTest 1: Validacion con caida libre")
    print("-" * 70)
    max_err, times, z_num, z_ana = validate_free_fall(dt=0.01, t_max=2.0)
    print(f"Tiempo simulado: {times[-1]:.2f} s")
    print(f"Posicion inicial: z = 100.0 m")
    print(f"Posicion final (numerica): z = {z_num[-1]:.4f} m")
    print(f"Posicion final (analitica): z = {z_ana[-1]:.4f} m")
    print(f"Error maximo: {max_err:.6f} m")
    print(f"[OK] Error < 0.01m: {max_err < 0.01}")

    # Test 2: Movimiento parabólico sin resistencia
    print("\nTest 2: Validacion con tiro parabolico (sin resistencia)")
    print("-" * 70)
    range_sim, range_theory, error_pct = validate_projectile_motion(
        v0=100, angle_deg=45, dt=0.01
    )
    print(f"Velocidad inicial: 100 m/s")
    print(f"Angulo: 45 grados")
    print(f"Alcance simulado: {range_sim:.2f} m")
    print(f"Alcance teorico: {range_theory:.2f} m")
    print(f"Error porcentual: {error_pct:.4f}%")
    print(f"[OK] Error < 1%: {error_pct < 1.0}")

    # Test 3: Paso simple RK4
    print("\nTest 3: Paso simple RK4")
    print("-" * 70)
    from src.physics import PhysicsConstants

    const = PhysicsConstants(mass=1.0, area=0.01, cd=0.47)
    state = np.array([0, 0, 100, 50, 0, 0])
    print(f"Estado inicial: {state}")

    new_state = rk4_step(state, 0.1, derivatives, const, False, False)
    print(f"Estado despues 0.1s: {new_state}")
    print(f"Desplazamiento en x: {new_state[0]:.2f} m (esperado: ~5 m)")
    print(f"Desplazamiento en z: {new_state[2] - 100:.4f} m (esperado: ~-0.049 m)")

    expected_dx = 50 * 0.1
    expected_dz = -0.5 * 9.81 * 0.1**2

    error_x = abs(new_state[0] - expected_dx)
    error_z = abs((new_state[2] - 100) - expected_dz)

    print(f"[OK] Error en x < 0.01m: {error_x < 0.01}")
    print(f"[OK] Error en z < 0.001m: {error_z < 0.001}")

    # Test 4: Convergencia con diferentes dt
    print("\nTest 4: Convergencia del metodo (menor dt = mayor precision)")
    print("-" * 70)

    dt_values = [0.1, 0.01, 0.001]
    print("Comparando alcances con diferentes dt:")

    ranges = []
    errors = []
    for dt_test in dt_values:
        r_sim, r_theo, err = validate_projectile_motion(
            v0=100, angle_deg=45, dt=dt_test
        )
        ranges.append(r_sim)
        errors.append(err)
        print(f"  dt = {dt_test:.3f}s -> Alcance = {r_sim:.2f}m (error: {err:.4f}%)")

    # Verificar que el error disminuye con dt más pequeño
    print(f"[OK] Error disminuye con dt menor: {errors[0] > errors[1] > errors[2]}")
    print(f"[OK] Todos los errores < 1%: {all(e < 1.0 for e in errors)}")

    print("\n" + "="*70)
    print("[OK] TODAS LAS PRUEBAS DEL INTEGRADOR COMPLETADAS")
    print("="*70)