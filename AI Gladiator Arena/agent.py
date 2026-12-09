
import numpy as np
import random


class Agent:

    def __init__(self, genes=None):

        if genes is None:
            self.genes = {
                "health":       random.uniform(50, 100),
                "energy":       random.uniform(50, 100),
                "speed":        random.uniform(1, 5),
                "strength":     random.uniform(8, 20), 
                "defence":      random.uniform(1, 10),
                "vision":       random.uniform(2, 10),
                "intelligence": random.uniform(1, 10),
            }
        else:
            self.genes = genes.copy()

        self.max_health = self.genes["health"]
        self.max_energy = self.genes["energy"]

        self.health = self.max_health
        self.energy = self.max_energy

        self.alive = True
        self.fitness = 0

        self.action = "idle"

        
    def make_decision(self, enemy):

        if not self.alive:
            return "dead"

        distance = enemy["distance"]
        enemy_health = enemy["health"]

        health_percentage = self.health / self.max_health
        energy_percentage = self.energy / self.max_energy

        intelligence = self.genes["intelligence"]

        # Low energy: recover stamina
        if energy_percentage < 0.15:
            return "rest"

        # Low health: decide whether to retreat
        if health_percentage < 0.25:

            if intelligence >= 6:
                return "retreat"

            elif random.random() < 0.5:
                return "defend"

            else:
                return "attack"

        # Enemy is weak: pursue aggressively
        if enemy_health < 5:
            return "pursue"

        # Enemy is within vision
        if distance <= self.genes["vision"]:

            if distance <= 4.5:
                return "attack"

            return "pursue"

        # Enemy is not visible: search for it
        return "pursue"


    # --------------------------------
    # ENERGY MANAGEMENT
    # --------------------------------

    def use_energy(self, amount):

        self.energy -= amount

        self.energy = max(0, self.energy)


    def recover_energy(self, amount):

        self.energy = min(
            self.max_energy,
            self.energy + amount
        )


    # --------------------------------
    # DAMAGE AND HEALTH
    # --------------------------------

    def take_damage(self, damage):
        self.health -= damage
        if self.health <= 0:
            self.health = 0
            self.alive = False
            self.action = "dead"


    # --------------------------------
    # STATUS
    # --------------------------------

    def display_status(self):

        print("\n--- AGENT STATUS ---")

        print("Health:", self.health)
        print("Energy:", self.energy)
        print("Action:", self.action)
        print("Alive:", self.alive)
        print("Genes:", self.genes)


# TEST THE AGENT

agent = Agent()

enemy = {
    "distance": 3,
    "health": 20
}

decision = agent.make_decision(enemy)

print("Agent decision:", decision)

agent.display_status()
