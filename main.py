"""
main.py
=======
Script principal interactivo del simulador balístico.

Proporciona un menú interactivo para ejecutar diferentes simulaciones.
"""

import sys
import os

# Agregar src al path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.simulator import BallisticSimulator
from src.visualization import (plot_trajectory_3d, plot_projections,
                                plot_velocity_components, print_summary_table,
                                create_comparison_plot)
import matplotlib.pyplot as plt


def clear_screen():
    """Limpiar pantalla"""
    os.system('cls' if os.name == 'nt' else 'clear')


def menu_principal():
    """Menú principal interactivo"""
    while True:
        clear_screen()
        print("="*70)
        print(" "*15 + "SIMULADOR BALISTICO 3D")
        print("="*70)
        print("\n1. Simulacion rapida (parametros predefinidos)")
        print("2. Simulacion personalizada")
        print("3. Comparar escenarios (Vacio vs Drag vs Completo)")
        print("4. Analisis de angulos de lanzamiento")
        print("5. Analisis de efecto Coriolis")
        print("0. Salir")
        print("\n" + "="*70)

        opcion = input("\nSeleccione una opcion: ").strip()

        if opcion == '1':
            simulacion_rapida()
        elif opcion == '2':
            simulacion_personalizada()
        elif opcion == '3':
            comparar_escenarios()
        elif opcion == '4':


            
            analisis_angulos()
        elif opcion == '5':
            analisis_coriolis()
        elif opcion == '0':
            print("\nGracias por usar el simulador. Hasta pronto!")
            sys.exit(0)
        else:
            print("\nOpcion no valida. Presione Enter para continuar...")
            input()


def simulacion_rapida():
    """Simulación rápida con parámetros predefinidos"""
    clear_screen()
    print("="*70)
    print("SIMULACION RAPIDA")
    print("="*70)
    print("\nParametros:")
    print("  Masa: 1.0 kg")
    print("  Diametro: 0.1 m")
    print("  Velocidad: 150 m/s")
    print("  Angulo: 45 grados")
    print("  Latitud: 45 grados Norte")

    sim = BallisticSimulator(mass=1.0, diameter=0.1, cd=0.47, latitude=45)

    print("\nSimulando...")
    times, states = sim.simulate_from_angle(v0=150, elevation_deg=45, dt=0.01)
    summary = sim.get_summary()

    print_summary_table(summary, title="RESULTADOS - SIMULACION RAPIDA")

    print("Generando graficos...")
    fig1 = plot_trajectory_3d(states, title="Trayectoria 3D - Simulacion Rapida")
    fig2 = plot_projections(states)
    plt.show()

    print("\nPresione Enter para volver al menu...")
    input()
    plt.close('all')


def simulacion_personalizada():
    """Simulación con parámetros personalizados"""
    clear_screen()
    print("="*70)
    print("SIMULACION PERSONALIZADA")
    print("="*70)

    try:
        print("\nParametros del proyectil:")
        mass = float(input("  Masa (kg): "))
        diameter = float(input("  Diametro (m): "))
        cd = float(input("  Coeficiente drag (0.47 para esfera): "))
        latitude = float(input("  Latitud (grados, 0=ecuador): "))

        print("\nCondiciones de lanzamiento:")
        v0 = float(input("  Velocidad inicial (m/s): "))
        elevation = float(input("  Angulo elevacion (grados, 0-90): "))

        print("\nOpciones:")
        drag = input("  Incluir resistencia aire? (s/n): ").lower() == 's'
        coriolis = input("  Incluir efecto Coriolis? (s/n): ").lower() == 's'

        print("\nSimulando...")
        sim = BallisticSimulator(mass, diameter, cd, latitude)
        times, states = sim.simulate_from_angle(
            v0=v0, elevation_deg=elevation,
            include_drag=drag, include_coriolis=coriolis
        )

        summary = sim.get_summary()
        print_summary_table(summary, title="RESULTADOS - SIMULACION PERSONALIZADA")

        if input("\nGenerar graficos? (s/n): ").lower() == 's':
            plot_trajectory_3d(states)
            plot_projections(states)
            plt.show()

    except ValueError:
        print("\nError: Valor invalido ingresado.")
    except Exception as e:
        print(f"\nError: {e}")

    print("\nPresione Enter para volver al menu...")
    input()
    plt.close('all')


