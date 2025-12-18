import pygame
import math
import json #

class Track:
    def __init__(self, map_width, map_height, track_filename):
        self.map_width = map_width
        self.map_height = map_height
        
        # Track will be centered in the map
        self.offset_x = 0
        self.offset_y = 0
        
        # Colors
        self.grass_color = (34, 139, 34)  # Forest green
        self.road_color = (128, 128, 128)  # Gray
        self.boundary_color = (0, 0, 0)  # Black
        self.start_line_color = (255, 255, 255)  # White
        self.checkpoint_color = (255, 0, 0)  # Red
        self.checkpoint_next_color = (255, 128, 135)  # Pink
        
        self.current_checkpoint = 0 
        
        self.load_track_data(track_filename)

        if len(self.outer_points) > 0 and len(self.inner_points) > 0:
            self.start_pos_x = self.checkpoint_lines[0][0][0] - 50 
            self.start_pos_y = (self.checkpoint_lines[0][0][1] + self.checkpoint_lines[0][1][1]) / 2
    
    def load_track_data(self, filename):
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
        except FileNotFoundError:
            print(f"Error: Track file '{filename}' not found.")
            data = {"outer_points": [], "inner_points": [], "checkpoint_lines": []}
        except json.JSONDecodeError:
            print(f"Error: Could not decode JSON from '{filename}'. Check file format.")
            data = {"outer_points": [], "inner_points": [], "checkpoint_lines": []}

        self.outer_points = data.get("outer_points", [])
        self.inner_points = data.get("inner_points", [])

        self.checkpoint_lines = []
        for line in data.get("checkpoint_lines", []):
            point1 = tuple(line[0])
            point2 = tuple(line[1])
            self.checkpoint_lines.append((point1, point2))
            
        self.outer_points = [(x + self.offset_x, y + self.offset_y) for x, y in self.outer_points]
        self.inner_points = [(x + self.offset_x, y + self.offset_y) for x, y in self.inner_points]


    def draw(self, surface, camera_x, camera_y):
        surface.fill(self.grass_color)
        
        def to_screen(point):
            return (point[0] - camera_x, point[1] - camera_y)
        
        outer_screen = [to_screen(p) for p in self.outer_points]
        inner_screen = [to_screen(p) for p in self.inner_points]
        
        #Draw track
        if len(outer_screen) > 2:
            pygame.draw.polygon(surface, self.road_color, outer_screen)
        if len(inner_screen) > 2:
            pygame.draw.polygon(surface, self.grass_color, inner_screen)
        
        if len(outer_screen) > 2:
            pygame.draw.lines(surface, self.boundary_color, True, outer_screen, 8)
        if len(inner_screen) > 2:
            pygame.draw.lines(surface, self.boundary_color, True, inner_screen, 8)
        
        # Draw start line
        start_screen = to_screen((self.checkpoint_lines[0][0][0], self.checkpoint_lines[0][0][1]))
        end_screen = to_screen((self.checkpoint_lines[0][0][0], self.checkpoint_lines[0][1][1]))
        pygame.draw.line(surface, self.start_line_color, start_screen, end_screen, 6)
        
        self.draw_checkpoints(surface, camera_x, camera_y)
    
    def draw_checkpoints(self, surface, camera_x, camera_y):
        """Draw the current and next checkpoint"""
        def to_screen(point):
            return (point[0] - camera_x, point[1] - camera_y)
        
        if len(self.checkpoint_lines) == 0 or self.current_checkpoint >= len(self.checkpoint_lines):
            return
        

        next_checkpoint = self.current_checkpoint + 1
        if(next_checkpoint == len(self.checkpoint_lines)):
            next_checkpoint = 0
        
        start_screen = to_screen((self.checkpoint_lines[self.current_checkpoint][0][0], self.checkpoint_lines[self.current_checkpoint][0][1]))
        end_screen = to_screen((self.checkpoint_lines[self.current_checkpoint][1][0], self.checkpoint_lines[self.current_checkpoint][1][1]))
        pygame.draw.line(surface, self.checkpoint_color, start_screen, end_screen, 6)
            
        start_screen = to_screen((self.checkpoint_lines[next_checkpoint][0][0], self.checkpoint_lines[next_checkpoint][0][1]))
        end_screen = to_screen((self.checkpoint_lines[next_checkpoint][1][0], self.checkpoint_lines[next_checkpoint][1][1]))
        pygame.draw.line(surface, self.checkpoint_next_color, start_screen, end_screen, 6)
    
    def is_on_track(self, x, y):
        """Check if a point (x, y) is on the track (between boundaries)"""
        if len(self.outer_points) == 0 or len(self.inner_points) == 0:
            return True
        
        inside_outer = self.point_in_polygon(x, y, self.outer_points)
        inside_inner = self.point_in_polygon(x, y, self.inner_points)

        return inside_outer and not inside_inner
    
    def is_edge_of_the_map(self, x, y):
        return x <= 0 or x >= self.map_width or y <= 0 or y >= self.map_height
            
    def got_to_checkpoint(self, x, y, angle, half_width, half_height):
        corners = []
        for x_local, y_local in [
            (-half_width, -half_height), 
            (half_width, -half_height), 
            (half_width, half_height), 
            (-half_width, half_height)
        ]:
            x_rot = x + x_local * math.cos(angle) - y_local * math.sin(angle)
            y_rot = y + x_local * math.sin(angle) + y_local * math.cos(angle)
            corners.append((x_rot, y_rot))

        car_edges = [(corners[i], corners[(i + 1) % 4]) for i in range(4)]

        checkpoint_line = self.checkpoint_lines[self.current_checkpoint]

        for edge in car_edges:
            if self.lines_intersect(edge[0], edge[1], checkpoint_line[0], checkpoint_line[1]):
                self.current_checkpoint += 1
                if self.current_checkpoint >= len(self.checkpoint_lines):
                    self.current_checkpoint = 0
                return True
        
        return False

    def lines_intersect(self, p1, p2, p3, p4):
        #True if line (p1,p2) and (p3,p4) intersect
        def ccw(a, b, c):
            return (c[1]-a[1]) * (b[0]-a[0]) > (b[1]-a[1]) * (c[0]-a[0])
        return (ccw(p1, p3, p4) != ccw(p2, p3, p4)) and (ccw(p1, p2, p3) != ccw(p1, p2, p4))
        


    def point_in_polygon(self, x, y, polygon):
        #Ray casting algorithm
        n = len(polygon)
        inside = False
        
        p1x, p1y = polygon[0]
        for i in range(1, n + 1):
            p2x, p2y = polygon[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y
        
        return inside