
from agent import Agent
from evolution import mutate, crossover
from battle import Battle

# SETTINGS
POPULATION_SIZE = 20
GENERATIONS = 100

# Create two populations
alpha = [Agent() for _ in range(POPULATION_SIZE)]
beta = [Agent() for _ in range(POPULATION_SIZE)]

# Select the best evolved agent
best_alpha = max(
    alpha,
    key=lambda agent: agent.fitness
)

best_beta = max(
    beta,
    key=lambda agent: agent.fitness
)

# Start the gladiator battle
battle = Battle(best_alpha, best_beta)

battle.run()


def evolve(population):

    # 1. Evaluate fitness
    for agent in population:
        # Run survival simulation here
        pass

    # 2. Sort by fitness
    population.sort(
        key=lambda a: a.fitness,
        reverse=True
    )

    # 3. Keep the best agents
    survivors = population[:5]

    # 4. Create next generation
    new_population = survivors.copy()

    while len(new_population) < POPULATION_SIZE:

        parent1, parent2 = __import__("random").choices(
            survivors, k=2
        )

        genes = crossover(
            parent1.genes,
            parent2.genes
        )

        genes = mutate(genes)

        new_population.append(Agent(genes))

    return new_population

def evaluate(agent, reference):
    # fresh battle each time
    b = Battle(Agent(agent.genes), Agent(reference.genes))
    b.run()
    if b.winner == "Alpha":
        agent.fitness = 1.0
    elif b.winner == "Draw":
        agent.fitness = 0.5
    else:
        agent.fitness = 0.0

# EVOLUTION PHASE
for generation in range(GENERATIONS):

    alpha = evolve(alpha)
    beta = evolve(beta)

# FINAL BATTLE
# Take the best agent from each population
# Transfer them into the combat arena
# Run the battle until a winner is decided
