import pygame
import math

class Car:
    def __init__(self, map_width, map_height, control):
        self.map_width = map_width
        self.map_height = map_height
        self.control = control
        self.x = map_width // 2
        self.y = map_height // 2
        
        self.angle = 0  
        self.speed = 0
        self.max_speed = 9
        self.acceleration = 0.5
        self.friction = 0.98
        self.turn_speed = 0.15
        
        self.crash = False
        self.width = 30
        self.height = 20
        self.color = (220, 50, 50)
        self.window_color = (40, 40, 40)
    
    def set_start_position(self, x, y, angle=0):
        self.x = x
        self.y = y
        self.angle = angle
        
    def update_continuous(self, steering, throttle, track):
        """
        Handles continuous inputs for AI (PPO/SAC)
        steering: float [-1, 1] (Left <-> Right)
        throttle: float [-1, 1] (Brake <-> Gas)
        """
        on_grass = not track.is_on_track(self.x, self.y)
        
        # Physics Modifiers
        if on_grass:
            grip = 0.3      
            friction = 0.85
            current_max_speed = self.max_speed * 0.4
        else:
            grip = 1.0
            friction = self.friction
            current_max_speed = self.max_speed

        # 1. Throttle Logic
        if throttle > 0:
            # Accelerate
            accel_factor = 1 / (1 + abs(self.speed) * 0.2)
            self.speed += self.acceleration * throttle * accel_factor * grip
        else:
            self.speed += self.acceleration * throttle * grip

        # Apply friction
        self.speed *= friction

        # Cap speed
        self.speed = max(-5, min(self.speed, current_max_speed))

        # 2. Steering Logic
        if abs(self.speed) > 0.1:
            turn_factor = (1 / (1 + abs(self.speed) * 0.3)) * grip
            self.angle -= self.turn_speed * steering * turn_factor

        # 3. Movement
        new_x = self.x + math.cos(self.angle) * self.speed
        new_y = self.y - math.sin(self.angle) * self.speed
        
        # 4. Update Position
        self.x = new_x
        self.y = new_y
        
        if not track.is_on_track(self.x, self.y):
            self.crash = True
        else:
            self.crash = False

    def update(self, keys, track):
        """Legacy update for Manual/Discrete control"""
        on_grass = not track.is_on_track(self.x, self.y)
        if on_grass:
            grip = 0.2      
            friction = 0.90
            current_max_speed = self.max_speed * 0.3
        else:
            grip = 1.0
            friction = self.friction
            current_max_speed = self.max_speed

        # Acceleration
        accel_factor = 1 / (1 + abs(self.speed) * 0.2)
        decel_factor = 1 / (1 + abs(self.speed) * 0.1)

        input_up = keys.get(pygame.K_UP, False) or keys.get(pygame.K_w, False)
        input_down = keys.get(pygame.K_DOWN, False) or keys.get(pygame.K_s, False)
        input_left = keys.get(pygame.K_LEFT, False) or keys.get(pygame.K_a, False)
        input_right = keys.get(pygame.K_RIGHT, False) or keys.get(pygame.K_d, False)

        if input_up:
            self.speed += self.acceleration * accel_factor * grip
        elif input_down:
            self.speed -= self.acceleration * decel_factor * grip * 1.2 
        else:
            self.speed *= friction

        if abs(self.speed) > current_max_speed:
            if self.speed > 0: self.speed -= (self.speed - current_max_speed) ** 2 / 75
            else: self.speed += (abs(self.speed) - current_max_speed) ** 2 / 75

        if abs(self.speed) > 0.1:
            turn_factor = (1 / (1 + abs(self.speed) * 0.3)) * grip
            if input_left: self.angle += self.turn_speed * turn_factor
            if input_right: self.angle -= self.turn_speed * turn_factor

        new_x = self.x + math.cos(self.angle) * self.speed
        new_y = self.y - math.sin(self.angle) * self.speed
        
        self.x = new_x
        self.y = new_y
        
        self.crash = not track.is_on_track(self.x, self.y)

    def draw(self, surface, camera_x, camera_y):
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        car_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.rect(car_surface, self.color, (0, 0, self.width, self.height), border_radius=3)
        
        window_width = self.width * 0.25
        window_height = self.height * 0.5
        pygame.draw.rect(
            car_surface, self.window_color,
            (self.width - window_width - 2, (self.height - window_height) / 2, window_width, window_height),
            border_radius=2
        )

        rotated = pygame.transform.rotate(car_surface, math.degrees(self.angle))
        rect = rotated.get_rect(center=(screen_x, screen_y))
        surface.blit(rotated, rect)