import gymnasium as gym
from gymnasium import spaces
import numpy as np
import math
import pygame

from car import Car
from track import Track

class CarAIEnv(gym.Env):
    metadata = {"render.modes": ["human"]}

    def __init__(self, render_mode=False, discrete=False):
        super().__init__()
        self.render_mode = render_mode
        self.discrete = discrete

        self.map_width = 1915
        self.map_height = 1015
        self.track = Track(self.map_width, self.map_height, "track5.txt")
        self.car = Car(self.map_width, self.map_height, "Ai")
        
        if len(self.track.checkpoint_lines) > 0:
             self.car.set_start_position(self.track.start_pos_x, self.track.start_pos_y)

        self.checkpoint_step_counter = 0
        self.max_steps_per_checkpoint = 600

        self.num_rays = 7 
        self.ray_length = 400 
        self.ray_spread = math.radians(120) 

        # OBSERVATION SPACE
        # [Rays... , Speed, Angle_to_Next_Checkpoint, On_Track_Flag]
        obs_size = self.num_rays + 3 
        self.observation_space = spaces.Box(low=-1, high=1, shape=(obs_size,), dtype=np.float32)

        # ACTION SPACE
        if self.discrete:
            self.action_space = spaces.Discrete(9)
        else:
            # [Steering, Throttle] -> Both -1 to 1
            self.action_space = spaces.Box(low=np.array([-1, -1]), high=np.array([1, 1]), dtype=np.float32)

        if self.render_mode:
            pygame.init()
            self.window = pygame.display.set_mode((1915, 1015))
            pygame.display.set_caption("AI Racing training")
        
        self.clock = pygame.time.Clock()

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.track.current_checkpoint = 0
        self.car.set_start_position(self.track.start_pos_x, self.track.start_pos_y, angle=0)
        self.car.speed = 0
        self.checkpoint_step_counter = 0
        return self._get_obs(), {}

    def _get_obs(self):
        # 1. LIDAR
        distances = self._cast_lidar_rays()
        distances = np.array(distances) / self.ray_length

        # 2. Angle to next checkpoint
        chk = self.track.checkpoint_lines[self.track.current_checkpoint]
        target_x, target_y = (chk[0][0] + chk[1][0]) / 2, (chk[0][1] + chk[1][1]) / 2
        dx, dy = target_x - self.car.x, target_y - self.car.y
        angle_to_target = math.atan2(-dy, dx)
        
        rel_angle = ((angle_to_target - self.car.angle + math.pi) % (2 * math.pi)) - math.pi
        rel_angle /= math.pi 

        # 3. Speed
        norm_speed = self.car.speed / self.car.max_speed
        
        # 4. On Track Flag
        on_track_flag = 1.0 if self.track.is_on_track(self.car.x, self.car.y) else 0.0

        obs = np.concatenate((distances, np.array([norm_speed, rel_angle, on_track_flag])))
        return obs.astype(np.float32)

    def step(self, action):
        if self.discrete:
            action_map = {
                0: (0.0, 0.0),      # Nothing / Coast
                1: (0.0, 1.0),      # Gas straight
                2: (0.0, -0.5),     # Light brake
                3: (-1.0, 1.0),     # Gas + Turn Left  
                4: (1.0, 1.0),      # Gas + Turn Right 
                5: (-0.5, 0.5),     # Gas + Slight Left
                6: (0.5, 0.5),      # Gas + Slight Right
                7: (-1.0, 0.0),     # Hard Left (no gas)
                8: (1.0, 0.0),      # Hard Right (no gas)
            }
            
            if int(action) in action_map:
                steering, throttle = action_map[int(action)]
            else:
                steering, throttle = 0.0, 0.0
                
            self.car.update_continuous(steering, throttle, self.track)
            
        else:
            steering = float(action[0])
            throttle = float(action[1])
            self.car.update_continuous(steering, throttle, self.track)
        
        # --- 2. LOGIC UPDATES ---
        self.checkpoint_step_counter += 1
        checkpoint_check = self.track.got_to_checkpoint(
            self.car.x, self.car.y, self.car.angle, 
            self.car.width/2, self.car.height/2
        )
        on_track = self.track.is_on_track(self.car.x, self.car.y)

        # --- 3. REWARD CALCULATION ---
        reward = 0
        done = False

        # Existential Penalty
        reward -= 0.1

        #speed_ratio = self.car.speed / self.car.max_speed

        #if speed_ratio > 0.3:
        #    reward += 0.2 
        #    reward += speed_ratio * 1.0 
        #else:
        #    reward -= 0.1

        # Speed Reward (Encourage moving forward)
        if self.car.speed > 0:
            reward += (self.car.speed / self.car.max_speed) * 0.1

        # C. Checkpoint Reward
        if checkpoint_check:
            reward += 50.0
            self.checkpoint_step_counter = 0

        # D. Soft Punishment for Grass
        if not on_track:
            reward -= 0.1 

        # E. Hard Punishment for Leaving Map (Kill)
        if self.track.is_edge_of_the_map(self.car.x, self.car.y):
            reward -= 300
            done = True

        # F. Timeout Punishment
        if self.checkpoint_step_counter > self.max_steps_per_checkpoint:
            reward -= 30
            done = True

        obs = self._get_obs()
        
        if self.render_mode:
            self.render()

        return obs, reward, done, False, {}

    def _cast_lidar_rays(self):
        rays = []
        angle_start = self.car.angle - self.ray_spread / 2
        for i in range(self.num_rays):
            ray_angle = angle_start + i * (self.ray_spread / (self.num_rays - 1))
            distance = self._ray_distance(ray_angle)
            rays.append(distance)
        return rays

    def _ray_distance(self, angle):
        step = 10
        start_on_track = self.track.is_on_track(self.car.x, self.car.y)
        
        for d in range(0, self.ray_length, step):
            rx = self.car.x + math.cos(angle) * d
            ry = self.car.y - math.sin(angle) * d
            
            point_is_on_track = self.track.is_on_track(rx, ry)

            if start_on_track:
                if not point_is_on_track:
                    return d
            else:
                if point_is_on_track:
                    return d
                    
        return self.ray_length

    def render(self):
        if not self.render_mode: return
        self.track.draw(self.window, 0, 0)
        self.car.draw(self.window, 0, 0)
        
        # Visualize Rays
        start_on_track = self.track.is_on_track(self.car.x, self.car.y)
        ray_color = (0, 255, 0) if start_on_track else (255, 100, 0) # Green if safe, Orange if seeking road

        for d, ray_idx in zip(self._cast_lidar_rays(), range(self.num_rays)):
            ray_angle = self.car.angle - self.ray_spread / 2 + ray_idx * (self.ray_spread / (self.num_rays - 1))
            end_x = self.car.x + math.cos(ray_angle) * d
            end_y = self.car.y - math.sin(ray_angle) * d
            pygame.draw.line(self.window, ray_color, (self.car.x, self.car.y), (end_x, end_y), 1)

        pygame.display.flip()
        self.clock.tick(60)

    def close(self):
        if self.render_mode: pygame.quit()