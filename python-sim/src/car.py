import math
import pymunk

DEFAULT_GENOME = {
    "chassis_width": 100.0,
    "chassis_height": 28.0,
    "chassis_shape": "box",
    "top_addon": "none",
    "top_scale": 0.5,
    "top_offset_x": 0.0,
    "poly_radii": [0.9, 0.85, 0.95, 0.85, 0.9, 0.8],
    "wheels": [
        {"offset_x": -0.38, "radius": 22.0, "sides": 0},
        {"offset_x": 0.38, "radius": 20.0, "sides": 0},
    ],
    "suspension_length": 35.0,
    "stiffness": 700.0,
    "damping": 50.0,
    "motor_speed": 14.0,
    "max_torque": 250_000.0,
}


def _build_shape_vertices(
    shape_type: str,
    width: float,
    height: float,
    poly_radii: list[float],
    offset: tuple[float, float] = (0.0, 0.0),
) -> list[tuple[float, float]]:
    ox, oy = offset
    hw, hh = width / 2.0, height / 2.0

    if shape_type == "box":
        verts = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
    elif shape_type == "triangle":
        apex_shift = (poly_radii[0] - 0.8) * width * 0.6
        verts = [(-hw, hh), (hw, hh), (apex_shift, -hh)]
    else:
        n = len(poly_radii)
        verts = [
            (math.cos(2 * math.pi * i / n) * hw * r_mult, math.sin(2 * math.pi * i / n) * hh * r_mult)
            for i, r_mult in enumerate(poly_radii)
        ]

    return [(x + ox, y + oy) for x, y in verts]


def _regular_polygon_vertices(radius: float, sides: int) -> list[tuple[float, float]]:
    return [
        (math.cos(2 * math.pi * i / sides) * radius, math.sin(2 * math.pi * i / sides) * radius)
        for i in range(sides)
    ]


class Car:
    def __init__(
        self,
        space: pymunk.Space,
        start_pos: tuple[float, float],
        genome: dict | None = None,
        color=(76, 175, 80),
        is_elite: bool = False,
    ):
        self.space = space
        self.genome = {**DEFAULT_GENOME, **(genome or {})}
        self.color = color
        self.is_elite = is_elite
        self.chassis_shapes: list[pymunk.Poly] = []
        self.wheels: list[tuple[pymunk.Body, pymunk.Shape]] = []
        self.constraints = []

        self.start_x = start_pos[0]
        self.alive = True
        self.max_distance = 0.0
        self.time_since_progress = 0.0

        car_filter = pymunk.ShapeFilter(group=1)

        sx, sy = start_pos
        w = self.genome["chassis_width"]
        h = self.genome["chassis_height"]
        poly_radii = self.genome["poly_radii"]

        # 1. Alváz (+ opcionális tető-alakzat)
        main_verts = _build_shape_vertices(self.genome["chassis_shape"], w, h, poly_radii)
        parts_verts = [main_verts]

        top_addon = self.genome.get("top_addon", "none")
        if top_addon != "none":
            tw = w * self.genome["top_scale"]
            th = h * self.genome["top_scale"]
            top_offset = (w * self.genome["top_offset_x"], -(h / 2.0 + th / 2.0 - 4.0))
            parts_verts.append(_build_shape_vertices(top_addon, tw, th, poly_radii, offset=top_offset))

        total_mass = 10.0 + (3.5 if len(parts_verts) > 1 else 0.0)
        part_mass = total_mass / len(parts_verts)
        total_moment = sum(pymunk.moment_for_poly(part_mass, verts) for verts in parts_verts)

        self.chassis_body = pymunk.Body(total_mass, total_moment)
        self.chassis_body.position = (sx, sy)

        for verts in parts_verts:
            shape = pymunk.Poly(self.chassis_body, verts)
            shape.friction = 0.7
            shape.filter = car_filter
            self.chassis_shapes.append(shape)

        self.space.add(self.chassis_body, *self.chassis_shapes)

        # 2. Kerekek (változó számú, kör vagy sokszög), rugózás, motor
        susp_len = self.genome["suspension_length"]

        for w_spec in self.genome["wheels"]:
            offset_x = w * w_spec["offset_x"]
            radius = w_spec["radius"]
            sides = w_spec.get("sides", 0)
            wheel_mass = 3.0

            if sides >= 3:
                w_verts = _regular_polygon_vertices(radius, sides)
                wheel_moment = pymunk.moment_for_poly(wheel_mass, w_verts)
                wheel_body = pymunk.Body(wheel_mass, wheel_moment)
                wheel_shape = pymunk.Poly(wheel_body, w_verts)
            else:
                wheel_moment = pymunk.moment_for_circle(wheel_mass, 0, radius)
                wheel_body = pymunk.Body(wheel_mass, wheel_moment)
                wheel_shape = pymunk.Circle(wheel_body, radius)

            wheel_body.position = (sx + offset_x, sy + susp_len)
            wheel_shape.friction = 1.8
            wheel_shape.filter = car_filter
            self.space.add(wheel_body, wheel_shape)
            self.wheels.append((wheel_body, wheel_shape))

            groove = pymunk.GrooveJoint(
                self.chassis_body,
                wheel_body,
                (offset_x, 5),
                (offset_x, susp_len + 15),
                (0, 0),
            )
            spring = pymunk.DampedSpring(
                self.chassis_body,
                wheel_body,
                (offset_x, 0),
                (0, 0),
                rest_length=susp_len,
                stiffness=self.genome["stiffness"],
                damping=self.genome["damping"],
            )
            motor = pymunk.SimpleMotor(wheel_body, self.chassis_body, self.genome["motor_speed"])
            motor.max_force = self.genome["max_torque"]

            self.space.add(groove, spring, motor)
            self.constraints.extend([groove, spring, motor])

    @property
    def distance(self) -> float:
        return self.chassis_body.position.x - self.start_x

    def update_progress(self, dt: float, timeout: float = 3.5):
        """Ha az autó 'timeout' másodpercig nem jut előrébb, kiesik."""
        if not self.alive:
            return

        current_dist = self.distance
        if current_dist > self.max_distance + 6.0:
            self.max_distance = current_dist
            self.time_since_progress = 0.0
        else:
            self.time_since_progress += dt

        if self.time_since_progress >= timeout or self.chassis_body.position.y > 1200:
            self.kill()

    def kill(self):
        """Kiesett autó eltávolítása a fizikai térből."""
        if not self.alive:
            return
        self.alive = False
        self.space.remove(*self.constraints)
        self.space.remove(self.chassis_body, *self.chassis_shapes)
        for wheel_body, wheel_shape in self.wheels:
            self.space.remove(wheel_body, wheel_shape)

    def get_state(self) -> dict:
        return {
            "chassis": {
                "x": round(self.chassis_body.position.x, 1),
                "y": round(self.chassis_body.position.y, 1),
                "angle": round(self.chassis_body.angle, 3),
            },
            "wheels": [
                {
                    "x": round(body.position.x, 1),
                    "y": round(body.position.y, 1),
                    "angle": round(body.angle, 3),
                    "r": shape.radius if isinstance(shape, pymunk.Circle) else None,
                }
                for body, shape in self.wheels
            ],
        }