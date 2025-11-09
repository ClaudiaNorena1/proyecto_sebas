"""
simulator.py
============
Simulador principal de trayectoria balística 3D.

Integra las ecuaciones físicas con el método RK4 y proporciona
herramientas de análisis de resultados.
"""

import numpy as np
import sys
import os

# Agregar directorio padre al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.integrator import rk4_step, derivatives, integrate_trajectory
from src.physics import PhysicsConstants, velocity_from_angle


class BallisticSimulator:
    """
    Simulador de trayectoria balística 3D con arrastre y efecto Coriolis.

    Attributes:
        constants (PhysicsConstants): Parámetros físicos del proyectil
        last_simulation (dict): Resultados de la última simulación
    """

    def __init__(self, mass, diameter, cd, latitude=0):
        """
        Inicializa el simulador con parámetros del proyectil.

        Args:
            mass (float): Masa del proyectil en kg
            diameter (float): Diámetro del proyectil en metros
            cd (float): Coeficiente de arrastre (0.47 para esfera)
            latitude (float): Latitud de lanzamiento en grados

        Example:
            >>> sim = BallisticSimulator(mass=1.0, diameter=0.1, cd=0.47, latitude=45)
        """
        area = np.pi * (diameter/2)**2
        self.constants = PhysicsConstants(mass, area, cd, latitude)
        self.last_simulation = None

    def simulate(self, initial_state, dt=0.01, max_time=100,
                 include_drag=True, include_coriolis=True):
        """
        Simula la trayectoria del proyectil hasta que toque el suelo.

        Args:
            initial_state (array-like): Estado inicial [x0, y0, z0, vx0, vy0, vz0]
            dt (float): Paso de tiempo en segundos (default: 0.01)
            max_time (float): Tiempo máximo de simulación en segundos (default: 100)
            include_drag (bool): Incluir resistencia del aire (default: True)
            include_coriolis (bool): Incluir efecto Coriolis (default: True)

        Returns:
            tuple: (times, states) donde:
                - times: array numpy de tiempos (n,)
                - states: array numpy de estados (n, 6) [x, y, z, vx, vy, vz]

        Note:
            La simulación se detiene cuando z < 0 o se alcanza max_time.
        """
        state = np.array(initial_state, dtype=float)
        max_steps = int(max_time / dt)

        times, states = integrate_trajectory(
            state, dt, max_steps, derivatives,
            self.constants, include_drag, include_coriolis
        )

        # Guardar resultados para análisis posterior
        self.last_simulation = {
            'times': times,
            'states': states,
            'dt': dt,
            'include_drag': include_drag,
            'include_coriolis': include_coriolis,
            'initial_state': initial_state
        }

        return times, states

    def simulate_from_angle(self, v0, elevation_deg, azimuth_deg=0,
                           x0=0, y0=0, z0=0, **kwargs):
        """
        Simula lanzamiento especificando velocidad y ángulos.

        Args:
            v0 (float): Velocidad inicial en m/s
            elevation_deg (float): Ángulo de elevación en grados (0-90)
            azimuth_deg (float): Ángulo azimutal en grados (0=Norte, 90=Este)
            x0, y0, z0 (float): Posición inicial en metros
            **kwargs: Argumentos adicionales para simulate()

        Returns:
            tuple: (times, states) como en simulate()

        Example:
            >>> sim = BallisticSimulator(mass=1, diameter=0.1, cd=0.47)
            >>> times, states = sim.simulate_from_angle(v0=100, elevation_deg=45)
        """
        vel = velocity_from_angle(v0, elevation_deg, azimuth_deg)
        initial_state = [x0, y0, z0, vel[0], vel[1], vel[2]]

        return self.simulate(initial_state, **kwargs)

    def get_summary(self, times=None, states=None):
        """
        Genera resumen estadístico de la simulación.

        Args:
            times (ndarray): Array de tiempos (usa last_simulation si None)
            states (ndarray): Array de estados (usa last_simulation si None)

        Returns:
            dict: Diccionario con métricas clave:
                - alcance_total: Distancia horizontal total (m)
                - altura_maxima: Máxima altura alcanzada (m)
                - tiempo_vuelo: Tiempo total de vuelo (s)
                - desviacion_lateral: Desviación en eje Y por Coriolis (m)
                - velocidad_final: Velocidad al impactar (m/s)
                - velocidad_impacto_horizontal: Componente horizontal al impacto (m/s)
                - angulo_impacto: Ángulo de impacto respecto horizontal (grados)
        """
        if times is None or states is None:
            if self.last_simulation is None:
                raise ValueError("No hay simulacion previa. Ejecute simulate() primero.")
            times = self.last_simulation['times']
            states = self.last_simulation['states']

        # Índices importantes
        max_height_idx = np.argmax(states[:, 2])
        final_idx = len(times) - 1

        # Posiciones finales
        x_final, y_final, z_final = states[final_idx, 0:3]
        vx_final, vy_final, vz_final = states[final_idx, 3:6]

        # Cálculos
        alcance_total = np.sqrt(x_final**2 + y_final**2)
        altura_maxima = states[max_height_idx, 2]
        tiempo_vuelo = times[final_idx]
        desviacion_lateral = y_final

        velocidad_final = np.sqrt(vx_final**2 + vy_final**2 + vz_final**2)
        velocidad_horizontal = np.sqrt(vx_final**2 + vy_final**2)

        # Ángulo de impacto (respecto a la horizontal)
        if velocidad_horizontal > 0:
            angulo_impacto = np.degrees(np.arctan(-vz_final / velocidad_horizontal))
        else:
            angulo_impacto = 90.0

        return {
            'alcance_total': alcance_total,
            'altura_maxima': altura_maxima,
            'tiempo_vuelo': tiempo_vuelo,
            'desviacion_lateral': desviacion_lateral,
            'velocidad_final': velocidad_final,
            'velocidad_impacto_horizontal': velocidad_horizontal,
            'angulo_impacto': angulo_impacto,
            'posicion_final': (x_final, y_final, z_final),
            'velocidad_final_vec': (vx_final, vy_final, vz_final)
        }

    def compare_scenarios(self, initial_state, dt=0.01):
        """
        Compara tres escenarios: sin fuerzas, solo drag, y completo.

        Args:
            initial_state (array-like): Estado inicial común
            dt (float): Paso de tiempo

        Returns:
            dict: Diccionario con resultados de cada escenario:
                - 'vacio': sin drag ni Coriolis
                - 'con_drag': solo resistencia del aire
                - 'completo': drag + Coriolis
        """
        scenarios = {}

        # Escenario 1: Vacío (sin drag, sin Coriolis)
        print("Simulando: Vacio (sin resistencia, sin Coriolis)...")
        t1, s1 = self.simulate(initial_state, dt=dt,
                              include_drag=False, include_coriolis=False)
        scenarios['vacio'] = {
            'times': t1,
            'states': s1,
            'summary': self.get_summary(t1, s1)
        }

        # Escenario 2: Con drag, sin Coriolis
        print("Simulando: Con resistencia del aire...")
        t2, s2 = self.simulate(initial_state, dt=dt,
                              include_drag=True, include_coriolis=False)
        scenarios['con_drag'] = {
            'times': t2,
            'states': s2,
            'summary': self.get_summary(t2, s2)
        }

        # Escenario 3: Completo (drag + Coriolis)
        print("Simulando: Completo (resistencia + Coriolis)...")
        t3, s3 = self.simulate(initial_state, dt=dt,
                              include_drag=True, include_coriolis=True)
        scenarios['completo'] = {
            'times': t3,
            'states': s3,
            'summary': self.get_summary(t3, s3)
        }

        return scenarios

    def get_trajectory_at_time(self, t_query, times=None, states=None):
        """
        Obtiene el estado del proyectil en un tiempo específico (interpolado).

        Args:
            t_query (float): Tiempo de consulta en segundos
            times (ndarray): Array de tiempos (usa last_simulation si None)
            states (ndarray): Array de estados (usa last_simulation si None)

        Returns:
            ndarray: Estado interpolado [x, y, z, vx, vy, vz]
        """
        if times is None or states is None:
            if self.last_simulation is None:
                raise ValueError("No hay simulacion previa.")
            times = self.last_simulation['times']
            states = self.last_simulation['states']

        # Interpolación lineal para cada componente
        state_interp = np.zeros(6)
        for i in range(6):
            state_interp[i] = np.interp(t_query, times, states[:, i])

        return state_interp


# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def print_comparison_table(scenarios):
    """
    Imprime tabla comparativa de escenarios.

    Args:
        scenarios (dict): Diccionario retornado por compare_scenarios()
    """
    print("\n" + "="*80)
    print("COMPARACION DE ESCENARIOS")
    print("="*80)
    print(f"{'Metrica':<30} {'Vacio':>15} {'Con Drag':>15} {'Completo':>15}")
    print("-"*80)

    metrics = [
        ('Alcance (m)', 'alcance_total'),
        ('Altura maxima (m)', 'altura_maxima'),
        ('Tiempo vuelo (s)', 'tiempo_vuelo'),
        ('Desviacion lateral (m)', 'desviacion_lateral'),
        ('Velocidad final (m/s)', 'velocidad_final'),
        ('Angulo impacto (deg)', 'angulo_impacto')
    ]

    for label, key in metrics:
        vacio = scenarios['vacio']['summary'][key]
        drag = scenarios['con_drag']['summary'][key]
        completo = scenarios['completo']['summary'][key]
        print(f"{label:<30} {vacio:>15.2f} {drag:>15.2f} {completo:>15.2f}")

    print("="*80)

    # Efectos relativos
    print("\nEFECTOS RELATIVOS:")
    alcance_vacio = scenarios['vacio']['summary']['alcance_total']
    alcance_drag = scenarios['con_drag']['summary']['alcance_total']
    alcance_completo = scenarios['completo']['summary']['alcance_total']

    reduccion_drag = (alcance_vacio - alcance_drag) / alcance_vacio * 100
    desv_coriolis = scenarios['completo']['summary']['desviacion_lateral']

    print(f"Reduccion por drag: {reduccion_drag:.1f}% del alcance en vacio")
    print(f"Desviacion Coriolis: {abs(desv_coriolis):.2f} m")
    print("="*80 + "\n")


