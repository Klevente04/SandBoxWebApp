import pymunk

DEFAULT_GENOME = {
    "chassis_width": 100,
    "chassis_height": 28,
    "wheel_radius_back": 22,
    "wheel_radius_front": 20,
    "suspension_length": 35,
    "stiffness": 700,
    "damping": 50,
    "motor_speed": 14.0,     # rad/s (pozitív = jobbra gurul)
    "max_torque": 250_000,   # motor nyomatéka
}


class Car:
    def __init__(self, space: pymunk.Space, start_pos: tuple[float, float], genome: dict | None = None, color=(76, 175, 80)):
        self.space = space
        self.genome = {**DEFAULT_GENOME, **(genome or {})}
        self.color = color
        self.wheels = []
        self.constraints = []

        car_filter = pymunk.ShapeFilter(group=1)

        sx, sy = start_pos
        w = self.genome["chassis_width"]
        h = self.genome["chassis_height"]

        # Alváz (Chassis)
        chassis_mass = 10.0
        chassis_moment = pymunk.moment_for_box(chassis_mass, (w, h))
        self.chassis_body = pymunk.Body(chassis_mass, chassis_moment)
        self.chassis_body.position = (sx, sy)

        self.chassis_shape = pymunk.Poly.create_box(self.chassis_body, (w, h))
        self.chassis_shape.friction = 0.7
        self.chassis_shape.filter = car_filter
        self.space.add(self.chassis_body, self.chassis_shape)

        # 2. Hátsó és első kerék + rugózás + motor
        wheel_specs = [
            (-w * 0.38, self.genome["wheel_radius_back"]),
            (w * 0.38, self.genome["wheel_radius_front"]),
        ]

        susp_len = self.genome["suspension_length"]

        for offset_x, radius in wheel_specs:
            wheel_mass = 3.0
            wheel_moment = pymunk.moment_for_circle(wheel_mass, 0, radius)
            wheel_body = pymunk.Body(wheel_mass, wheel_moment)
            wheel_body.position = (sx + offset_x, sy + susp_len)

            wheel_shape = pymunk.Circle(wheel_body, radius)
            wheel_shape.friction = 1.8
            wheel_shape.filter = car_filter
            self.space.add(wheel_body, wheel_shape)
            self.wheels.append((wheel_body, wheel_shape))

            # Sín (GrooveJoint): csak függőlegesen engedi rugózni a kereket
            groove = pymunk.GrooveJoint(
                self.chassis_body,
                wheel_body,
                (offset_x, 5),
                (offset_x, susp_len + 15),
                (0, 0),
            )

            # Rugó + lengéscsillapító
            spring = pymunk.DampedSpring(
                self.chassis_body,
                wheel_body,
                (offset_x, 0),
                (0, 0),
                rest_length=susp_len,
                stiffness=self.genome["stiffness"],
                damping=self.genome["damping"],
            )

            # Motor (a wheel -> chassis sorrend miatt a pozitív sebesség jobbra hajt)
            motor = pymunk.SimpleMotor(wheel_body, self.chassis_body, self.genome["motor_speed"])
            motor.max_force = self.genome["max_torque"]

            self.space.add(groove, spring, motor)
            self.constraints.extend([groove, spring, motor])

    @property
    def distance(self) -> float:
        return self.chassis_body.position.x

    def get_state(self) -> dict:
        """Képkocka állapotának kiolvasása (később a Vue JSON visszajátszáshoz)."""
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
                    "r": shape.radius,
                }
                for body, shape in self.wheels
            ],
        }