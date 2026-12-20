import random

# Az egyes gének megengedett min/max határai
GENE_BOUNDS = {
    "chassis_width": (55.0, 145.0),
    "chassis_height": (16.0, 45.0),
    "wheel_radius_back": (12.0, 38.0),
    "wheel_radius_front": (12.0, 38.0),
    "suspension_length": (18.0, 55.0),
    "stiffness": (200.0, 1400.0),
    "damping": (15.0, 120.0),
    "motor_speed": (6.0, 26.0),
    "max_torque": (100_000.0, 450_000.0),
}


def random_genome() -> dict:
    """Teljesen véletlenszerű autó-genom létrehozása."""
    return {
        gene: round(random.uniform(low, high), 2)
        for gene, (low, high) in GENE_BOUNDS.items()
    }


def crossover(parent1: dict, parent2: dict) -> dict:
    """Két szülő génjeinek keverése."""
    child = {}
    for gene in GENE_BOUNDS:
        # 50-50% eséllyel örökli az egyik vagy másik szülőtől
        child[gene] = parent1[gene] if random.random() < 0.5 else parent2[gene]
    return child


def mutate(genome: dict, mutation_rate: float = 0.25, strength: float = 0.2) -> dict:
    """Véletlenszerű apró módosítások a géneken a megengedett határokon belül."""
    mutated = dict(genome)
    for gene, (low, high) in GENE_BOUNDS.items():
        if random.random() < mutation_rate:
            span = high - low
            delta = random.uniform(-span * strength, span * strength)
            mutated[gene] = round(max(low, min(high, mutated[gene] + delta)), 2)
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
    # Rendezés elért távolság szerint csökkenő sorrendbe
    ranked = sorted(scored_genomes, key=lambda item: item[0], reverse=True)

    next_gen: list[tuple[dict, bool]] = []

    # 1. Elitizmus: a legjobb pár autó változatlanul továbbjut
    for _, genome in ranked[:elite_count]:
        next_gen.append((dict(genome), True))

    # 2. Pár teljesen új véletlen autó, hogy ne ragadjon be az evolúció
    for _ in range(fresh_random_count):
        if len(next_gen) < pop_size:
            next_gen.append((random_genome(), False))

    # 3. A maradék helyeket keresztezéssel + mutációval töltjük fel
    while len(next_gen) < pop_size:
        p1 = tournament_select(ranked)
        p2 = tournament_select(ranked)
        child = mutate(crossover(p1, p2))
        next_gen.append((child, False))

    return next_gen