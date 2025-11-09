"""
caso_completo.py
================
Ejemplo completo de simulación balística con todas las fuerzas.

Este script demuestra:
1. Configuración de un proyectil realista
2. Simulación con drag y Coriolis
3. Generación de todos los gráficos
4. Análisis detallado de resultados
"""

import numpy as np
import sys
import os
import matplotlib.pyplot as plt

# Agregar directorio raíz al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.simulator import BallisticSimulator
from src.visualization import (plot_trajectory_3d, plot_projections,
                                plot_velocity_components, print_summary_table,
                                create_comparison_plot)

def main():
    """Función principal del ejemplo completo"""

    print("="*80)
    print("SIMULACION BALISTICA 3D - CASO COMPLETO")
    print("="*80)

    # ========================================================================
    # CONFIGURACION DEL PROYECTIL
    # ========================================================================
    print("\n1. CONFIGURACION DEL PROYECTIL")
    print("-"*80)

    # Parámetros del proyectil (bala de cañón pequeña)
    MASS = 0.5          # kg
    DIAMETER = 0.05     # m (5 cm)
    CD = 0.47           # Coeficiente de arrastre (esfera)
    LATITUDE = 45       # grados (hemisferio norte)

    print(f"Masa:                {MASS} kg")
    print(f"Diametro:            {DIAMETER} m")
    print(f"Coeficiente drag:    {CD}")
    print(f"Latitud:             {LATITUDE} grados Norte")

    # Crear simulador
    sim = BallisticSimulator(mass=MASS, diameter=DIAMETER, cd=CD, latitude=LATITUDE)

    # ========================================================================
    # CONDICIONES INICIALES
    # ========================================================================
    print("\n2. CONDICIONES INICIALES")
    print("-"*80)

    V0 = 200            # m/s
    ELEVATION = 45      # grados
    AZIMUTH = 0         # grados (hacia el norte)

    print(f"Velocidad inicial:   {V0} m/s")
    print(f"Angulo elevacion:    {ELEVATION} grados")
    print(f"Angulo azimutal:     {AZIMUTH} grados")

    # ========================================================================
    # SIMULACION PRINCIPAL
    # ========================================================================
    print("\n3. EJECUTANDO SIMULACION...")
    print("-"*80)

    times, states = sim.simulate_from_angle(
        v0=V0,
        elevation_deg=ELEVATION,
        azimuth_deg=AZIMUTH,
        dt=0.01,
        include_drag=True,
        include_coriolis=True
    )

    summary = sim.get_summary()

    print(f"[OK] Simulacion completada: {len(times)} pasos")
    print(f"[OK] Tiempo total: {times[-1]:.2f} segundos")

    # ========================================================================
    # RESULTADOS Y ANALISIS
    # ========================================================================
    print("\n4. RESULTADOS DE LA SIMULACION")
    print_summary_table(summary, title="RESULTADOS - SIMULACION COMPLETA")

    # ========================================================================
    # COMPARACION DE ESCENARIOS
    # ========================================================================
    print("\n5. COMPARACION DE ESCENARIOS")
    print("-"*80)
    print("Comparando: Vacio, Con Drag, Completo...")

    # Estado inicial equivalente
    from src.physics import velocity_from_angle
    vel = velocity_from_angle(V0, ELEVATION, AZIMUTH)
    initial_state = [0, 0, 0, vel[0], vel[1], vel[2]]

    scenarios = sim.compare_scenarios(initial_state, dt=0.01)

    # Imprimir comparación
    print("\n" + "="*80)
    print("COMPARACION DE ESCENARIOS")
    print("="*80)
    print(f"{'Metrica':<30} {'Vacio':>15} {'Con Drag':>15} {'Completo':>15}")
    print("-"*80)

    metrics = [
        ('Alcance (m)', 'alcance_total'),
        ('Altura max (m)', 'altura_maxima'),
        ('Tiempo vuelo (s)', 'tiempo_vuelo'),
        ('Desv. lateral (m)', 'desviacion_lateral'),
        ('Vel. final (m/s)', 'velocidad_final')
    ]

    for label, key in metrics:
        vacio = scenarios['vacio']['summary'][key]
        drag = scenarios['con_drag']['summary'][key]
        completo = scenarios['completo']['summary'][key]
        print(f"{label:<30} {vacio:>15.2f} {drag:>15.2f} {completo:>15.2f}")

    print("="*80)

    # Efectos relativos
    alcance_vacio = scenarios['vacio']['summary']['alcance_total']
    alcance_completo = scenarios['completo']['summary']['alcance_total']
    reduccion = (alcance_vacio - alcance_completo) / alcance_vacio * 100

    print(f"\nREDUCCION POR EFECTOS REALES: {reduccion:.1f}% del alcance ideal")

    # ========================================================================
    # GENERACION DE GRAFICOS
    # ========================================================================
    print("\n6. GENERANDO GRAFICOS...")
    print("-"*80)

    # Crear carpeta de resultados si no existe
    results_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
    os.makedirs(results_dir, exist_ok=True)

    # Gráfico 1: Trayectoria 3D
    print("Generando grafico 3D...")
    fig1 = plot_trajectory_3d(
        states,
        title=f"Trayectoria Balistica 3D - {V0}m/s @ {ELEVATION}deg",
        save_path=os.path.join(results_dir, 'trayectoria_3d.png')
    )

    # Gráfico 2: Proyecciones 2D
    print("Generando proyecciones 2D...")
    fig2 = plot_projections(
        states,
        title="Proyecciones 2D - Analisis Detallado",
        save_path=os.path.join(results_dir, 'proyecciones_2d.png')
    )

    # Gráfico 3: Componentes de velocidad
    print("Generando analisis de velocidad...")
    fig3 = plot_velocity_components(
        times, states,
        title="Evolucion de Componentes de Velocidad",
        save_path=os.path.join(results_dir, 'velocidad_componentes.png')
    )

    # Gráfico 4: Comparación de escenarios
    print("Generando grafico comparativo...")
    fig4 = create_comparison_plot(
        scenarios,
        save_path=os.path.join(results_dir, 'comparacion_escenarios.png')
    )

    print(f"[OK] Todos los graficos guardados en: {results_dir}")

    # ========================================================================
    # ANALISIS ADICIONAL
    # ========================================================================
    print("\n7. ANALISIS ADICIONAL")
    print("-"*80)

    # Punto de altura máxima
    max_height_idx = np.argmax(states[:, 2])
    t_max_height = times[max_height_idx]
    pos_max_height = states[max_height_idx, 0:3]

    print(f"Altura maxima alcanzada en t = {t_max_height:.2f}s")
    print(f"Posicion: x={pos_max_height[0]:.2f}m, y={pos_max_height[1]:.4f}m, z={pos_max_height[2]:.2f}m")

    # Energía inicial vs final
    from src.physics import kinetic_energy
    KE_initial = kinetic_energy(states[0, 3:6], MASS)
    KE_final = kinetic_energy(states[-1, 3:6], MASS)
    energy_loss = (KE_initial - KE_final) / KE_initial * 100

    print(f"\nEnergia cinetica inicial: {KE_initial:.2f} J")
    print(f"Energia cinetica final:   {KE_final:.2f} J")
    print(f"Perdida de energia:       {energy_loss:.1f}% (disipada por drag)")

    # ========================================================================
    # FINALIZACION
    # ========================================================================
    print("\n" + "="*80)
    print("SIMULACION COMPLETADA EXITOSAMENTE")
    print("="*80)
    print("\nPresione cualquier tecla en las ventanas de graficos para cerrar...")

    plt.show()


if __name__ == "__main__":
    main()