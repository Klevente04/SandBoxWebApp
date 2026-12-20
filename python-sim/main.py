from src.simulation import CarSimulation
from src.car import DEFAULT_GENOME


def main():
    sim = CarSimulation(seed=42)
    sim.spawn_car(genome=DEFAULT_GENOME)
    sim.run_visual()


if __name__ == "__main__":
    main()