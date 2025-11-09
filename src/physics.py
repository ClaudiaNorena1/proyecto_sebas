"""
physics.py
==========
Módulo que contiene todas las ecuaciones físicas del modelo balístico.

Incluye:
- Constantes físicas
- Cálculo de fuerzas (arrastre, Coriolis)
- Cálculo de aceleraciones
"""

import numpy as np


class PhysicsConstants:
    """
    Clase que almacena constantes físicas y parámetros del proyectil.

    Attributes:
        G (float): Aceleración gravitacional (m/s²)
        RHO_AIR (float): Densidad del aire al nivel del mar (kg/m³)
        OMEGA_EARTH (float): Velocidad angular de la Tierra (rad/s)
        mass (float): Masa del proyectil (kg)
        area (float): Área transversal del proyectil (m²)
        cd (float): Coeficiente de arrastre (adimensional)
        latitude (float): Latitud del lanzamiento (radianes)
        omega_vector (ndarray): Vector velocidad angular Ω de la Tierra
    """

    # Constantes universales
    G = 9.81  # m/s²
    RHO_AIR = 1.225  # kg/m³ (nivel del mar, 15°C)
    OMEGA_EARTH = 7.2921e-5  # rad/s

    def __init__(self, mass, area, cd, latitude=0):
        """
        Inicializa parámetros del proyectil y del entorno.

        Args:
            mass (float): Masa del proyectil en kg
            area (float): Área transversal en m²
            cd (float): Coeficiente de arrastre (típico: 0.47 para esfera)
            latitude (float): Latitud en grados (default: 0 = ecuador)
        """
        self.mass = mass
        self.area = area
        self.cd = cd
        self.latitude = np.radians(latitude)

        # Vector velocidad angular de la Tierra en el sistema de coordenadas local
        # Ω = [0, ω·cos(λ), ω·sin(λ)]
        self.omega_vector = np.array([
            0,
            self.OMEGA_EARTH * np.cos(self.latitude),
            self.OMEGA_EARTH * np.sin(self.latitude)
        ])

    def __repr__(self):
        """Representación legible de los parámetros"""
        return (f"PhysicsConstants(mass={self.mass}kg, area={self.area}m2, "
                f"cd={self.cd}, latitude={np.degrees(self.latitude)}deg)")


def drag_force(velocity, constants):
    """
    Calcula la fuerza de arrastre cuadrática del aire.

    La fuerza de arrastre se opone al movimiento y es proporcional al cuadrado
    de la velocidad:

    F_drag = -½ ρ Cd A |v| v

    Args:
        velocity (ndarray): Vector velocidad [vx, vy, vz] en m/s
        constants (PhysicsConstants): Parámetros físicos del problema

    Returns:
        ndarray: Vector fuerza de arrastre [Fx, Fy, Fz] en Newtons

    Note:
        Retorna vector cero si la velocidad es cero para evitar división por cero.
    """
    v_magnitude = np.linalg.norm(velocity)

    # Caso especial: velocidad cero (evita división por cero)
    if v_magnitude == 0:
        return np.zeros(3)

    # Coeficiente de arrastre: k = ½ ρ Cd A
    drag_coefficient = 0.5 * constants.RHO_AIR * constants.cd * constants.area

    # F = -k |v| v  (el signo negativo indica oposición al movimiento)
    return -drag_coefficient * v_magnitude * velocity


def coriolis_force(velocity, constants):
    """
    Calcula la fuerza de Coriolis debida a la rotación de la Tierra.

    La fuerza de Coriolis afecta objetos en movimiento sobre un sistema rotatorio:

    F_coriolis = -2m(Ω × v)

    Args:
        velocity (ndarray): Vector velocidad [vx, vy, vz] en m/s
        constants (PhysicsConstants): Parámetros físicos (incluye omega_vector)

    Returns:
        ndarray: Vector fuerza de Coriolis [Fx, Fy, Fz] en Newtons

    Note:
        En el hemisferio norte, desvía proyectiles hacia la derecha.
        En el hemisferio sur, desvía hacia la izquierda.
    """
    # F = -2m(Ω × v)
    return -2 * constants.mass * np.cross(constants.omega_vector, velocity)


