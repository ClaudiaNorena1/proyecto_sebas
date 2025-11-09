"""
visualization.py
================
Módulo de visualización para trayectorias balísticas 3D.

Proporciona funciones para crear gráficos 3D, proyecciones 2D,
y tablas de resumen de simulaciones balísticas.
"""

import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import sys
import os

# Agregar directorio padre al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def plot_trajectory_3d(states, title="Trayectoria 3D", labels=None, colors=None,
                       save_path=None, show_grid=True):
    """
    Genera gráfico 3D de una o varias trayectorias.

    Args:
        states (ndarray or list): Array (n,6) o lista de arrays de estados
        title (str): Título del gráfico
        labels (list): Lista de etiquetas para cada trayectoria
        colors (list): Lista de colores para cada trayectoria
        save_path (str): Ruta para guardar la figura (None = no guardar)
        show_grid (bool): Mostrar grilla en el gráfico

    Returns:
        matplotlib.figure.Figure: Objeto figura generado
    """
    # Convertir a lista si es un solo array
    if isinstance(states, np.ndarray) and states.ndim == 2:
        states = [states]

    # Etiquetas y colores por defecto
    if labels is None:
        labels = [f'Trayectoria {i+1}' for i in range(len(states))]
    if colors is None:
        colors = ['blue', 'red', 'green', 'orange', 'purple', 'brown']

    # Crear figura
    fig = plt.figure(figsize=(14, 10))
    ax = fig.add_subplot(111, projection='3d')

    # Graficar cada trayectoria
    for i, state in enumerate(states):
        x, y, z = state[:, 0], state[:, 1], state[:, 2]
        color = colors[i % len(colors)]
        label = labels[i] if i < len(labels) else f'Trayectoria {i+1}'

        # Línea de trayectoria
        ax.plot(x, y, z, color=color, linewidth=2, label=label, alpha=0.8)

        # Punto inicial (verde)
        ax.scatter([x[0]], [y[0]], [z[0]], c='green', s=100,
                  marker='o', edgecolors='black', linewidths=1.5, zorder=5)

        # Punto final (rojo)
        ax.scatter([x[-1]], [y[-1]], [z[-1]], c='red', s=100,
                  marker='X', edgecolors='black', linewidths=1.5, zorder=5)

    # Configuración de ejes
    ax.set_xlabel('X - Alcance (m)', fontsize=11, fontweight='bold')
    ax.set_ylabel('Y - Lateral (m)', fontsize=11, fontweight='bold')
    ax.set_zlabel('Z - Altura (m)', fontsize=11, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

    # Grilla y fondo
    if show_grid:
        ax.grid(True, alpha=0.3)
    ax.xaxis.pane.fill = False
    ax.yaxis.pane.fill = False
    ax.zaxis.pane.fill = False

    # Leyenda
    ax.legend(loc='upper right', fontsize=10, framealpha=0.9)

    # Ajustar aspecto
    max_range = 0
    for state in states:
        x_range = np.ptp(state[:, 0])
        y_range = np.ptp(state[:, 1])
        z_range = np.ptp(state[:, 2])
        max_range = max(max_range, x_range, y_range, z_range)

    ax.set_box_aspect([1, 0.5, 0.5])

    plt.tight_layout()

    # Guardar si se especifica ruta
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Grafico 3D guardado en: {save_path}")

    return fig


def plot_projections(states, title="Proyecciones 2D", labels=None, colors=None,
                     save_path=None):
    """
    Genera gráfico con tres proyecciones 2D (XY, XZ, YZ).

    Args:
        states (ndarray or list): Array (n,6) o lista de arrays de estados
        title (str): Título principal
        labels (list): Etiquetas para cada trayectoria
        colors (list): Colores para cada trayectoria
        save_path (str): Ruta para guardar

    Returns:
        matplotlib.figure.Figure: Objeto figura
    """
    # Convertir a lista
    if isinstance(states, np.ndarray) and states.ndim == 2:
        states = [states]

    if labels is None:
        labels = [f'Trayectoria {i+1}' for i in range(len(states))]
    if colors is None:
        colors = ['blue', 'red', 'green', 'orange', 'purple']

    # Crear figura con 3 subplots
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    # Subplot 1: Vista superior (XY) - Desviación Coriolis
    ax1 = axes[0]
    for i, state in enumerate(states):
        x, y = state[:, 0], state[:, 1]
        color = colors[i % len(colors)]
        label = labels[i] if i < len(labels) else f'Tray {i+1}'

        ax1.plot(x, y, color=color, linewidth=2, label=label, alpha=0.8)
        ax1.scatter([x[0]], [y[0]], c='green', s=80, marker='o',
                   edgecolors='black', zorder=5)
        ax1.scatter([x[-1]], [y[-1]], c='red', s=80, marker='X',
                   edgecolors='black', zorder=5)

    ax1.set_xlabel('X - Alcance (m)', fontsize=11, fontweight='bold')
    ax1.set_ylabel('Y - Desviacion lateral (m)', fontsize=11, fontweight='bold')
    ax1.set_title('Vista Superior (XY) - Efecto Coriolis', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=9)
    ax1.axhline(y=0, color='black', linestyle='--', linewidth=0.5, alpha=0.5)

    # Subplot 2: Vista lateral (XZ) - Trayectoria principal
    ax2 = axes[1]
    for i, state in enumerate(states):
        x, z = state[:, 0], state[:, 2]
        color = colors[i % len(colors)]

        ax2.plot(x, z, color=color, linewidth=2, label=labels[i], alpha=0.8)
        ax2.scatter([x[0]], [z[0]], c='green', s=80, marker='o',
                   edgecolors='black', zorder=5)
        ax2.scatter([x[-1]], [z[-1]], c='red', s=80, marker='X',
                   edgecolors='black', zorder=5)

    ax2.set_xlabel('X - Alcance (m)', fontsize=11, fontweight='bold')
    ax2.set_ylabel('Z - Altura (m)', fontsize=11, fontweight='bold')
    ax2.set_title('Vista Lateral (XZ) - Perfil de Trayectoria', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.axhline(y=0, color='black', linestyle='-', linewidth=1, alpha=0.7)

    # Subplot 3: Vista frontal (YZ)
    ax3 = axes[2]
    for i, state in enumerate(states):
        y, z = state[:, 1], state[:, 2]
        color = colors[i % len(colors)]

        ax3.plot(y, z, color=color, linewidth=2, label=labels[i], alpha=0.8)
        ax3.scatter([y[0]], [z[0]], c='green', s=80, marker='o',
                   edgecolors='black', zorder=5)
        ax3.scatter([y[-1]], [z[-1]], c='red', s=80, marker='X',
                   edgecolors='black', zorder=5)

    ax3.set_xlabel('Y - Desviacion lateral (m)', fontsize=11, fontweight='bold')
    ax3.set_ylabel('Z - Altura (m)', fontsize=11, fontweight='bold')
    ax3.set_title('Vista Frontal (YZ)', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.axvline(x=0, color='black', linestyle='--', linewidth=0.5, alpha=0.5)
    ax3.axhline(y=0, color='black', linestyle='-', linewidth=1, alpha=0.7)

    fig.suptitle(title, fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Proyecciones guardadas en: {save_path}")

    return fig


def plot_velocity_components(times, states, title="Componentes de Velocidad",
                             save_path=None):
    """
    Gráfica las componentes de velocidad vs tiempo.

    Args:
        times (ndarray): Array de tiempos
        states (ndarray): Array de estados (n, 6)
        title (str): Título del gráfico
        save_path (str): Ruta para guardar

    Returns:
        matplotlib.figure.Figure: Objeto figura
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    vx = states[:, 3]
    vy = states[:, 4]
    vz = states[:, 5]
    v_mag = np.sqrt(vx**2 + vy**2 + vz**2)

    # Subplot 1: Velocidad horizontal (Vx)
    axes[0, 0].plot(times, vx, 'b-', linewidth=2)
    axes[0, 0].set_xlabel('Tiempo (s)', fontweight='bold')
    axes[0, 0].set_ylabel('Vx (m/s)', fontweight='bold')
    axes[0, 0].set_title('Velocidad en X (Horizontal)', fontweight='bold')
    axes[0, 0].grid(True, alpha=0.3)
    axes[0, 0].axhline(y=0, color='black', linestyle='--', linewidth=0.5)

    # Subplot 2: Velocidad lateral (Vy)
    axes[0, 1].plot(times, vy, 'g-', linewidth=2)
    axes[0, 1].set_xlabel('Tiempo (s)', fontweight='bold')
    axes[0, 1].set_ylabel('Vy (m/s)', fontweight='bold')
    axes[0, 1].set_title('Velocidad en Y (Lateral - Coriolis)', fontweight='bold')
    axes[0, 1].grid(True, alpha=0.3)
    axes[0, 1].axhline(y=0, color='black', linestyle='--', linewidth=0.5)

    # Subplot 3: Velocidad vertical (Vz)
    axes[1, 0].plot(times, vz, 'r-', linewidth=2)
    axes[1, 0].set_xlabel('Tiempo (s)', fontweight='bold')
    axes[1, 0].set_ylabel('Vz (m/s)', fontweight='bold')
    axes[1, 0].set_title('Velocidad en Z (Vertical)', fontweight='bold')
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].axhline(y=0, color='black', linestyle='--', linewidth=0.5)

    # Subplot 4: Velocidad total
    axes[1, 1].plot(times, v_mag, 'purple', linewidth=2)
    axes[1, 1].set_xlabel('Tiempo (s)', fontweight='bold')
    axes[1, 1].set_ylabel('|V| (m/s)', fontweight='bold')
    axes[1, 1].set_title('Velocidad Total (Magnitud)', fontweight='bold')
    axes[1, 1].grid(True, alpha=0.3)

    fig.suptitle(title, fontsize=14, fontweight='bold')
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Grafico de velocidades guardado en: {save_path}")

    return fig


def print_summary_table(summary, title="RESUMEN DE SIMULACION"):
    """
    Imprime tabla resumen formateada de una simulación.

    Args:
        summary (dict): Diccionario de resumen (de simulator.get_summary())
        title (str): Título de la tabla
    """
    print("\n" + "="*70)
    print(title.center(70))
    print("="*70)

    print(f"{'Alcance total':<35} {summary['alcance_total']:>15.2f} m")
    print(f"{'Altura maxima':<35} {summary['altura_maxima']:>15.2f} m")
    print(f"{'Tiempo de vuelo':<35} {summary['tiempo_vuelo']:>15.2f} s")
    print(f"{'Desviacion lateral (Coriolis)':<35} {summary['desviacion_lateral']:>15.4f} m")
    print(f"{'Velocidad final (total)':<35} {summary['velocidad_final']:>15.2f} m/s")
    print(f"{'Velocidad final (horizontal)':<35} {summary['velocidad_impacto_horizontal']:>15.2f} m/s")
    print(f"{'Angulo de impacto':<35} {summary['angulo_impacto']:>15.2f} deg")

    x, y, z = summary['posicion_final']
    print(f"{'Posicion final':<35} ({x:.2f}, {y:.4f}, {z:.4f}) m")

    print("="*70 + "\n")


def create_comparison_plot(scenarios, save_path=None):
    """
    Crea un gráfico comparativo de múltiples escenarios.

    Args:
        scenarios (dict): Diccionario con escenarios (de simulator.compare_scenarios())
        save_path (str): Ruta para guardar

    Returns:
        matplotlib.figure.Figure: Objeto figura
    """
    fig = plt.figure(figsize=(16, 6))

    # Subplot 1: Trayectorias 3D
    ax1 = fig.add_subplot(121, projection='3d')

    colors_map = {
        'vacio': 'blue',
        'con_drag': 'red',
        'completo': 'green'
    }

    labels_map = {
        'vacio': 'Vacio (sin fuerzas)',
        'con_drag': 'Con resistencia aire',
        'completo': 'Completo (Drag + Coriolis)'
    }

    for key, scenario in scenarios.items():
        states = scenario['states']
        x, y, z = states[:, 0], states[:, 1], states[:, 2]

        ax1.plot(x, y, z, color=colors_map.get(key, 'gray'),
                linewidth=2, label=labels_map.get(key, key), alpha=0.8)
        ax1.scatter([x[-1]], [y[-1]], [z[-1]], c=colors_map.get(key, 'gray'),
                   s=100, marker='X', edgecolors='black', linewidths=1.5)

    ax1.set_xlabel('X (m)', fontweight='bold')
    ax1.set_ylabel('Y (m)', fontweight='bold')
    ax1.set_zlabel('Z (m)', fontweight='bold')
    ax1.set_title('Comparacion 3D', fontsize=12, fontweight='bold')
    ax1.legend(fontsize=9)
    ax1.grid(True, alpha=0.3)

    # Subplot 2: Comparación de métricas
    ax2 = fig.add_subplot(122)

    metrics = ['alcance_total', 'altura_maxima', 'tiempo_vuelo']
    metric_labels = ['Alcance\n(m)', 'Altura Max\n(m)', 'Tiempo\n(s)']

    x_pos = np.arange(len(metrics))
    width = 0.25

    for i, (key, scenario) in enumerate(scenarios.items()):
        values = [scenario['summary'][m] for m in metrics]
        # Normalizar para visualización
        if key == 'vacio':
            reference = values.copy()

        offset = (i - 1) * width
        bars = ax2.bar(x_pos + offset, values, width,
                      label=labels_map.get(key, key),
                      color=colors_map.get(key, 'gray'), alpha=0.7)

        # Agregar valores en las barras
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.0f}', ha='center', va='bottom', fontsize=8)

    ax2.set_ylabel('Valor', fontweight='bold')
    ax2.set_title('Comparacion de Metricas', fontsize=12, fontweight='bold')
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(metric_labels)
    ax2.legend(fontsize=9)
    ax2.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Grafico comparativo guardado en: {save_path}")

    return fig


# ============================================================================
# CÓDIGO DE PRUEBA
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("PRUEBAS DEL MODULO DE VISUALIZACION")
    print("="*70)

    from src.simulator import BallisticSimulator

    # Crear simulador
    sim = BallisticSimulator(mass=1.0, diameter=0.1, cd=0.47, latitude=45)

    # Test 1: Gráfico 3D simple
    print("\nTest 1: Grafico 3D de una trayectoria")
    print("-"*70)
    times, states = sim.simulate_from_angle(v0=150, elevation_deg=45, dt=0.01)
    summary = sim.get_summary()

    fig1 = plot_trajectory_3d(states, title="Trayectoria Balistica 3D - Test")
    print("[OK] Grafico 3D generado")

    # Test 2: Proyecciones 2D
    print("\nTest 2: Proyecciones 2D")
    print("-"*70)
    fig2 = plot_projections(states, title="Proyecciones 2D - Test")
    print("[OK] Proyecciones 2D generadas")

    # Test 3: Componentes de velocidad
    print("\nTest 3: Componentes de velocidad")
    print("-"*70)
    fig3 = plot_velocity_components(times, states, title="Analisis de Velocidad")
    print("[OK] Grafico de velocidades generado")

    # Test 4: Tabla resumen
    print("\nTest 4: Tabla resumen")
    print("-"*70)
    print_summary_table(summary, title="RESUMEN - PRUEBA VISUALIZACION")
    print("[OK] Tabla impresa")

    # Test 5: Comparación de escenarios
    print("\nTest 5: Comparacion de escenarios")
    print("-"*70)
    initial = [0, 0, 0, 106.07, 0, 106.07]  # 150 m/s a 45°
    scenarios = sim.compare_scenarios(initial, dt=0.01)

    fig4 = create_comparison_plot(scenarios)
    print("[OK] Grafico comparativo generado")

    # Test 6: Múltiples trayectorias en un gráfico
    print("\nTest 6: Multiples trayectorias")
    print("-"*70)

    states_list = []
    labels = []

    for angle in [30, 45, 60]:
        t, s = sim.simulate_from_angle(v0=100, elevation_deg=angle,
                                      include_drag=True, include_coriolis=False)
        states_list.append(s)
        labels.append(f'{angle} grados')

    fig5 = plot_trajectory_3d(states_list,
                             title="Comparacion de Angulos de Lanzamiento",
                             labels=labels,
                             colors=['blue', 'red', 'green'])
    print("[OK] Grafico con multiples trayectorias")

    print("\n" + "="*70)
    print("[OK] TODAS LAS PRUEBAS DE VISUALIZACION COMPLETADAS")
    print("="*70)
    print("\nNOTA: Cierre las ventanas de graficos para continuar...")

    plt.show()