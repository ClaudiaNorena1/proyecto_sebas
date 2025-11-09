"""
test_integrator.py
==================
Tests unitarios para el módulo integrator.
"""

import numpy as np
import sys
import os

# Agregar directorio padre al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.integrator import rk4_step, derivatives, validate_free_fall, validate_projectile_motion
from src.physics import PhysicsConstants


def test_rk4_single_step():
    """Test de un solo paso RK4"""
    print("Test: Paso simple RK4...")

    const = PhysicsConstants(mass=1.0, area=0.01, cd=0.47)
    state = np.array([0, 0, 0, 0, 0, 0])  # Reposo

    new_state = rk4_step(state, 0.01, derivatives, const, False, False)

    # Después de 0.01s en caída libre, z debería ser aproximadamente -0.00049m
    expected_z = -0.5 * 9.81 * 0.01**2
    error = abs(new_state[2] - expected_z)

    assert error < 1e-6, f"Error en caida libre: {error}"
    print("[OK] Paso simple RK4")


def test_free_fall_accuracy():
    """Test de precisión en caída libre"""
    print("Test: Precision en caida libre...")

    max_error, _, _, _ = validate_free_fall(dt=0.01, t_max=2.0)

    assert max_error < 0.01, f"Error muy grande: {max_error}m"
    print(f"[OK] Caida libre - Error maximo: {max_error:.6f}m")


def test_projectile_accuracy():
    """Test de precisión en tiro parabólico"""
    print("Test: Precision en tiro parabolico...")

    range_sim, range_theory, error_pct = validate_projectile_motion(
        v0=100, angle_deg=45, dt=0.01
    )

    assert error_pct < 1.0, f"Error muy grande: {error_pct}%"
    print(f"[OK] Tiro parabolico - Error: {error_pct:.4f}%")


def test_energy_conservation():
    """Test de conservación de energía (sin resistencia)"""
    print("Test: Conservacion de energia...")

    from src.physics import kinetic_energy

    const = PhysicsConstants(mass=1.0, area=0.01, cd=0.47)

    # Lanzar hacia arriba
    initial = np.array([0, 0, 0, 0, 0, 50])

    # Simular varios pasos sin drag
    state = initial.copy()
    initial_KE = kinetic_energy(state[3:6], const.mass)
    initial_PE = const.mass * const.G * state[2]
    initial_E = initial_KE + initial_PE

    for _ in range(100):
        state = rk4_step(state, 0.01, derivatives, const, False, False)

    final_KE = kinetic_energy(state[3:6], const.mass)
    final_PE = const.mass * const.G * state[2]
    final_E = final_KE + final_PE

    energy_error = abs(final_E - initial_E) / initial_E * 100

    assert energy_error < 0.1, f"Energia no conservada: {energy_error}%"
    print(f"[OK] Energia conservada - Error: {energy_error:.4f}%")


def test_derivatives_dimensions():
    """Test de dimensiones del vector de derivadas"""
    print("Test: Dimensiones correctas...")

    const = PhysicsConstants(mass=1.0, area=0.01, cd=0.47)
    state = np.array([0, 0, 0, 10, 10, 10])

    derivs = derivatives(state, const, True, True)

    assert derivs.shape == (6,), f"Dimension incorrecta: {derivs.shape}"
    assert np.allclose(derivs[0:3], state[3:6]), "Derivadas de posicion incorrectas"
    print("[OK] Dimensiones correctas")


if __name__ == "__main__":
    print("="*70)
    print("EJECUTANDO TESTS UNITARIOS DEL INTEGRADOR")
    print("="*70 + "\n")

    try:
        test_rk4_single_step()
        test_free_fall_accuracy()
        test_projectile_accuracy()
        test_energy_conservation()
        test_derivatives_dimensions()

        print("\n" + "="*70)
        print("[OK] TODOS LOS TESTS PASARON EXITOSAMENTE")
        print("="*70)

    except AssertionError as e:
        print(f"\n[ERROR] Test fallo: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Error inesperado: {e}")
        sys.exit(1)