import sys
import numpy as np
import pygame

# --- Simulation Parameters ---
WIDTH, HEIGHT = 800, 800
PARTICLE_COUNT = 10000
FPS = 60

# Chladni Plate Equation Parameters
N_MODE = 3
M_MODE = 5

KICK_STRENGTH = 2.0
FRICTION = 0.90
GRAVITY_PULL = 0.05 # slight pull towards nodes to speed up visual settling

class ChladniSimulator:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Chladni Plate Simulator")
        self.clock = pygame.time.Clock()

        # Initialize particles
        self.particles_x = np.random.uniform(0, WIDTH, PARTICLE_COUNT)
        self.particles_y = np.random.uniform(0, HEIGHT, PARTICLE_COUNT)
        self.particles_vx = np.zeros(PARTICLE_COUNT)
        self.particles_vy = np.zeros(PARTICLE_COUNT)

        self.n_mode = N_MODE
        self.m_mode = M_MODE
        self.speed = 1.0
        
        self.font = pygame.font.SysFont(None, 36)

    def chladni_equation(self, x, y, l):
        """
        Calculates the Chladni plate standing wave displacement at (x, y).
        Maps (0, WIDTH) and (0, HEIGHT) to a unit square for the calculation.
        """
        # Normalize coordinates
        norm_x = x / l
        norm_y = y / l
        
        term1 = np.cos(self.n_mode * np.pi * norm_x) * np.cos(self.m_mode * np.pi * norm_y)
        term2 = np.cos(self.m_mode * np.pi * norm_x) * np.cos(self.n_mode * np.pi * norm_y)
        
        return term1 - term2

    def update_particles(self):
        # Calculate plate displacement exactly where particles are
        displacement = np.abs(self.chladni_equation(self.particles_x, self.particles_y, WIDTH))
        
        # Calculate gradients so particles tend to slide down into the nodes
        # Approximating gradient with small spatial offset
        eps = 1.0
        disp_dx = np.abs(self.chladni_equation(self.particles_x + eps, self.particles_y, WIDTH)) - displacement
        disp_dy = np.abs(self.chladni_equation(self.particles_x, self.particles_y + eps, WIDTH)) - displacement
        
        # 1. Particles get "kicked" randomly based on local vibration amplitude
        # Where displacement is high, kick is strong.
        random_angle = np.random.uniform(0, 2 * np.pi, len(self.particles_x))
        kick = displacement * KICK_STRENGTH * self.speed
        
        self.particles_vx += np.cos(random_angle) * kick
        self.particles_vy += np.sin(random_angle) * kick
        
        # 2. Add an artificial deterministic 'gravity' towards nodes for visual clarity 
        # (simulates slope of the vibrating plate when a grain lands)
        self.particles_vx -= disp_dx * GRAVITY_PULL * WIDTH * self.speed
        self.particles_vy -= disp_dy * GRAVITY_PULL * HEIGHT * self.speed
        
        # 3. Apply friction (energy loss)
        self.particles_vx *= (FRICTION ** self.speed)
        self.particles_vy *= (FRICTION ** self.speed)
        
        # 4. Integrate velocity
        self.particles_x += self.particles_vx * self.speed
        self.particles_y += self.particles_vy * self.speed
        
        # 5. Boundary conditions (bounce off walls)
        bounce_x = (self.particles_x < 0) | (self.particles_x > WIDTH)
        bounce_y = (self.particles_y < 0) | (self.particles_y > HEIGHT)
        
        self.particles_vx[bounce_x] *= -1
        self.particles_vy[bounce_y] *= -1
        
        # Hard limits to keep strictly on screen
        self.particles_x = np.clip(self.particles_x, 0, WIDTH - 1)
        self.particles_y = np.clip(self.particles_y, 0, HEIGHT - 1)

    def draw(self):
        # Fill background (a dark grey plate)
        self.screen.fill((30, 30, 30))
        
        # A fast way to draw many particles: map them into a 2D surface array
        surf_array = pygame.surfarray.pixels3d(self.screen)
        
        # Convert to raw integer indices
        idx_x = self.particles_x.astype(np.int32)
        idx_y = self.particles_y.astype(np.int32)
        
        # Yellowish sand color
        surf_array[idx_x, idx_y] = (240, 220, 130)
        
        # Free the array lock
        del surf_array
        
        # Draw text UI
        ui_text = self.font.render(f"Modes: n={self.n_mode}, m={self.m_mode} | Sand: {len(self.particles_x)} | Speed: {self.speed:.1f}x", True, (255, 255, 255))
        self.screen.blit(ui_text, (10, 10))
        ui_instructions = self.font.render("Arrows: mode | W/S: sand | [/]: speed | Esc: quit", True, (200, 200, 200))
        self.screen.blit(ui_instructions, (10, 50))
        
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    # Adjust N mode
                    elif event.key == pygame.K_UP:
                        self.n_mode += 1
                        self.wake_particles()
                    elif event.key == pygame.K_DOWN and self.n_mode > 1:
                        self.n_mode -= 1
                        self.wake_particles()
                    # Adjust M mode
                    elif event.key == pygame.K_RIGHT:
                        self.m_mode += 1
                        self.wake_particles()
                    elif event.key == pygame.K_LEFT and self.m_mode > 1:
                        self.m_mode -= 1
                        self.wake_particles()
                    # Adjust sand
                    elif event.key == pygame.K_w:
                        self.adjust_sand(1000)
                    elif event.key == pygame.K_s:
                        self.adjust_sand(-1000)
                    # Adjust speed
                    elif event.key == pygame.K_LEFTBRACKET:
                        self.speed = max(0.1, round(self.speed - 0.1, 1))
                    elif event.key == pygame.K_RIGHTBRACKET:
                        self.speed = min(5.0, round(self.speed + 0.1, 1))
            
            # Physics step
            self.update_particles()
            
            # Render step
            self.draw()
            
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

    def adjust_sand(self, change):
        current_count = len(self.particles_x)
        new_count = current_count + change
        if new_count < 100:
            change = 100 - current_count
            new_count = 100
        
        if change > 0:
            new_x = np.random.uniform(0, WIDTH, change)
            new_y = np.random.uniform(0, HEIGHT, change)
            new_vx = np.zeros(change)
            new_vy = np.zeros(change)
            self.particles_x = np.concatenate([self.particles_x, new_x])
            self.particles_y = np.concatenate([self.particles_y, new_y])
            self.particles_vx = np.concatenate([self.particles_vx, new_vx])
            self.particles_vy = np.concatenate([self.particles_vy, new_vy])
        elif change < 0:
            self.particles_x = self.particles_x[:new_count]
            self.particles_y = self.particles_y[:new_count]
            self.particles_vx = self.particles_vx[:new_count]
            self.particles_vy = self.particles_vy[:new_count]

    def wake_particles(self):
        """Give them a small random scatter so they rearrange when mode changes."""
        random_angle = np.random.uniform(0, 2 * np.pi, len(self.particles_x))
        self.particles_vx += np.cos(random_angle) * 15
        self.particles_vy += np.sin(random_angle) * 15

if __name__ == "__main__":
    app = ChladniSimulator()
    app.run()
