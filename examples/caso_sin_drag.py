"""
caso_sin_drag.py
================
Simulación balística ideal sin resistencia del aire.

Útil para:
- Validar contra soluciones analíticas
- Comprender el caso ideal
- Enseñanza de física básica
"""

import numpy as np
import sys
import os
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.simulator import BallisticSimulator
from src.visualization import plot_trajectory_3d, print_summary_table

def main():
    print("="*80)
    print("CASO: TIRO PARABOLICO SIN RESISTENCIA DEL AIRE")
    print("="*80)

    # Crear simulador (parámetros no importan sin drag)
    sim = BallisticSimulator(mass=1.0, diameter=0.1, cd=0.47, latitude=0)

    # Simular diferentes ángulos
    angles = [15, 30, 45, 60, 75]
    v0 = 100  # m/s

    states_list = []
    labels = []
    summaries = []

    print("\nSimulando angulos: 15, 30, 45, 60, 75 grados")
    print("-"*80)

    for angle in angles:
        times, states = sim.simulate_from_angle(
            v0=v0,
            elevation_deg=angle,
            dt=0.01,
            include_drag=False,
            include_coriolis=False
        )

        summary = sim.get_summary(times, states)

        states_list.append(states)
        labels.append(f'{angle} grados')
        summaries.append(summary)

        # Comparar con solución teórica
        angle_rad = np.radians(angle)
        range_theory = (v0**2 * np.sin(2*angle_rad)) / 9.81
        height_theory = (v0**2 * np.sin(angle_rad)**2) / (2 * 9.81)

        error_range = abs(summary['alcance_total'] - range_theory) / range_theory * 100
        error_height = abs(summary['altura_maxima'] - height_theory) / height_theory * 100

        print(f"\nAngulo: {angle} grados")
        print(f"  Alcance simulado: {summary['alcance_total']:.2f}m")
        print(f"  Alcance teorico:  {range_theory:.2f}m")
        print(f"  Error: {error_range:.4f}%")
        print(f"  Altura simulada:  {summary['altura_maxima']:.2f}m")
        print(f"  Altura teorica:   {height_theory:.2f}m")
        print(f"  Error: {error_height:.4f}%")

    # Graficar
    print("\nGenerando grafico comparativo...")
    fig = plot_trajectory_3d(
        states_list,
        title="Tiro Parabolico Ideal - Comparacion de Angulos",
        labels=labels,
        colors=['blue', 'green', 'red', 'orange', 'purple']
    )

    print("\n" + "="*80)
    print("OBSERVACIONES:")
    print("- El angulo de 45 grados maximiza el alcance")
    print("- Angulos complementarios (30-60, 15-75) tienen igual alcance")
    print("- No hay desviacion lateral (Coriolis = 0)")
    print("="*80)

    plt.show()


if __name__ == "__main__":
    main()