"""
Emitter Presets
Pre-configured emitter definitions for various effects
"""

import numpy as np
from particle_engine import Emitter

class EmitterPresets:
    """Collection of preset emitters"""

    @staticmethod
    def fire(position):
        """Fire effect"""
        emitter = Emitter(
            position=position,
            emission_rate=500,
            lifetime=1.5,
            spread_angle=30,
            initial_speed=8
        )
        emitter.color = np.array([1.0, 0.6, 0.0])
        emitter.size = 8
        emitter.gravity_scale = 0.5
        return emitter

    @staticmethod
    def smoke(position):
        """Smoke effect"""
        emitter = Emitter(
            position=position,
            emission_rate=200,
            lifetime=3.0,
            spread_angle=45,
            initial_speed=3
        )
        emitter.color = np.array([0.6, 0.6, 0.6])
        emitter.size = 12
        emitter.gravity_scale = 0.1
        return emitter

    @staticmethod
    def explosion(position):
        """Explosion effect"""
        emitter = Emitter(
            position=position,
            emission_rate=2000,
            lifetime=1.0,
            spread_angle=180,
            initial_speed=30
        )
        emitter.color = np.array([1.0, 0.8, 0.0])
        emitter.size = 6
        emitter.gravity_scale = 1.0
        return emitter

    @staticmethod
    def magic(position):
        """Magic effect"""
        emitter = Emitter(
            position=position,
            emission_rate=300,
            lifetime=2.0,
            spread_angle=60,
            initial_speed=5
        )
        emitter.color = np.array([0.8, 0.0, 1.0])
        emitter.size = 5
        emitter.gravity_scale = 0.0
        return emitter

    @staticmethod
    def rain(position):
        """Rain effect"""
        emitter = Emitter(
            position=np.array([0.0, 15.0, 0.0]),
            emission_rate=1000,
            lifetime=3.0,
            spread_angle=45,
            initial_speed=0.5
        )
        emitter.color = np.array([0.7, 0.9, 1.0])
        emitter.size = 3
        emitter.gravity_scale = 2.0
        return emitter

    @staticmethod
    def sparks(position):
        """Sparks effect"""
        emitter = Emitter(
            position=position,
            emission_rate=400,
            lifetime=1.2,
            spread_angle=120,
            initial_speed=15
        )
        emitter.color = np.array([1.0, 1.0, 0.0])
        emitter.size = 4
        emitter.gravity_scale = 1.0
        return emitter
