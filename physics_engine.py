"""
Physics Engine
Handles particle physics simulation
"""

import numpy as np

class PhysicsEngine:
    """Manages physics for particles"""

    def __init__(self):
        self.gravity = np.array([0.0, -9.81, 0.0])
        self.wind = np.array([0.0, 0.0, 0.0])
        self.damping = 0.95
        self.drag_coefficient = 0.1

    def apply_forces(self, particles, delta_time):
        """Apply physics forces to particles"""
        active = particles['lifetime'] > 0

        if np.any(active):
            # Apply gravity
            gravity_force = self.gravity * particles['gravity_scale'][active]
            particles['velocity'][active] += gravity_force[:, np.newaxis] * delta_time

            # Apply wind
            particles['velocity'][active] += self.wind * delta_time

            # Apply damping
            particles['velocity'][active] *= self.damping

            # Update position
            particles['position'][active] += particles['velocity'][active] * delta_time

            # Apply drag
            speed = np.linalg.norm(particles['velocity'][active], axis=1)
            drag_force = speed ** 2 * self.drag_coefficient
            drag_unit = np.divide(particles['velocity'][active],
                                 np.maximum(speed[:, np.newaxis], 0.001))
            particles['velocity'][active] -= drag_unit * drag_force[:, np.newaxis] * delta_time

    def set_wind(self, wind_vector):
        """Set wind force"""
        self.wind = wind_vector.copy()

    def set_gravity(self, gravity):
        """Set gravity"""
        self.gravity = gravity.copy()

    def set_damping(self, damping):
        """Set velocity damping"""
        self.damping = np.clip(damping, 0.0, 1.0)

class CollisionHandler:
    """Handle particle collisions"""

    @staticmethod
    def check_ground_collision(particles, ground_level=0.0):
        """Check collision with ground plane"""
        active = particles['lifetime'] > 0
        below_ground = particles['position'][active, 1] < ground_level

        if np.any(below_ground):
            # Bounce particles
            particles['position'][active][below_ground, 1] = ground_level
            particles['velocity'][active][below_ground, 1] *= -0.5  # Bounce with damping

    @staticmethod
    def check_sphere_collision(particles, sphere_center, sphere_radius):
        """Check collision with sphere"""
        active = particles['lifetime'] > 0

        distances = np.linalg.norm(
            particles['position'][active] - sphere_center,
            axis=1
        )

        colliding = distances < sphere_radius

        if np.any(colliding):
            # Push particles out of sphere
            normals = (particles['position'][active][colliding] - sphere_center)
            normals = normals / np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 0.001)

            particles['position'][active][colliding] = (
                sphere_center + normals * sphere_radius
            )

            # Reflect velocity
            particles['velocity'][active][colliding] = (
                particles['velocity'][active][colliding] * 0.5
            )
