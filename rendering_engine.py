"""
Rendering Engine
Handles particle rendering and visualization
"""

import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram, compileShader

class ShaderProgram:
    """OpenGL shader program"""

    def __init__(self, vertex_src, fragment_src):
        self.program = None
        self.compile(vertex_src, fragment_src)

    def compile(self, vertex_src, fragment_src):
        """Compile and link shaders"""
        try:
            vertex = compileShader(vertex_src, GL_VERTEX_SHADER)
            fragment = compileShader(fragment_src, GL_FRAGMENT_SHADER)
            self.program = compileProgram(vertex, fragment)
            print("✓ Shaders compiled successfully")
        except Exception as e:
            print(f"✗ Shader compilation error: {e}")

    def use(self):
        """Use shader program"""
        glUseProgram(self.program)

    def set_uniform_matrix4fv(self, name, matrix):
        """Set 4x4 matrix uniform"""
        loc = glGetUniformLocation(self.program, name)
        glUniformMatrix4fv(loc, 1, GL_TRUE, matrix)

    def set_uniform_1f(self, name, value):
        """Set float uniform"""
        loc = glGetUniformLocation(self.program, name)
        glUniform1f(loc, value)

    def set_uniform_1i(self, name, value):
        """Set int uniform"""
        loc = glGetUniformLocation(self.program, name)
        glUniform1i(loc, value)

class ParticleRenderer:
    """Renders particle system"""

    def __init__(self):
        self.shader_program = self.create_shader()
        self.vao = None
        self.vbo = None
        self.particle_count = 0

    def create_shader(self):
        """Create particle shader"""
        vertex_shader = """
        #version 330 core
        
        layout (location = 0) in vec3 position;
        layout (location = 1) in vec4 color;
        layout (location = 2) in float size;
        
        uniform mat4 view;
        uniform mat4 projection;
        
        out VS_OUT {
            vec4 color;
            float size;
        } vs_out;
        
        void main()
        {
            vs_out.color = color;
            vs_out.size = size;
            gl_Position = projection * view * vec4(position, 1.0);
        }
        """

        fragment_shader = """
        #version 330 core
        
        in VS_OUT {
            vec4 color;
            float size;
        } fs_in;
        
        out vec4 FragColor;
        
        void main()
        {
            // Soft circle particle
            vec2 coord = gl_PointCoord - vec2(0.5);
            float dist = length(coord);
            
            if (dist > 0.5)
                discard;
            
            float alpha = (1.0 - dist * 2.0) * fs_in.color.a;
            FragColor = vec4(fs_in.color.rgb, alpha);
        }
        """

        return ShaderProgram(vertex_shader, fragment_shader)

    def setup_buffers(self, particles, count):
        """Setup vertex buffers"""
        self.particle_count = count

        # Prepare data
        positions = particles['position'][:count]
        colors = particles['color'][:count]
        sizes = particles['size'][:count]

        # Interleave data
        vertex_data = np.zeros(count, dtype=[
            ('position', np.float32, 3),
            ('color', np.float32, 4),
            ('size', np.float32)
        ])
        vertex_data['position'] = positions
        vertex_data['color'] = colors
        vertex_data['size'] = sizes

        # Create VAO/VBO
        if not self.vao:
            self.vao = glGenVertexArrays(1)
            self.vbo = glGenBuffers(1)

        glBindVertexArray(self.vao)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, vertex_data.nbytes, vertex_data, GL_DYNAMIC_DRAW)

        # Position attribute
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, vertex_data.dtype.itemsize, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)

        # Color attribute
        offset = 12
        glVertexAttribPointer(1, 4, GL_FLOAT, GL_FALSE, vertex_data.dtype.itemsize, ctypes.c_void_p(offset))
        glEnableVertexAttribArray(1)

        # Size attribute
        offset += 16
        glVertexAttribPointer(2, 1, GL_FLOAT, GL_FALSE, vertex_data.dtype.itemsize, ctypes.c_void_p(offset))
        glEnableVertexAttribArray(2)

    def render(self, particles, view_matrix, projection_matrix):
        """Render particles"""
        active_count = np.sum(particles['lifetime'] > 0)

        if active_count == 0:
            return

        self.setup_buffers(particles, active_count)
        self.shader_program.use()

        # Set uniforms
        self.shader_program.set_uniform_matrix4fv("view", view_matrix.astype(np.float32))
        self.shader_program.set_uniform_matrix4fv("projection", projection_matrix.astype(np.float32))

        # Render
        glBindVertexArray(self.vao)
        glDrawArrays(GL_POINTS, 0, active_count)

import ctypes
