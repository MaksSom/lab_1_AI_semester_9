import pygame
from car import Car
from track import Track

SCREEN_WIDTH = 1915
SCREEN_HEIGHT = 1015
FPS = 60

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Manual Test: Physics Check")
    clock = pygame.time.Clock()

    cooldown = 0

    # 1. Load the Track
    track = Track(SCREEN_WIDTH, SCREEN_HEIGHT, "track2.txt")
    
    # 2. Load the Car
    car = Car(SCREEN_WIDTH, SCREEN_HEIGHT, "Player")
    
    # Place car at the start line if the track has one
    if len(track.checkpoint_lines) > 0:
        car.set_start_position(track.start_pos_x, track.start_pos_y)
    else:
        print("Warning: No checkpoint lines found in track file.")

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_r:
                    if len(track.checkpoint_lines) > 0:
                        car.set_start_position(track.start_pos_x, track.start_pos_y)
                        car.speed = 0

        keys = pygame.key.get_pressed()
        
        throttle = 0.0
        steering = 0.0
        
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            throttle += 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            throttle -= 1.0
        if keys[pygame.K_u] and cooldown == 0:
            track.current_checkpoint += 1
            cooldown = 120
        
        if cooldown > 0:
            cooldown -= 1

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            steering -= 1.0 
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            steering += 1.0
            
        car.update_continuous(steering, throttle, track)
        
        # --- Drawing ---
        screen.fill((34, 139, 34)) # Grass background
        
        track.draw(screen, 0, 0)
        car.draw(screen, 0, 0)
        
        # --- UI Debug Info ---
        font = pygame.font.Font(None, 36)
        
        # Speed info
        speed_text = f"Speed: {car.speed:.1f} / {car.max_speed}"
        surf_speed = font.render(speed_text, True, (255, 255, 255))
        screen.blit(surf_speed, (10, 10))
        
        # Terrain info
        on_grass = not track.is_on_track(car.x, car.y)
        terrain_str = "Status: GRASS (Low Grip)" if on_grass else "Status: ROAD (High Grip)"
        color = (255, 50, 50) if on_grass else (50, 255, 50)
        surf_terrain = font.render(terrain_str, True, color)
        screen.blit(surf_terrain, (10, 40))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()