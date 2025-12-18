import pygame
import sys
import math

SCREEN_WIDTH = 1915
SCREEN_HEIGHT = 1015

# Colors
GREEN = (34, 139, 34)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
OUTER_COLOR = (255, 255, 0) # Yellow
INNER_COLOR = (255, 0, 0)   # Red
LINE_THICKNESS = 3
POINT_RADIUS = 5

# --- CONFIGURATION ---
SQUARE_SIDE = 200  # The side length of the square constraint

def calculate_constrained_point(origin, mouse_pos, side_length):
    """
    Returns a coordinate that is projected onto the perimeter of a square
    centered at 'origin' with side 'side_length'.
    """
    dx = mouse_pos[0] - origin[0]
    dy = mouse_pos[1] - origin[1]
    
    if dx == 0 and dy == 0:
        return origin
        
    limit = side_length / 2.0
    
    max_val = max(abs(dx), abs(dy))
    scale = limit / max_val
    
    new_x = origin[0] + (dx * scale)
    new_y = origin[1] + (dy * scale)
    
    return int(new_x), int(new_y)

def design_track():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(f"Track Designer: Square Constraint ({SQUARE_SIDE}px)")
    clock = pygame.time.Clock()

    outer_points = []
    inner_points = []
    
    waiting_for_inner = False 

    print("--- Track Designer Started ---")
    print(f"1. Click to place OUTER point (Hold SHIFT for straight lines).")
    print(f"2. Next click is locked to a {SQUARE_SIDE}px square boundary.")
    print("Press BACKSPACE to undo.")
    print("Press ESC to finish.")

    running = True
    while running:
        raw_mouse_pos = pygame.mouse.get_pos()
        keys = pygame.key.get_pressed()
        
        current_pos = raw_mouse_pos

        if not waiting_for_inner:
            if (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]) and len(outer_points) > 0:
                last_pt = outer_points[-1]
                dx = abs(raw_mouse_pos[0] - last_pt[0])
                dy = abs(raw_mouse_pos[1] - last_pt[1])
                
                if dx > dy:
                    current_pos = (raw_mouse_pos[0], last_pt[1])
                else:
                    current_pos = (last_pt[0], raw_mouse_pos[1])
        else:
            last_outer = outer_points[-1]
            current_pos = calculate_constrained_point(last_outer, raw_mouse_pos, SQUARE_SIDE)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                
                if event.key == pygame.K_BACKSPACE:
                    if waiting_for_inner:
                        if outer_points:
                            outer_points.pop()
                            waiting_for_inner = False
                            print("Undid last Outer point.")
                    else:
                        if inner_points and outer_points:
                            inner_points.pop()
                            waiting_for_inner = True
                            print("Undid last Inner point.")

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if not waiting_for_inner:
                        outer_points.append(current_pos)
                        print(f"Outer Point: {current_pos}")
                        waiting_for_inner = True
                    else:
                        inner_points.append(current_pos)
                        print(f"Inner Point: {current_pos}")
                        waiting_for_inner = False

        screen.fill(GREEN)
        
        if len(outer_points) > 1:
            pygame.draw.lines(screen, BLACK, False, outer_points, LINE_THICKNESS)
        if len(inner_points) > 1:
            pygame.draw.lines(screen, BLACK, False, inner_points, LINE_THICKNESS)

        for i in range(len(inner_points)):
            pygame.draw.line(screen, WHITE, outer_points[i], inner_points[i], 1)

        for p in outer_points:
            pygame.draw.circle(screen, OUTER_COLOR, p, POINT_RADIUS)
        for p in inner_points:
            pygame.draw.circle(screen, INNER_COLOR, p, POINT_RADIUS)

        if not waiting_for_inner:
            pygame.draw.circle(screen, (255, 255, 255), current_pos, POINT_RADIUS, 1)
            if len(outer_points) > 0:
                pygame.draw.line(screen, (100, 100, 100), outer_points[-1], current_pos, 1)
        else:
            last_outer = outer_points[-1]
            
            square_rect = pygame.Rect(
                last_outer[0] - SQUARE_SIDE // 2, 
                last_outer[1] - SQUARE_SIDE // 2, 
                SQUARE_SIDE, 
                SQUARE_SIDE
            )
            pygame.draw.rect(screen, (100, 100, 100), square_rect, 1)
            
            pygame.draw.line(screen, WHITE, last_outer, current_pos, 1)
            pygame.draw.circle(screen, INNER_COLOR, current_pos, POINT_RADIUS)
        
        font = pygame.font.Font(None, 24)
        status_text = f"Place INNER (Square Side {SQUARE_SIDE})" if waiting_for_inner else "Place OUTER (Hold Shift for Straight)"
        text_surf = font.render(status_text, True, WHITE)
        screen.blit(text_surf, (10, 10))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    
    print("\n" + "="*50)
    print("FINAL COORDINATES:")
    
    print("outer_points = [")
    for p in outer_points:
        print(f"    [{p[0]}, {p[1]}],")
    print("]")

    print("\ninner_points = [")
    for p in inner_points:
        print(f"    [{p[0]}, {p[1]}],")
    print("]")
    sys.exit()

if __name__ == '__main__':
    try:
        design_track()
    except Exception as e:
        print(f"An error occurred: {e}")