def comparar_escenarios():
    """Comparación de escenarios"""
    clear_screen()
    print("="*70)
    print("COMPARACION: VACIO vs DRAG vs COMPLETO")
    print("="*70)

    sim = BallisticSimulator(mass=1.0, diameter=0.1, cd=0.47, latitude=67)

    from src.physics import velocity_from_angle
    vel = velocity_from_angle(150, 45, 0)
    initial = [0, 0, 0, vel[0], vel[1], vel[2]]

    print("\nSimulando escenarios...")
    scenarios = sim.compare_scenarios(initial, dt=0.01)

    print("\nGenerando graficos comparativos...")
    create_comparison_plot(scenarios)

    # Imprimir tabla
    print("\n" + "="*80)
    print(f"{'Metrica':<30} {'Vacio':>15} {'Con Drag':>15} {'Completo':>15}")
    print("-"*80)
    for key in ['alcance_total', 'altura_maxima', 'tiempo_vuelo']:
        v = scenarios['vacio']['summary'][key]
        d = scenarios['con_drag']['summary'][key]
        c = scenarios['completo']['summary'][key]
        label = key.replace('_', ' ').title()
        print(f"{label:<30} {v:>15.2f} {d:>15.2f} {c:>15.2f}")
    print("="*80)

    plt.show()

    print("\nPresione Enter para volver al menu...")
    input()
    plt.close('all')


def analisis_angulos():
    """Análisis de diferentes ángulos"""
    clear_screen()
    print("="*70)
    print("ANALISIS DE ANGULOS DE LANZAMIENTO")
    print("="*70)

    sim = BallisticSimulator(mass=1.0, diameter=0.1, cd=0.47, latitude=0)

    angles = [15, 30, 45, 60, 75]
    states_list = []
    labels = []

    print("\nSimulando angulos: 15, 30, 45, 60, 75 grados...")
    print("-"*70)

    for angle in angles:
        t, s = sim.simulate_from_angle(v0=100, elevation_deg=angle,
                                      include_drag=False, include_coriolis=False)
        summary = sim.get_summary(t, s)
        states_list.append(s)
        labels.append(f'{angle}deg')
        print(f"  {angle:2d} grados -> Alcance: {summary['alcance_total']:7.2f}m, "
              f"Altura: {summary['altura_maxima']:6.2f}m")

    print("\nGenerando grafico...")
    plot_trajectory_3d(states_list,
                      title="Comparacion de Angulos de Lanzamiento",
                      labels=labels)
    plt.show()

    print("\nPresione Enter para volver al menu...")
    input()
    plt.close('all')


def analisis_coriolis():
    """Análisis del efecto Coriolis"""
    clear_screen()
    print("="*70)
    print("ANALISIS DEL EFECTO CORIOLIS")
    print("="*70)

    latitudes = [0, 30, 45, 60, 90]
    states_list = []
    labels = []

    print("\nSimulando para latitudes: 0, 30, 45, 60, 90 grados...")
    print("-"*70)

    for lat in latitudes:
        sim = BallisticSimulator(mass=1.0, diameter=0.1, cd=0.47, latitude=lat)
        t, s = sim.simulate_from_angle(v0=200, elevation_deg=45,
                                      include_drag=True, include_coriolis=True)
        summary = sim.get_summary(t, s)
        states_list.append(s)
        labels.append(f'Lat {lat}deg')
        print(f"  Lat {lat:2d}deg -> Desviacion: {summary['desviacion_lateral']:>8.4f}m")

    print("\nOBSERVACIONES:")
    print("  - Mayor desviacion en los polos")
    print("  - Desviacion cero en el ecuador")
    print("  - Desviacion hacia la derecha en hemisferio norte")

    print("\nGenerando grafico comparativo...")
    plot_trajectory_3d(states_list,
                      title="Efecto Coriolis - Comparacion por Latitud",
                      labels=labels)
    plt.show()

    print("\nPresione Enter para volver al menu...")
    input()
    plt.close('all')


if __name__ == "__main__":
    try:

        menu_principal()
    except KeyboardInterrupt:
        print("\n\nPrograma interrumpido por el usuario.")
        sys.exit(0)