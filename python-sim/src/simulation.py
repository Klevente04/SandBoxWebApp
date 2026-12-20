import math
import random
import pygame
import pymunk
from src.car import Car
from src.evolution import random_genome, evolve_population


class CarSimulation:
    def __init__(self, seed: int = 42, terrain_length: int = 160):
        self.seed = seed
        self.terrain_length = terrain_length
        self.space = pymunk.Space()
        self.terrain_points = []
        self.cars: list[Car] = []
        self._reset_space()

    def _reset_space(self):
        self.space = pymunk.Space()
        self.space.gravity = (0, 900)
        self.cars.clear()
        self._build_terrain()

    def _build_terrain(self):
        rng = random.Random(self.seed)
        step_x = 80
        base_y = 440

        self.terrain_points = []
        for i in range(self.terrain_length):
            x = i * step_x
            if i < 5:
                y = base_y
            else:
                difficulty = min((i - 5) * 1.5, 95)
                wave = math.sin(i * 0.35) * difficulty * 0.7
                bump = rng.uniform(-difficulty * 0.55, difficulty * 0.55)
                y = base_y + wave + bump
            self.terrain_points.append((x, y))

        for p1, p2 in zip(self.terrain_points, self.terrain_points[1:]):
            segment = pymunk.Segment(self.space.static_body, p1, p2, 4.0)
            segment.friction = 1.0
            self.space.add(segment)

    def spawn_population(self, population: list[tuple[dict, bool]]):
        self._reset_space()
        for genome, is_elite in population:
            # Arany = elit túlélő, Kékeszöld = új/mutált utód
            color = (255, 193, 7) if is_elite else (66, 165, 245)
            car = Car(self.space, start_pos=(160, 310), genome=genome, color=color, is_elite=is_elite)
            self.cars.append(car)

    def run_evolution_visual(self, pop_size: int = 20, max_gen_time: float = 35.0, width: int = 1100, height: int = 620):
        pygame.init()
        screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("AI Car Evolution")
        clock = pygame.time.Clock()
        font = pygame.font.SysFont("consolas", 17)

        generation = 1
        best_ever = 0.0
        speed_multiplier = 1
        dt = 1 / 60

        population = [(random_genome(), False) for _ in range(pop_size)]
        self.spawn_population(population)

        gen_time = 0.0
        cam_x = 0.0
        running = True

        while running:
            force_next_gen = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        speed_multiplier = {1: 3, 3: 8, 8: 1}[speed_multiplier]
                    elif event.key == pygame.K_n:
                        force_next_gen = True

            for _ in range(speed_multiplier):
                self.space.step(dt)
                gen_time += dt
                for car in self.cars:
                    car.update_progress(dt, timeout=3.5)

                alive_cars = [c for c in self.cars if c.alive]
                if not alive_cars or gen_time >= max_gen_time or force_next_gen:
                    scored = [(c.max_distance, c.genome) for c in self.cars]
                    gen_best = max(d for d, _ in scored)
                    if gen_best > best_ever:
                        best_ever = gen_best

                    print(f"Gen {generation:02d} | Legjobb: {int(gen_best):4d} px | Rekord: {int(best_ever):4d} px")

                    generation += 1
                    population = evolve_population(scored, pop_size=pop_size)
                    self.spawn_population(population)
                    gen_time = 0.0
                    cam_x = 0.0
                    break

            alive_cars = [c for c in self.cars if c.alive]
            leader = max(alive_cars, key=lambda c: c.distance) if alive_cars else self.cars[0]

            target_cam_x = leader.chassis_body.position.x - width * 0.35
            cam_x += (target_cam_x - cam_x) * 0.12

            self._draw(screen, font, cam_x, generation, len(alive_cars), pop_size, leader.max_distance, best_ever, speed_multiplier)
            pygame.display.flip()
            clock.tick(60)

        pygame.quit()

    def _draw(self, screen, font, cam_x, generation, alive_count, pop_size, current_best, best_ever, speed):
        screen.fill((24, 28, 36))

        # Pálya
        screen_points = [(x - cam_x, y) for x, y in self.terrain_points]
        if len(screen_points) >= 2:
            pygame.draw.lines(screen, (180, 190, 210), False, screen_points, 4)

        # Távolságjelző vonalak (400px-enként)
        for dist in range(0, self.terrain_length * 80, 400):
            sx = dist - cam_x
            if -50 < sx < screen.get_width() + 50:
                pygame.draw.line(screen, (45, 52, 65), (sx, 0), (sx, screen.get_height()), 1)

        # Rekordvonal (zöld)
        if best_ever > 0:
            record_x = (160 + best_ever) - cam_x
            if -20 < record_x < screen.get_width() + 20:
                pygame.draw.line(screen, (76, 175, 80), (record_x, 0), (record_x, screen.get_height()), 2)

        # Élő autók kirajzolása (előbb a simák, utána az elit arany autók)
        alive_cars = [c for c in self.cars if c.alive]
        alive_cars.sort(key=lambda c: c.is_elite)

        for car in alive_cars:
            for idx, shape in enumerate(car.chassis_shapes):
                verts = [
                    (v.x - cam_x, v.y)
                    for v in (car.chassis_body.local_to_world(p) for p in shape.get_vertices())
                ]
                fill_color = car.color if idx == 0 else tuple(min(255, c + 35) for c in car.color)
                pygame.draw.polygon(screen, fill_color, verts)
                pygame.draw.polygon(screen, (255, 255, 255), verts, 2 if car.is_elite else 1)

            for wheel_body, wheel_shape in car.wheels:
                cx = int(wheel_body.position.x - cam_x)
                cy = int(wheel_body.position.y)

                if isinstance(wheel_shape, pymunk.Circle):
                    r = int(wheel_shape.radius)
                    pygame.draw.circle(screen, (55, 62, 75), (cx, cy), r)
                    pygame.draw.circle(screen, (220, 225, 235), (cx, cy), r, 2)
                    spoke = wheel_body.local_to_world((r, 0))
                    pygame.draw.line(screen, (255, 193, 7), (cx, cy), (int(spoke.x - cam_x), int(spoke.y)), 2)
                else:
                    w_verts = [
                        (v.x - cam_x, v.y)
                        for v in (wheel_body.local_to_world(p) for p in wheel_shape.get_vertices())
                    ]
                    pygame.draw.polygon(screen, (70, 78, 95), w_verts)
                    pygame.draw.polygon(screen, (255, 193, 7), w_verts, 2)

        # HUD
        hud_line1 = f"Gen: {generation}  |  Elo: {alive_count}/{pop_size}  |  Aktualis: {int(current_best)} px  |  Rekord: {int(best_ever)} px"
        hud_line2 = f"Sebesseg: {speed}x  |  [SPACE] Gyorsitas (1x/3x/8x)  |  [N] Kov. gen  |  [ESC] Kilepes  |  Arany = Elit"
        screen.blit(font.render(hud_line1, True, (235, 240, 250)), (16, 14))
        screen.blit(font.render(hud_line2, True, (150, 160, 180)), (16, 38))