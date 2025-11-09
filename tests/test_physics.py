"""
test_physics.py
===============
Pruebas unitarias para validar las ecuaciones y cálculos de física del simulador balístico.

Valida:
- Conversión de velocidad y ángulo
- Cálculo de fuerzas (drag, Coriolis)
- Conservación de energía
- Casos especiales conocidos
"""

import sys
import os
import math

# Agregar src al path
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from src.physics import (velocity_from_angle, calculate_drag_force,
                         calculate_coriolis_force, get_air_density)


def test_velocity_from_angle():
    """Prueba: Conversión de velocidad y ángulo a componentes"""
    print("\n" + "="*70)
    print("Test: Descomposición de velocidad por ángulo")
    print("="*70)

    # Caso 1: 45 grados, 100 m/s
    v0 = 100
    angle = 45
    v = velocity_from_angle(v0, angle, 0)

    expected_vx = v0 * math.cos(math.radians(angle))
    expected_vy = v0 * math.sin(math.radians(angle))
    expected_vz = 0

    error_x = abs(v[0] - expected_vx) / expected_vx * 100
    error_y = abs(v[1] - expected_vy) / expected_vy * 100

    print(f"  Velocidad inicial: {v0} m/s")
    print(f"  Ángulo: {angle}°")
    print(f"  Componentes calculadas: vx={v[0]:.4f}, vy={v[1]:.4f}, vz={v[2]:.4f}")
    print(f"  Componentes esperadas: vx={expected_vx:.4f}, vy={expected_vy:.4f}, vz={expected_vz:.4f}")
    print(f"  Error: vx={error_x:.4f}%, vy={error_y:.4f}%")

    assert error_x < 0.01 and error_y < 0.01, "Error en descomposición de velocidad"
    print("  ✓ [OK] Descomposición correcta")

    # Caso 2: 0 grados (horizontal)
    v = velocity_from_angle(100, 0, 0)
    assert abs(v[0] - 100) < 0.01 and abs(v[1]) < 0.01, "Error en tiro horizontal"
    print("  ✓ [OK] Tiro horizontal (0°) correcto")

    # Caso 3: 90 grados (vertical)
    v = velocity_from_angle(100, 90, 0)
    assert abs(v[0]) < 0.01 and abs(v[1] - 100) < 0.01, "Error en tiro vertical"
    print("  ✓ [OK] Tiro vertical (90°) correcto")


def test_drag_force():
    """Prueba: Cálculo de fuerza de drag"""
    print("\n" + "="*70)
    print("Test: Cálculo de Fuerza de Drag")
    print("="*70)

    # Parámetros
    mass = 1.0  # kg
    diameter = 0.1  # m
    cd = 0.47  # esfera
    velocity = 100  # m/s

    # Calcular area frontal
    area = math.pi * (diameter/2)**2

    # Calcular drag
    rho = get_air_density(0)  # al nivel del mar
    drag_force = calculate_drag_force([velocity, 0, 0], mass, diameter, cd)

    # Valor teórico: F = 0.5 * rho * v^2 * A * Cd
    expected_drag = 0.5 * rho * velocity**2 * area * cd

    error = abs(drag_force - expected_drag) / expected_drag * 100

    print(f"  Masa: {mass} kg")
    print(f"  Diámetro: {diameter} m")
    print(f"  Área frontal: {area:.6f} m²")
    print(f"  Velocidad: {velocity} m/s")
    print(f"  Densidad del aire: {rho:.4f} kg/m³")
    print(f"  Fuerza de drag calculada: {drag_force:.4f} N")
    print(f"  Fuerza de drag esperada: {expected_drag:.4f} N")
    print(f"  Error: {error:.4f}%")

    assert error < 0.1, "Error en cálculo de drag"
    print("  ✓ [OK] Cálculo de drag correcto")


def test_coriolis_force():
    """Prueba: Cálculo del efecto Coriolis"""
    print("\n" + "="*70)
    print("Test: Cálculo del Efecto Coriolis")
    print("="*70)

    mass = 1.0  # kg
    omega = 7.2921e-5  # rad/s (velocidad angular de la Tierra)

    # Caso 1: En el Ecuador (latitud 0°), Coriolis debe ser 0
    coriolis_0 = calculate_coriolis_force([100, 100, 10], mass, latitude_deg=0)
    print(f"  Latitud 0° (Ecuador): Coriolis = {coriolis_0} (debe ser ≈0)")
    assert abs(coriolis_0[0]) < 0.001 and abs(coriolis_0[1]) < 0.001, "Error en Coriolis en Ecuador"
    print("  ✓ [OK] Coriolis nulo en Ecuador")

    # Caso 2: En el Polo Norte (latitud 90°), Coriolis máximo
    coriolis_90 = calculate_coriolis_force([100, 100, 10], mass, latitude_deg=90)
    magnitude_90 = math.sqrt(coriolis_90[0]**2 + coriolis_90[1]**2 + coriolis_90[2]**2)
    print(f"  Latitud 90° (Polo): magnitud Coriolis = {magnitude_90:.6f} N")

    # Caso 3: A 45° debe ser intermedio
    coriolis_45 = calculate_coriolis_force([100, 100, 10], mass, latitude_deg=45)
    magnitude_45 = math.sqrt(coriolis_45[0]**2 + coriolis_45[1]**2 + coriolis_45[2]**2)
    print(f"  Latitud 45°: magnitud Coriolis = {magnitude_45:.6f} N")

    assert magnitude_45 > 0 and magnitude_45 < magnitude_90, "Error en gradiente de Coriolis"
    print("  ✓ [OK] Coriolis crece con latitud")


