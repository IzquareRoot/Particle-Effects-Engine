"""
Camera System
First-person camera for particle system navigation
"""

import numpy as np
import math

class FirstPersonCamera:
    """First-person camera for 3D visualization"""

    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height
        self.aspect_ratio = width / height

        # Camera state
        self.position = np.array([0.0, 5.0, 10.0], dtype=np.float32)
        self.target = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.up = np.array([0.0, 1.0, 0.0], dtype=np.float32)

        # View parameters
        self.fov = 45.0
        self.near_plane = 0.1
        self.far_plane = 1000.0

        # Movement
        self.move_speed = 10.0
        self.look_speed = 2.0
        self.pitch = 0.0
        self.yaw = 0.0

    def get_view_matrix(self):
        """Generate view matrix"""
        forward = self.target - self.position
        forward = forward / np.linalg.norm(forward)

        right = np.cross(forward, self.up)
        right = right / np.linalg.norm(right)

        up = np.cross(right, forward)
        up = up / np.linalg.norm(up)

        view = np.eye(4, dtype=np.float32)
        view[0, :3] = right
        view[1, :3] = up
        view[2, :3] = -forward
        view[0, 3] = -np.dot(right, self.position)
        view[1, 3] = -np.dot(up, self.position)
        view[2, 3] = np.dot(forward, self.position)

        return view.T

    def get_projection_matrix(self):
        """Generate perspective projection matrix"""
        f = 1.0 / math.tan(math.radians(self.fov) / 2.0)

        projection = np.zeros((4, 4), dtype=np.float32)
        projection[0, 0] = f / self.aspect_ratio
        projection[1, 1] = f
        projection[2, 2] = (self.far_plane + self.near_plane) / (self.near_plane - self.far_plane)
        projection[2, 3] = -1.0
        projection[3, 2] = (2.0 * self.far_plane * self.near_plane) / (self.near_plane - self.far_plane)

        return projection

    def move_forward(self, delta):
        """Move camera forward"""
        direction = self.target - self.position
        direction = direction / np.linalg.norm(direction)
        self.position += direction * delta * self.move_speed
        self.target += direction * delta * self.move_speed

    def move_right(self, delta):
        """Move camera right"""
        direction = self.target - self.position
        direction = direction / np.linalg.norm(direction)
        right = np.cross(direction, self.up)
        right = right / np.linalg.norm(right)
        self.position += right * delta * self.move_speed
        self.target += right * delta * self.move_speed

    def look_around(self, delta_pitch, delta_yaw):
        """Update camera look direction"""
        self.pitch += delta_pitch * self.look_speed
        self.yaw += delta_yaw * self.look_speed

        self.pitch = np.clip(self.pitch, -89.0, 89.0)

    def reset(self):
        """Reset camera to default"""
        self.position = np.array([0.0, 5.0, 10.0], dtype=np.float32)
        self.target = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.pitch = 0.0
        self.yaw = 0.0
