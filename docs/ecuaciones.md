# Modelo Matemático - Trayectoria Balística 3D

## Sistema de Coordenadas
- **x**: Dirección horizontal principal (alcance)
- **y**: Dirección lateral (afectada por Coriolis)
- **z**: Dirección vertical (altura)

## Sistema de Ecuaciones Diferenciales Ordinarias (EDO)

El movimiento del proyectil se describe mediante 6 EDOs de primer orden:

### Ecuaciones de posición:
```
dx/dt = vx
dy/dt = vy
dz/dt = vz
```

### Ecuaciones de velocidad:
```
dvx/dt = ax = (Fdrag_x + Fcoriolis_x) / m
dvy/dt = ay = (Fdrag_y + Fcoriolis_y) / m
dvz/dt = az = -g + (Fdrag_z + Fcoriolis_z) / m
```

## Fuerzas Implementadas

### 1. Gravedad
```
Fg = -mg k̂
a_gravity = [0, 0, -g]
donde g = 9.81 m/s²
```

### 2. Fuerza de Arrastre (Modelo Cuadrático)
```
F_drag = -½ ρ Cd A |v| v̂

Donde:
- ρ = 1.225 kg/m³ (densidad del aire al nivel del mar)
- Cd = coeficiente de arrastre (0.47 para esfera)
- A = área transversal del proyectil (πr²)
- |v| = magnitud de la velocidad
- v̂ = vector unitario de velocidad
```

En forma vectorial:
```
F_drag = -½ ρ Cd A |v| · v
```

### 3. Fuerza de Coriolis
```
F_coriolis = -2m(Ω × v)

Donde:
- Ω = vector velocidad angular de la Tierra
- v = velocidad del proyectil
- × = producto vectorial
```

Vector Ω en función de la latitud λ:
```
Ω = [0, ω cos(λ), ω sin(λ)]
donde ω = 7.2921 × 10⁻⁵ rad/s
```

## Método Numérico: Runge-Kutta 4º Orden (RK4)

Para resolver el sistema dy/dt = f(t,y):
```
k₁ = f(t, y)
k₂ = f(t + h/2, y + hk₁/2)
k₃ = f(t + h/2, y + hk₂/2)
k₄ = f(t + h, y + hk₃)

y(t+h) = y(t) + (h/6)(k₁ + 2k₂ + 2k₃ + k₄)
```

## Vector de Estado

El sistema se representa con un vector de estado de 6 componentes:
```
Y = [x, y, z, vx, vy, vz]ᵀ

dY/dt = [vx, vy, vz, ax, ay, az]ᵀ
```

## Condiciones Iniciales
```
Posición inicial: r₀ = [x₀, y₀, z₀]
Velocidad inicial: v₀ = [v₀cos(θ)cos(φ), v₀cos(θ)sin(φ), v₀sin(θ)]

Donde:
- v₀ = velocidad inicial
- θ = ángulo de elevación
- φ = ángulo azimutal (dirección horizontal)
```

## Criterio de Parada

La simulación termina cuando:
```
z < 0  (el proyectil toca el suelo)
o
t > t_max  (tiempo máximo de simulación)
```