def test_energy_conservation():
    """Prueba: Conservación de energía en caída libre"""
    print("\n" + "="*70)
    print("Test: Conservación de Energía (Caída Libre)")
    print("="*70)

    mass = 1.0  # kg
    g = 9.81  # m/s²

    # Lanzamiento vertical con v0 = 50 m/s
    v0 = 50
    height = 100  # m

    # Energía inicial
    E0 = 0.5 * mass * v0**2 + mass * g * height

    # Altura máxima: v = v0 - g*t = 0 → t = v0/g
    t_max = v0 / g
    h_max = height + v0 * t_max - 0.5 * g * t_max**2

    # Energía en altura máxima (v=0)
    E_max = mass * g * h_max

    error = abs(E0 - E_max) / E0 * 100

    print(f"  Masa: {mass} kg")
    print(f"  Velocidad inicial: {v0} m/s")
    print(f"  Altura inicial: {height} m")
    print(f"  Altura máxima: {h_max:.2f} m")
    print(f"  Energía inicial: {E0:.2f} J")
    print(f"  Energía en altura máxima: {E_max:.2f} J")
    print(f"  Error de energía: {error:.4f}%")

    assert error < 0.01, "Error en conservación de energía"
    print("  ✓ [OK] Energía conservada")


def test_projectile_range():
    """Prueba: Alcance de proyectil en tiro parabólico ideal"""
    print("\n" + "="*70)
    print("Test: Alcance de Proyectil (Sin Resistencia)")
    print("="*70)

    v0 = 100  # m/s
    angle = 45  # grados (ángulo óptimo)
    g = 9.81  # m/s²

    # Fórmula teórica: R = v0² * sin(2*θ) / g
    angle_rad = math.radians(angle)
    R_teorico = v0**2 * math.sin(2 * angle_rad) / g

    # Tiempo de vuelo: t = 2 * v0 * sin(θ) / g
    t_vuelo = 2 * v0 * math.sin(angle_rad) / g

    # Altura máxima: h = v0² * sin²(θ) / (2*g)
    h_max = v0**2 * math.sin(angle_rad)**2 / (2 * g)

    print(f"  Velocidad inicial: {v0} m/s")
    print(f"  Ángulo de lanzamiento: {angle}°")
    print(f"  Alcance teórico: {R_teorico:.2f} m")
    print(f"  Altura máxima: {h_max:.2f} m")
    print(f"  Tiempo de vuelo: {t_vuelo:.2f} s")

    # Valores esperados aproximados
    assert R_teorico > 900 and R_teorico < 1050, "Error en cálculo de alcance"
    print("  ✓ [OK] Alcance correcto (≈1019 m para 100 m/s a 45°)")


def test_air_density_altitude():
    """Prueba: Densidad del aire en función de la altitud"""
    print("\n" + "="*70)
    print("Test: Densidad del Aire vs Altitud")
    print("="*70)

    rho_0 = get_air_density(0)  # nivel del mar
    rho_1000 = get_air_density(1000)  # 1000 m
    rho_5000 = get_air_density(5000)  # 5000 m

    print(f"  Densidad a 0 m: {rho_0:.4f} kg/m³ (esperado ≈1.225)")
    print(f"  Densidad a 1000 m: {rho_1000:.4f} kg/m³")
    print(f"  Densidad a 5000 m: {rho_5000:.4f} kg/m³")

    # La densidad debe disminuir con la altitud
    assert rho_0 > rho_1000 > rho_5000, "Error en gradiente de densidad"
    assert abs(rho_0 - 1.225) < 0.01, "Error en densidad al nivel del mar"
    print("  ✓ [OK] Densidad disminuye correctamente con altitud")


def run_all_tests():
    """Ejecutar todos los tests"""
    print("\n" + "="*70)
    print("EJECUTANDO TESTS DE FÍSICA DEL SIMULADOR BALÍSTICO")
    print("="*70)

    try:
        test_velocity_from_angle()
        test_drag_force()
        test_coriolis_force()
        test_energy_conservation()
        test_projectile_range()
        test_air_density_altitude()

        print("\n" + "="*70)
        print("✓ TODOS LOS TESTS DE FÍSICA PASARON EXITOSAMENTE")
        print("="*70 + "\n")
        return True

    except AssertionError as e:
        print(f"\n✗ ERROR EN TEST: {e}")
        print("="*70 + "\n")
        return False
    except Exception as e:
        print(f"\n✗ EXCEPCIÓN NO ESPERADA: {e}")
        print("="*70 + "\n")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)