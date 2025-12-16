"""
Real-Time Particle Effects Engine
Interactive particle system with multiple effect types
Main application entry point
"""

import sys
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QHBoxLayout,
                             QWidget, QVBoxLayout, QLabel, QSlider,
                             QPushButton, QComboBox, QGroupBox, QSpinBox)
from PyQt5.QtCore import Qt, QTimer, QPoint
from PyQt5.QtGui import QFont, QMouseEvent
import time

from particle_engine import ParticleEngine, Emitter
from physics_engine import PhysicsEngine
from camera_system import FirstPersonCamera
from rendering_engine import ParticleRenderer

class ParticleEffectsApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Real-Time Particle Effects Engine")
        self.setGeometry(100, 100, 1600, 900)
        self.setFocusPolicy(Qt.StrongFocus)

        # Initialize systems
        self.particle_engine = ParticleEngine(max_particles=500000)
        self.physics_engine = PhysicsEngine()
        self.camera = FirstPersonCamera(width=1280, height=720)
        self.renderer = ParticleRenderer()

        # UI Setup
        self.createUI()

        # Emitters
        self.emitters = {}
        self.current_emitter = None

        # Mouse state
        self.last_mouse_pos = QPoint()
        self.mouse_pressed = False

        # Render loop timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.render_loop)
        self.timer.start(16)  # ~60 FPS

        # Performance metrics
        self.frame_count = 0
        self.fps = 0.0
        self.last_time = time.time()

    def createUI(self):
        """Create user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout()

        # Left side: 3D Viewport
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        self.viewport_label = QLabel("Particle Effects Viewport\n(Click to spawn effects)")
        self.viewport_label.setStyleSheet("background-color: #0a0a0a; color: #00ff00; border: 2px solid #00ff00;")
        self.viewport_label.setFont(QFont("Courier", 11))
        self.viewport_label.setMinimumSize(1280, 720)
        self.viewport_label.mousePressEvent = self.on_viewport_click
        self.viewport_label.mouseMoveEvent = self.on_viewport_move
        left_layout.addWidget(self.viewport_label)
        left_widget.setLayout(left_layout)

        # Right side: Control panel
        right_widget = QWidget()
        right_layout = QVBoxLayout()

        # Effect selector
        effect_group = QGroupBox("Effect Type")
        effect_layout = QVBoxLayout()
        self.effect_combo = QComboBox()
        self.effect_options = {
            "Fire": self.create_fire_emitter,
            "Smoke": self.create_smoke_emitter,
            "Water Splash": self.create_water_emitter,
            "Explosion": self.create_explosion_emitter,
            "Magic": self.create_magic_emitter,
            "Rain": self.create_rain_emitter,
            "Sparks": self.create_sparks_emitter
        }
        self.effect_combo.addItems(self.effect_options.keys())
        self.effect_combo.currentTextChanged.connect(self.on_effect_changed)
        effect_layout.addWidget(self.effect_combo)
        effect_group.setLayout(effect_layout)
        right_layout.addWidget(effect_group)

        # Particle parameters
        param_group = QGroupBox("Particle Parameters")
        param_layout = QVBoxLayout()

        # Spawn rate
        param_layout.addWidget(QLabel("Spawn Rate (particles/frame):"))
        self.spawn_rate_spin = QSpinBox()
        self.spawn_rate_spin.setMinimum(1)
        self.spawn_rate_spin.setMaximum(10000)
        self.spawn_rate_spin.setValue(100)
        param_layout.addWidget(self.spawn_rate_spin)

        # Lifetime
        param_layout.addWidget(QLabel("Particle Lifetime (ms):"))
        self.lifetime_slider = QSlider(Qt.Horizontal)
        self.lifetime_slider.setMinimum(100)
        self.lifetime_slider.setMaximum(5000)
        self.lifetime_slider.setValue(2000)
        self.lifetime_label = QLabel("2000 ms")
        self.lifetime_slider.valueChanged.connect(lambda v: self.lifetime_label.setText(f"{v} ms"))
        param_layout.addWidget(self.lifetime_slider)
        param_layout.addWidget(self.lifetime_label)

        # Initial velocity
        param_layout.addWidget(QLabel("Initial Velocity (m/s):"))
        self.velocity_slider = QSlider(Qt.Horizontal)
        self.velocity_slider.setMinimum(1)
        self.velocity_slider.setMaximum(100)
        self.velocity_slider.setValue(20)
        self.velocity_label = QLabel("20 m/s")
        self.velocity_slider.valueChanged.connect(lambda v: self.velocity_label.setText(f"{v} m/s"))
        param_layout.addWidget(self.velocity_slider)
        param_layout.addWidget(self.velocity_label)

        # Size
        param_layout.addWidget(QLabel("Particle Size:"))
        self.size_slider = QSlider(Qt.Horizontal)
        self.size_slider.setMinimum(1)
        self.size_slider.setMaximum(50)
        self.size_slider.setValue(10)
        self.size_label = QLabel("10 pixels")
        self.size_slider.valueChanged.connect(lambda v: self.size_label.setText(f"{v} pixels"))
        param_layout.addWidget(self.size_slider)
        param_layout.addWidget(self.size_label)

        # Gravity
        param_layout.addWidget(QLabel("Gravity Strength:"))
        self.gravity_slider = QSlider(Qt.Horizontal)
        self.gravity_slider.setMinimum(0)
        self.gravity_slider.setMaximum(100)
        self.gravity_slider.setValue(50)
        self.gravity_label = QLabel("5.0 m/s²")
        self.gravity_slider.valueChanged.connect(self.update_gravity_label)
        param_layout.addWidget(self.gravity_slider)
        param_layout.addWidget(self.gravity_label)

        param_group.setLayout(param_layout)
        right_layout.addWidget(param_group)

        # Control buttons
        button_group = QGroupBox("Controls")
        button_layout = QVBoxLayout()

        self.start_button = QPushButton("Start Emitter")
        self.start_button.clicked.connect(self.start_emitter)
        button_layout.addWidget(self.start_button)

        self.stop_button = QPushButton("Stop Emitter")
        self.stop_button.clicked.connect(self.stop_emitter)
        button_layout.addWidget(self.stop_button)

        clear_button = QPushButton("Clear All")
        clear_button.clicked.connect(self.clear_particles)
        button_layout.addWidget(clear_button)

        button_group.setLayout(button_layout)
        right_layout.addWidget(button_group)

        # Statistics panel
        stats_group = QGroupBox("Statistics")
        stats_layout = QVBoxLayout()

        self.stats_label = QLabel(
            "FPS: 0\n"
            "Active Particles: 0\n"
            "Emitters: 0\n"
            "Total Spawned: 0\n"
            "GPU Memory: 0 MB"
        )
        self.stats_label.setFont(QFont("Courier", 9))
        stats_layout.addWidget(self.stats_label)
        stats_group.setLayout(stats_layout)
        right_layout.addWidget(stats_group)

        # Instructions
        instructions_group = QGroupBox("Instructions")
        instructions_layout = QVBoxLayout()
        instructions_text = QLabel(
            "• Click on viewport to spawn effect\n"
            "• Select effect type from dropdown\n"
            "• Adjust parameters with sliders\n"
            "• Click 'Start' to begin emission\n"
            "• Use 'Clear All' to reset"
        )
        instructions_text.setFont(QFont("Courier", 9))
        instructions_layout.addWidget(instructions_text)
        instructions_group.setLayout(instructions_layout)
        right_layout.addWidget(instructions_group)

        right_layout.addStretch()
        right_widget.setLayout(right_layout)

        main_layout.addWidget(left_widget, 4)
        main_layout.addWidget(right_widget, 1)
        central_widget.setLayout(main_layout)

    def update_gravity_label(self, value):
        """Update gravity label"""
        gravity = value / 10.0
        self.gravity_label.setText(f"{gravity:.1f} m/s²")
        self.physics_engine.gravity = np.array([0.0, -gravity, 0.0])

    def on_effect_changed(self, effect_name):
        """Handle effect type change"""
        if effect_name in self.effect_options:
            self.current_emitter = None

    def on_viewport_click(self, event):
        """Handle viewport click to spawn effect"""
        if event.button() == Qt.LeftButton:
            # Get normalized coordinates (0-1)
            x = event.x() / self.viewport_label.width()
            y = event.y() / self.viewport_label.height()
            position = np.array([x * 10 - 5, 5 - y * 10, 0.0])

            self.spawn_effect(position)
            self.mouse_pressed = True

    def on_viewport_move(self, event):
        """Handle viewport mouse move"""
        self.last_mouse_pos = event.pos()

    def spawn_effect(self, position):
        """Spawn selected effect at position"""
        effect_name = self.effect_combo.currentText()
        if effect_name in self.effect_options:
            emitter = self.effect_options[effect_name](position)
            if emitter:
                self.particle_engine.add_emitter(emitter)
                self.current_emitter = emitter

    def create_fire_emitter(self, position):
        """Create fire effect emitter"""
        emitter = Emitter(
            position=position,
            emission_rate=self.spawn_rate_spin.value(),
            lifetime=self.lifetime_slider.value() / 1000.0,
            spread_angle=30.0,
            initial_speed=self.velocity_slider.value()
        )
        emitter.color = np.array([1.0, 0.5, 0.0])
        emitter.size = self.size_slider.value()
        return emitter

    def create_smoke_emitter(self, position):
        """Create smoke effect emitter"""
        emitter = Emitter(
            position=position,
            emission_rate=self.spawn_rate_spin.value() // 2,
            lifetime=self.lifetime_slider.value() / 1000.0,
            spread_angle=45.0,
            initial_speed=self.velocity_slider.value() * 0.5
        )
        emitter.color = np.array([0.5, 0.5, 0.5])
        emitter.size = self.size_slider.value() * 1.5
        emitter.gravity_scale = 0.1
        return emitter

    def create_water_emitter(self, position):
        """Create water splash emitter"""
        emitter = Emitter(
            position=position,
            emission_rate=self.spawn_rate_spin.value(),
            lifetime=self.lifetime_slider.value() / 1000.0,
            spread_angle=90.0,
            initial_speed=self.velocity_slider.value()
        )
        emitter.color = np.array([0.3, 0.6, 1.0])
        emitter.size = self.size_slider.value() * 0.8
        emitter.gravity_scale = 1.5
        return emitter

    def create_explosion_emitter(self, position):
        """Create explosion effect emitter"""
        emitter = Emitter(
            position=position,
            emission_rate=self.spawn_rate_spin.value() * 2,
            lifetime=self.lifetime_slider.value() / 1000.0,
            spread_angle=180.0,
            initial_speed=self.velocity_slider.value() * 2
        )
        emitter.color = np.array([1.0, 0.8, 0.0])
        emitter.size = self.size_slider.value() * 1.2
        return emitter

    def create_magic_emitter(self, position):
        """Create magic effect emitter"""
        emitter = Emitter(
            position=position,
            emission_rate=self.spawn_rate_spin.value() // 2,
            lifetime=self.lifetime_slider.value() / 1000.0,
            spread_angle=60.0,
            initial_speed=self.velocity_slider.value()
        )
        emitter.color = np.array([0.8, 0.0, 1.0])
        emitter.size = self.size_slider.value()
        emitter.gravity_scale = 0.0
        return emitter

    def create_rain_emitter(self, position):
        """Create rain effect emitter"""
        emitter = Emitter(
            position=np.array([0.0, 10.0, 0.0]),
            emission_rate=self.spawn_rate_spin.value() * 5,
            lifetime=2.0,
            spread_angle=30.0,
            initial_speed=0.5
        )
        emitter.color = np.array([0.7, 0.9, 1.0])
        emitter.size = self.size_slider.value() * 0.5
        emitter.gravity_scale = 2.0
        return emitter

    def create_sparks_emitter(self, position):
        """Create sparks effect emitter"""
        emitter = Emitter(
            position=position,
            emission_rate=self.spawn_rate_spin.value(),
            lifetime=self.lifetime_slider.value() / 1000.0,
            spread_angle=120.0,
            initial_speed=self.velocity_slider.value() * 1.5
        )
        emitter.color = np.array([1.0, 1.0, 0.0])
        emitter.size = self.size_slider.value() * 0.6
        return emitter

    def start_emitter(self):
        """Start particle emission"""
        if self.current_emitter:
            self.current_emitter.is_active = True

    def stop_emitter(self):
        """Stop particle emission"""
        if self.current_emitter:
            self.current_emitter.is_active = False

    def clear_particles(self):
        """Clear all particles"""
        self.particle_engine.clear()

    def render_loop(self):
        """Main render loop"""
        current_time = time.time()
        delta_time = current_time - self.last_time
        self.last_time = current_time

        # Update particles
        self.particle_engine.update(delta_time)

        # Apply physics
        self.physics_engine.apply_forces(self.particle_engine.particles, delta_time)

        # Update statistics
        self.frame_count += 1
        if self.frame_count % 30 == 0:
            self.fps = 30.0 / (current_time - self.last_time + 0.001)
            self.update_statistics()

    def update_statistics(self):
        """Update statistics display"""
        active_particles = np.sum(self.particle_engine.particles['lifetime'] > 0)
        total_spawned = self.particle_engine.total_particles_spawned

        stats_text = (
            f"FPS: {int(self.fps)}\n"
            f"Active Particles: {active_particles}\n"
            f"Emitters: {len(self.particle_engine.emitters)}\n"
            f"Total Spawned: {total_spawned}\n"
            f"GPU Memory: {active_particles * 64 / (1024*1024):.1f} MB"
        )
        self.stats_label.setText(stats_text)

    def keyPressEvent(self, event):
        """Handle keyboard input"""
        if event.key() == Qt.Key_Escape:
            self.close()
        elif event.key() == Qt.Key_Space:
            if self.current_emitter:
                self.current_emitter.is_active = not self.current_emitter.is_active

def main():
    app = QApplication(sys.argv)
    window = ParticleEffectsApp()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
