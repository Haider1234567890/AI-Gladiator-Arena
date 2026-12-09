import random

# Gene limits — keep evolution within sensible ranges
BOUNDS = {
    "health":       (10, 200),
    "energy":       (10, 200),
    "speed":        (0.5, 20),
    "strength":     (1, 60), 
    "defence":      (0, 30),
    "vision":       (1, 30),
    "intelligence": (1, 10),
}

def mutate(genes):
    new_genes = genes.copy()

    for gene in new_genes:
        if random.random() < 0.2:
            change = random.uniform(-2, 2)
            new_genes[gene] += change

    # Clamp every gene to its allowed range
    for g, (lo, hi) in BOUNDS.items():
        new_genes[g] = max(lo, min(hi, new_genes[g]))

    return new_genes

def crossover(parent1, parent2):
    child = {}
    for gene in parent1:
        child[gene] = random.choice([parent1[gene], parent2[gene]])
    return child