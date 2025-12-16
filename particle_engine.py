"""
Particle Engine
Core particle system with emitter management
"""

import numpy as np
from dataclasses import dataclass
from typing import Dict, List

@dataclass
class Emitter:
    """Particle emitter definition"""
    position: np.ndarray
    emission_rate: int
    lifetime: float
    spread_angle: float
    initial_speed: float
    color: np.ndarray = None
    size: float = 5.0
    gravity_scale: float = 1.0
    is_active: bool = True
    age: float = 0.0

    def __post_init__(self):
        if self.color is None:
            self.color = np.array([1.0, 1.0, 1.0])

class ParticleEngine:
    """Manages particle system and emitters"""

    def __init__(self, max_particles=500000):
        self.max_particles = max_particles
        self.particles = self._initialize_particles(max_particles)
        self.emitters: List[Emitter] = []
        self.total_particles_spawned = 0
        self.particle_index = 0

    def _initialize_particles(self, count):
        """Initialize particle data arrays"""
        return {
            'position': np.zeros((count, 3), dtype=np.float32),
            'velocity': np.zeros((count, 3), dtype=np.float32),
            'color': np.zeros((count, 4), dtype=np.float32),
            'size': np.zeros(count, dtype=np.float32),
            'lifetime': np.zeros(count, dtype=np.float32),
            'max_lifetime': np.zeros(count, dtype=np.float32),
            'gravity_scale': np.zeros(count, dtype=np.float32),
        }

    def add_emitter(self, emitter: Emitter):
        """Add emitter to system"""
        self.emitters.append(emitter)

    def remove_emitter(self, emitter: Emitter):
        """Remove emitter from system"""
        if emitter in self.emitters:
            self.emitters.remove(emitter)

    def spawn_particle(self, emitter: Emitter):
        """Spawn single particle from emitter"""
        if self.particle_index >= self.max_particles:
            self.particle_index = 0  # Wrap around

        # Random spread
        angle = np.random.uniform(-emitter.spread_angle/2, emitter.spread_angle/2)
        angle_rad = np.radians(angle)

        # Initial velocity
        velocity = np.array([
            np.sin(angle_rad) * emitter.initial_speed,
            np.cos(angle_rad) * emitter.initial_speed,
            0.0
        ])

        # Alpha based on lifetime
        alpha = 1.0

        # Set particle data
        idx = self.particle_index
        self.particles['position'][idx] = emitter.position.copy()
        self.particles['velocity'][idx] = velocity
        self.particles['color'][idx] = np.append(emitter.color, alpha)
        self.particles['size'][idx] = emitter.size
        self.particles['lifetime'][idx] = emitter.lifetime
        self.particles['max_lifetime'][idx] = emitter.lifetime
        self.particles['gravity_scale'][idx] = emitter.gravity_scale

        self.particle_index = (self.particle_index + 1) % self.max_particles
        self.total_particles_spawned += 1

    def update(self, delta_time):
        """Update particle system"""
        # Update emitters and spawn particles
        for emitter in self.emitters:
            if emitter.is_active:
                emitter.age += delta_time

                # Spawn particles
                particles_to_spawn = int(emitter.emission_rate * delta_time)
                for _ in range(particles_to_spawn):
                    if self.total_particles_spawned < self.max_particles * 10:
                        self.spawn_particle(emitter)

        # Update particle lifetime and properties
        active = self.particles['lifetime'] > 0
        self.particles['lifetime'][active] -= delta_time

        # Update alpha based on lifetime
        max_lifetime = self.particles['max_lifetime']
        lifetime = self.particles['lifetime']
        lifetime_ratio = np.divide(lifetime, max_lifetime,
                                  where=max_lifetime > 0, out=np.ones_like(lifetime))

        # Fade out particles
        self.particles['color'][:, 3] = np.clip(lifetime_ratio * 1.5, 0, 1)

    def clear(self):
        """Clear all particles"""
        self.particles = self._initialize_particles(self.max_particles)
        self.particle_index = 0
        self.total_particles_spawned = 0

class ParticlePool:
    """Optimized particle pool for memory efficiency"""

    def __init__(self, size=500000):
        self.size = size
        self.available = list(range(size))
        self.used = set()

    def acquire(self):
        """Get available particle index"""
        if self.available:
            idx = self.available.pop(0)
            self.used.add(idx)
            return idx
        return None

    def release(self, idx):
        """Return particle index to pool"""
        if idx in self.used:
            self.used.remove(idx)
            self.available.append(idx)

    def reset(self):
        """Reset pool"""
        self.available = list(range(self.size))
        self.used.clear()
