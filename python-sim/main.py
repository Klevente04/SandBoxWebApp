from src.simulation import CarSimulation


def main():
    sim = CarSimulation(seed=42)
    sim.run_evolution_visual(pop_size=20)


if __name__ == "__main__":
    main()