"""
analisis_coriolis.py
====================
Análisis detallado del efecto Coriolis en diferentes latitudes.

Demuestra cómo la latitud afecta la desviación lateral.
"""

import numpy as np
import sys
import os
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.simulator import BallisticSimulator
from src.visualization import plot_trajectory_3d, plot_projections

def main():
    print("="*80)
    print("ANALISIS: EFECTO CORIOLIS EN DIFERENTES LATITUDES")
    print("="*80)

    # Parámetros del proyectil
    v0 = 500  # Velocidad alta para ver efecto Coriolis
    elevation = 45

    # Diferentes latitudes
    latitudes = [0, 30, 45, 60, 90]  # Ecuador a Polo Norte

    states_list = []
    labels = []
    desviaciones = []

    print("\nSimulando para latitudes: 0, 30, 45, 60, 90 grados")
    print("-"*80)

    for lat in latitudes:
        sim = BallisticSimulator(mass=1.0, diameter=0.1, cd=0.47, latitude=lat)

        times, states = sim.simulate_from_angle(
            v0=v0,
            elevation_deg=elevation,
            dt=0.01,
            include_drag=True,
            include_coriolis=True
        )

        summary = sim.get_summary(times, states)

        states_list.append(states)
        labels.append(f'Lat {lat}deg')
        desviaciones.append(summary['desviacion_lateral'])

        print(f"Latitud {lat:2d}deg: Desviacion = {summary['desviacion_lateral']:>8.4f}m")

    # Gráfico 3D
    print("\nGenerando visualizaciones...")
    fig1 = plot_trajectory_3d(
        states_list,
        title="Efecto Coriolis vs Latitud",
        labels=labels
    )

    # Gráfico de desviación vs latitud
    fig2, ax = plt.subplots(figsize=(10, 6))
    ax.plot(latitudes, np.abs(desviaciones), 'bo-', linewidth=2, markersize=10)
    ax.set_xlabel('Latitud (grados)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Desviacion absoluta (m)', fontsize=12, fontweight='bold')
    ax.set_title('Efecto Coriolis vs Latitud', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.axhline(y=0, color='black', linestyle='--', linewidth=0.5)

    print("\n" + "="*80)
    print("OBSERVACIONES:")
    print("- La desviacion es maxima en los polos")
    print("- La desviacion es cero en el ecuador")
    print("- La desviacion es hacia la derecha en hemisferio norte")
    print("="*80)

    plt.show()


if __name__ == "__main__":
    main()