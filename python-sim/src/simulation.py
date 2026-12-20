import math
import random
import pygame
import pymunk
from src.car import Car


class CarSimulation:
    def __init__(self, seed: int = 42, terrain_length: int = 120):
        self.seed = seed
        self.terrain_length = terrain_length
        self.space = pymunk.Space()
        self.space.gravity = (0, 900)  # Y lefelé nő (megegyezik a Pygame és HTML Canvas rendszerrel)

        self.terrain_points = []
        self.cars: list[Car] = []
        self._build_terrain()

    def _build_terrain(self):
        rng = random.Random(self.seed)
        step_x = 80
        base_y = 440

        self.terrain_points = []
        for i in range(self.terrain_length):
            x = i * step_x
            if i < 5:
                # Sima indító szakasz, hogy tisztán landoljon az autó
                y = base_y
            else:
                # Fokozatosan növekvő dombok és bukkanók
                difficulty = min((i - 5) * 1.4, 90)
                wave = math.sin(i * 0.35) * difficulty * 0.7
                bump = rng.uniform(-difficulty * 0.5, difficulty * 0.5)
                y = base_y + wave + bump
            self.terrain_points.append((x, y))

        # Fizikai útszakaszok hozzáadása
        for p1, p2 in zip(self.terrain_points, self.terrain_points[1:]):
            segment = pymunk.Segment(self.space.static_body, p1, p2, 4.0)
            segment.friction = 1.0
            self.space.add(segment)

    def spawn_car(self, genome: dict | None = None, color=(76, 175, 80)) -> Car:
        car = Car(self.space, start_pos=(160, 360), genome=genome, color=color)
        self.cars.append(car)
        return car

    def step(self, dt: float = 1 / 60):
        self.space.step(dt)

    def run_visual(self, width: int = 1000, height: int = 600):
        pygame.init()
        screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("AI Car Evolution - Fizikai Teszt")
        clock = pygame.time.Clock()
        font = pygame.font.SysFont("consolas", 18)

        if not self.cars:
            self.spawn_car()

        cam_x = 0.0
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        # Gyors újraindítás R billentyűvel
                        self._reset_single_car()

            self.step(1 / 60)

            # Kamera finoman követi a legelöl haladó autót
            leader = max(self.cars, key=lambda c: c.distance)
            target_cam_x = leader.distance - width * 0.3
            cam_x += (target_cam_x - cam_x) * 0.1

            self._draw(screen, font, cam_x, leader, clock.get_fps())
            pygame.display.flip()
            clock.tick(60)

        pygame.quit()

    def _reset_single_car(self):
        genome = self.cars[0].genome if self.cars else None
        self.space = pymunk.Space()
        self.space.gravity = (0, 900)
        self.cars.clear()
        self._build_terrain()
        self.spawn_car(genome=genome)

    def _draw(self, screen, font, cam_x: float, leader: Car, fps: float):
        screen.fill((24, 28, 36))  # Sötét háttér

        # Pálya kirajzolása
        screen_points = [(x - cam_x, y) for x, y in self.terrain_points]
        if len(screen_points) >= 2:
            pygame.draw.lines(screen, (180, 190, 210), False, screen_points, 4)

        # Távolságjelző oszlopok 200px-enként
        for dist in range(0, self.terrain_length * 80, 400):
            sx = dist - cam_x
            if -50 < sx < screen.get_width() + 50:
                pygame.draw.line(screen, (45, 52, 65), (sx, 0), (sx, screen.get_height()), 1)

        # Autók kirajzolása
        for car in self.cars:
            # Alváz
            verts = [
                (v.x - cam_x, v.y)
                for v in (car.chassis_body.local_to_world(p) for p in car.chassis_shape.get_vertices())
            ]
            pygame.draw.polygon(screen, car.color, verts)
            pygame.draw.polygon(screen, (255, 255, 255), verts, 2)

            # Kerekek + küllő (hogy látsszon a forgás)
            for wheel_body, wheel_shape in car.wheels:
                cx = int(wheel_body.position.x - cam_x)
                cy = int(wheel_body.position.y)
                r = int(wheel_shape.radius)
                pygame.draw.circle(screen, (55, 62, 75), (cx, cy), r)
                pygame.draw.circle(screen, (220, 225, 235), (cx, cy), r, 2)

                spoke = wheel_body.local_to_world((r, 0))
                pygame.draw.line(screen, (255, 193, 7), (cx, cy), (int(spoke.x - cam_x), int(spoke.y)), 2)

        # HUD (felső info sor)
        hud_text = f"Tavolsag: {int(leader.distance)} px   |   FPS: {int(fps)}   |   [R] Ujrainditas   [ESC] Kilepes"
        surface = font.render(hud_text, True, (230, 235, 245))
        screen.blit(surface, (16, 14))