# ============================================================================
# CÓDIGO DE PRUEBA
# ============================================================================

if __name__ == "__main__":
    print("="*80)
    print("PRUEBAS DEL SIMULADOR BALISTICO")
    print("="*80)

    # Test 1: Simulación básica
    print("\nTest 1: Simulacion basica")
    print("-"*80)

    sim = BallisticSimulator(mass=0.5, diameter=0.05, cd=0.47, latitude=45)

    # Lanzar a 45 grados, 200 m/s
    times, states = sim.simulate_from_angle(
        v0=200, elevation_deg=45, azimuth_deg=0,
        dt=0.01, include_drag=True, include_coriolis=True
    )

    summary = sim.get_summary()

    print(f"Proyectil: masa={sim.constants.mass}kg, diametro=0.05m, Cd=0.47")
    print(f"Lanzamiento: v0=200m/s, elevacion=45deg, latitud=45deg")
    print(f"\nResultados:")
    print(f"  Alcance total:        {summary['alcance_total']:.2f} m")
    print(f"  Altura maxima:        {summary['altura_maxima']:.2f} m")
    print(f"  Tiempo de vuelo:      {summary['tiempo_vuelo']:.2f} s")
    print(f"  Desviacion Coriolis:  {summary['desviacion_lateral']:.4f} m")
    print(f"  Velocidad final:      {summary['velocidad_final']:.2f} m/s")
    print(f"  Angulo de impacto:    {summary['angulo_impacto']:.2f} deg")

    print(f"\n[OK] Simulacion completada: {len(times)} pasos")
    print(f"[OK] Proyectil aterrizo: z_final = {states[-1, 2]:.4f} m")

    # Test 2: Comparación de escenarios
    print("\n\nTest 2: Comparacion de escenarios")
    print("-"*80)

    sim2 = BallisticSimulator(mass=1.0, diameter=0.1, cd=0.47, latitude=45)
    initial = [0, 0, 0, 141.42, 0, 141.42]  # 200 m/s a 45 grados

    scenarios = sim2.compare_scenarios(initial, dt=0.01)
    print_comparison_table(scenarios)

    # Test 3: Consulta de estado en tiempo específico
    print("\nTest 3: Estado en tiempo especifico")
    print("-"*80)

    t_query = summary['tiempo_vuelo'] / 2  # A mitad del vuelo
    state_mid = sim.get_trajectory_at_time(t_query)

    print(f"Estado a t={t_query:.2f}s (mitad del vuelo):")
    print(f"  Posicion: x={state_mid[0]:.2f}m, y={state_mid[1]:.4f}m, z={state_mid[2]:.2f}m")
    print(f"  Velocidad: vx={state_mid[3]:.2f}m/s, vy={state_mid[4]:.4f}m/s, vz={state_mid[5]:.2f}m/s")
    print(f"[OK] Interpolacion funcionando")

    # Test 4: Diferentes ángulos
    print("\n\nTest 4: Comparacion de angulos de lanzamiento")
    print("-"*80)

    angles = [30, 45, 60]
    print(f"{'Angulo (deg)':<15} {'Alcance (m)':>15} {'Altura max (m)':>15} {'Tiempo (s)':>15}")
    print("-"*65)

    for angle in angles:
        t, s = sim.simulate_from_angle(v0=100, elevation_deg=angle,
                                      include_drag=False, include_coriolis=False)
        summ = sim.get_summary(t, s)
        print(f"{angle:<15} {summ['alcance_total']:>15.2f} {summ['altura_maxima']:>15.2f} {summ['tiempo_vuelo']:>15.2f}")

    print("\n" + "="*80)
    print("[OK] TODAS LAS PRUEBAS DEL SIMULADOR COMPLETADAS")
    print("="*80)