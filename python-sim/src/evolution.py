import random

# Az egyes gének megengedett min/max határai
GENE_BOUNDS = {
    "chassis_width": (55.0, 145.0),
    "chassis_height": (16.0, 45.0),
    "top_scale": (0.35, 0.85),
    "top_offset_x": (-0.28, 0.28),
    "suspension_length": (18.0, 55.0),
    "stiffness": (200.0, 1400.0),
    "damping": (15.0, 120.0),
    "motor_speed": (6.0, 26.0),
    "max_torque": (100_000.0, 450_000.0),
}

WHEEL_RADIUS_BOUNDS = (12.0, 38.0)
WHEEL_OFFSET_BOUNDS = (-0.45, 0.45)

CHASSIS_SHAPES = ["box", "triangle", "polygon"]
TOP_ADDONS = ["none", "box", "triangle", "polygon"]
WHEEL_SIDES = [0, 0, 3, 4, 5, 6]  # 0 = szabályos kör, 3..6 = sokszög kerék


def _random_wheel() -> dict:
    return {
        "offset_x": round(random.uniform(*WHEEL_OFFSET_BOUNDS), 2),
        "radius": round(random.uniform(*WHEEL_RADIUS_BOUNDS), 1),
        "sides": random.choice(WHEEL_SIDES),
    }


def random_genome() -> dict:
    """Teljesen véletlenszerű autó-genom létrehozása változó alakzatokkal."""
    genome = {
        gene: round(random.uniform(low, high), 2)
        for gene, (low, high) in GENE_BOUNDS.items()
    }
    genome["chassis_shape"] = random.choice(CHASSIS_SHAPES)
    genome["top_addon"] = random.choice(TOP_ADDONS)
    genome["poly_radii"] = [round(random.uniform(0.55, 1.05), 2) for _ in range(6)]
    genome["wheels"] = [_random_wheel() for _ in range(random.randint(1, 4))]
    return genome


def crossover(parent1: dict, parent2: dict) -> dict:
    """Két szülő génjeinek keverése."""
    child = {}
    for gene in GENE_BOUNDS:
        child[gene] = parent1[gene] if random.random() < 0.5 else parent2[gene]

    child["chassis_shape"] = parent1["chassis_shape"] if random.random() < 0.5 else parent2["chassis_shape"]
    child["top_addon"] = parent1["top_addon"] if random.random() < 0.5 else parent2["top_addon"]
    child["poly_radii"] = [
        p1 if random.random() < 0.5 else p2
        for p1, p2 in zip(parent1["poly_radii"], parent2["poly_radii"])
    ]

    base_wheels = parent1["wheels"] if random.random() < 0.5 else parent2["wheels"]
    other_wheels = parent2["wheels"] if base_wheels is parent1["wheels"] else parent1["wheels"]
    child["wheels"] = [
        dict(other_wheels[i]) if (i < len(other_wheels) and random.random() < 0.5) else dict(w)
        for i, w in enumerate(base_wheels)
    ]
    return child


def mutate(genome: dict, mutation_rate: float = 0.25, strength: float = 0.2) -> dict:
    """Véletlenszerű módosítások a géneken és alakzatokon."""
    mutated = dict(genome)
    mutated["poly_radii"] = list(genome["poly_radii"])
    mutated["wheels"] = [dict(w) for w in genome["wheels"]]

    for gene, (low, high) in GENE_BOUNDS.items():
        if random.random() < mutation_rate:
            span = high - low
            delta = random.uniform(-span * strength, span * strength)
            mutated[gene] = round(max(low, min(high, mutated[gene] + delta)), 2)

    for i in range(len(mutated["poly_radii"])):
        if random.random() < mutation_rate:
            val = mutated["poly_radii"][i] + random.uniform(-0.18, 0.18)
            mutated["poly_radii"][i] = round(max(0.45, min(1.15, val)), 2)

    if random.random() < 0.12:
        mutated["chassis_shape"] = random.choice(CHASSIS_SHAPES)

    if random.random() < 0.15:
        mutated["top_addon"] = random.choice(TOP_ADDONS)

    for w in mutated["wheels"]:
        if random.random() < mutation_rate:
            w["radius"] = round(max(WHEEL_RADIUS_BOUNDS[0], min(WHEEL_RADIUS_BOUNDS[1], w["radius"] + random.uniform(-5, 5))), 1)
        if random.random() < mutation_rate:
            w["offset_x"] = round(max(WHEEL_OFFSET_BOUNDS[0], min(WHEEL_OFFSET_BOUNDS[1], w["offset_x"] + random.uniform(-0.12, 0.12))), 2)
        if random.random() < 0.15:
            w["sides"] = random.choice(WHEEL_SIDES)

    if random.random() < 0.15:
        if len(mutated["wheels"]) < 4 and (len(mutated["wheels"]) == 1 or random.random() < 0.55):
            mutated["wheels"].append(_random_wheel())
        elif len(mutated["wheels"]) > 1:
            mutated["wheels"].pop(random.randrange(len(mutated["wheels"])))

    return mutated


def tournament_select(scored_genomes: list[tuple[float, dict]], k: int = 3) -> dict:
    """Kiválaszt k véletlen autót, és a legtovább jutottat adja vissza szülőnek."""
    contenders = random.sample(scored_genomes, min(k, len(scored_genomes)))
    contenders.sort(key=lambda item: item[0], reverse=True)
    return contenders[0][1]


def evolve_population(
    scored_genomes: list[tuple[float, dict]],
    pop_size: int,
    elite_count: int = 3,
    fresh_random_count: int = 2,
) -> list[tuple[dict, bool]]:
    """
    Új generáció összeállítása.
    Visszatérési érték: [(genome, is_elite), ...]
    """
    ranked = sorted(scored_genomes, key=lambda item: item[0], reverse=True)
    next_gen: list[tuple[dict, bool]] = []

    for _, genome in ranked[:elite_count]:
        next_gen.append((dict(genome), True))

    for _ in range(fresh_random_count):
        if len(next_gen) < pop_size:
            next_gen.append((random_genome(), False))

    while len(next_gen) < pop_size:
        p1 = tournament_select(ranked)
        p2 = tournament_select(ranked)
        child = mutate(crossover(p1, p2))
        next_gen.append((child, False))

    return next_gen