def acceleration(state, constants, include_drag=True, include_coriolis=True):
    """
    Calcula la aceleración total del proyectil.

    Combina todas las fuerzas actuantes:
    - Gravedad (siempre presente)
    - Arrastre del aire (opcional)
    - Coriolis por rotación terrestre (opcional)

    Args:
        state (ndarray): Vector de estado [x, y, z, vx, vy, vz]
        constants (PhysicsConstants): Parámetros físicos
        include_drag (bool): Si True, incluye fuerza de arrastre
        include_coriolis (bool): Si True, incluye fuerza de Coriolis

    Returns:
        ndarray: Vector aceleración [ax, ay, az] en m/s²

    Note:
        La posición (state[0:3]) no se usa actualmente pero se incluye
        por compatibilidad con posibles extensiones (ej: variación de g con altura).
    """
    # Extraer velocidad del vector de estado
    velocity = state[3:6]

    # 1. Aceleración gravitacional (siempre presente)
    # a_g = [0, 0, -g]
    a_gravity = np.array([0, 0, -constants.G])

    # 2. Aceleración por arrastre
    if include_drag:
        F_drag = drag_force(velocity, constants)
        a_drag = F_drag / constants.mass
    else:
        a_drag = np.zeros(3)

    # 3. Aceleración por Coriolis
    if include_coriolis:
        F_coriolis = coriolis_force(velocity, constants)
        a_coriolis = F_coriolis / constants.mass
    else:
        a_coriolis = np.zeros(3)

    # Aceleración total
    return a_gravity + a_drag + a_coriolis


# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def velocity_from_angle(v0, elevation_deg, azimuth_deg=0):
    """
    Calcula componentes de velocidad inicial desde ángulos.

    Args:
        v0 (float): Velocidad inicial en m/s
        elevation_deg (float): Ángulo de elevación en grados (0-90)
        azimuth_deg (float): Ángulo azimutal en grados (0=Norte, 90=Este)

    Returns:
        ndarray: [vx, vy, vz] en m/s

    Example:
        >>> velocity_from_angle(100, 45, 0)
        array([70.71, 0., 70.71])
    """
    elev_rad = np.radians(elevation_deg)
    azim_rad = np.radians(azimuth_deg)

    vx = v0 * np.cos(elev_rad) * np.cos(azim_rad)
    vy = v0 * np.cos(elev_rad) * np.sin(azim_rad)
    vz = v0 * np.sin(elev_rad)

    return np.array([vx, vy, vz])


def kinetic_energy(velocity, mass):
    """
    Calcula energía cinética: KE = ½mv²

    Args:
        velocity (ndarray): Vector velocidad
        mass (float): Masa en kg

    Returns:
        float: Energía cinética en Joules
    """
    v_mag = np.linalg.norm(velocity)
    return 0.5 * mass * v_mag**2


# ============================================================================
# CÓDIGO DE PRUEBA
# ============================================================================

if __name__ == "__main__":
    print("="*60)
    print("PRUEBAS DEL MODULO PHYSICS")
    print("="*60)

    # Crear constantes de prueba
    const = PhysicsConstants(mass=1.0, area=0.01, cd=0.47, latitude=45)
    print(f"\n{const}\n")

    # Test 1: Arrastre con velocidad horizontal
    print("Test 1: Fuerza de arrastre")
    vel = np.array([100.0, 0.0, 0.0])
    F_drag = drag_force(vel, const)
    print(f"Velocidad: {vel} m/s")
    print(f"Fuerza arrastre: {F_drag} N")
    print(f"[OK] Arrastre opone movimiento: {F_drag[0] < 0}")

    # Test 2: Arrastre con velocidad cero
    print("\nTest 2: Arrastre con v=0")
    vel_zero = np.array([0.0, 0.0, 0.0])
    F_drag_zero = drag_force(vel_zero, const)
    print(f"Fuerza arrastre: {F_drag_zero} N")
    print(f"[OK] Arrastre es cero: {np.allclose(F_drag_zero, 0)}")

    # Test 3: Coriolis
    print("\nTest 3: Fuerza de Coriolis")
    vel = np.array([100.0, 0.0, 0.0])
    F_cor = coriolis_force(vel, const)
    print(f"Velocidad: {vel} m/s")
    print(f"Fuerza Coriolis: {F_cor} N")
    print(f"Latitud: 45 grados Norte")
    print(f"[OK] Coriolis no es cero: {not np.allclose(F_cor, 0)}")

    # Test 4: Aceleración total
    print("\nTest 4: Aceleracion total")
    state = np.array([0, 0, 0, 100, 0, 0])  # En origen, moviéndose en x
    a_total = acceleration(state, const, include_drag=True, include_coriolis=True)
    print(f"Estado: {state}")
    print(f"Aceleracion: {a_total} m/s2")
    print(f"[OK] Componente z negativa (gravedad): {a_total[2] < 0}")

    # Test 5: Conversión de ángulos
    print("\nTest 5: Velocidad desde angulos")
    v_comp = velocity_from_angle(100, 45, 0)
    print(f"v0=100 m/s, theta=45deg, phi=0deg")
    print(f"Componentes: {v_comp}")
    print(f"[OK] vx aprox igual a vz: {np.isclose(v_comp[0], v_comp[2])}")
    print(f"[OK] vy aprox igual a 0: {np.isclose(v_comp[1], 0)}")

    print("\n" + "="*60)
    print("[OK] TODAS LAS PRUEBAS COMPLETADAS")
    print("="*60)