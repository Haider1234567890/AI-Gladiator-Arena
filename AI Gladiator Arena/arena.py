import numpy as np

WIDTH = 30
HEIGHT = 30

arena = np.zeros((HEIGHT, WIDTH))

# Randomly generate resources
for i in range(30):

    x = np.random.randint(0, WIDTH)
    y = np.random.randint(0, HEIGHT)

    arena[y][x] = 1

def calculate_fitness(agent):

    agent.resources_collected = 0
    agent.enemies_defeated = 0
    agent.health_remaining = 0
    agent.survival_time = 0

    return agent.resources_collected * 10 + agent.enemies_defeated * 20 + agent.health_remaining * 5 + agent.survival_time * 2