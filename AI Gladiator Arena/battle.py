
import random
import math


class Battle:

    def __init__(self, agent1, agent2):

        self.agent1 = agent1
        self.agent2 = agent2

        # Arena settings
        self.arena_width = 15
        self.arena_height = 15

        # Maximum battle duration
        self.max_turns = 300

        self.turn = 0
        self.finished = False
        self.winner = None

        # Starting positions
        agent1.x = 2
        agent1.y = 15

        agent2.x = 13
        agent2.y = 15

        # Combat states
        agent1.defending = False
        agent2.defending = False

        agent1.dodging = False
        agent2.dodging = False

    # --------------------------------
    # MOVEMENT TOWARDS ENEMY
    # --------------------------------

    def move_towards(self, agent, enemy):

        dx = enemy.x - agent.x
        dy = enemy.y - agent.y

        distance = math.sqrt(dx**2 + dy**2)

        if distance == 0:
            return

        speed = agent.genes["speed"]

        # Normalise direction
        dx /= distance
        dy /= distance

        agent.x += dx * speed
        agent.y += dy * speed

        agent.use_energy(2)


    # --------------------------------
    # MOVEMENT AWAY FROM ENEMY
    # --------------------------------

    def move_away(self, agent, enemy):

        dx = agent.x - enemy.x
        dy = agent.y - enemy.y

        distance = math.sqrt(dx**2 + dy**2)

        if distance == 0:
            return

        speed = agent.genes["speed"]

        # Normalise direction
        dx /= distance
        dy /= distance

        agent.x += dx * speed
        agent.y += dy * speed

        agent.use_energy(2)


    # --------------------------------
    # DODGE
    # --------------------------------

    def dodge(self, agent, enemy):

        if agent.energy < 8:
            return

        dx = enemy.x - agent.x
        dy = enemy.y - agent.y

        distance = math.sqrt(dx**2 + dy**2)

        if distance == 0:
            return

        speed = agent.genes["speed"]

        # Move sideways relative to enemy
        agent.x += (dy / distance) * speed * 2
        agent.y -= (dx / distance) * speed * 2

        agent.use_energy(8)


    # --------------------------------
    # KEEP AGENT INSIDE ARENA
    # --------------------------------

    def keep_inside_arena(self, agent):

        agent.x = max(
            0, min(self.arena_width - 1, agent.x)
        )

        agent.y = max(
            0, min(self.arena_height - 1, agent.y)
        )


    # --------------------------------
    # ACTION NORMALISATION
    # --------------------------------

    def choose_action(self, agent, enemy):

        observation = self.get_observation(
            agent, enemy
        )

        action = agent.make_decision(observation)

        # Handle old or unrecognised action names
        aliases = {
            "fight": "attack",
            "regroup": "rest",
            "idle": "pursue"
        }

        action = aliases.get(action, action)

        valid_actions = [
            "attack",
            "pursue",
            "retreat",
            "forward",
            "backward",
            "defend",
            "dodge",
            "rest"
        ]

        if action not in valid_actions:
            action = "pursue"

        distance = self.get_distance(agent, enemy)

        # Cannot attack from too far away
        if action == "attack" and distance > 1.5:
            action = "pursue"

        # Pursuing means attacking once in range
        if action == "pursue" and distance <= 1.5:
            action = "attack"

        return action


    # --------------------------------
    # RESOLVE MOVEMENT
    # --------------------------------

    def resolve_movement(self, agent, enemy, action):

        if action in ["pursue", "forward"]:
            self.move_towards(agent, enemy)

        elif action in ["retreat", "backward"]:
            self.move_away(agent, enemy)

        elif action == "dodge":
            self.dodge(agent, enemy)

        self.keep_inside_arena(agent)


    # --------------------------------
    # RESOLVE ATTACKS
    # --------------------------------

    def resolve_attacks(self, actions):

        attacks = []

        # Calculate both attacks before applying damage
        for attacker, defender, action in actions:

            if action != "attack":
                continue

            if attacker.energy < 10:
                continue

            if self.get_distance(attacker, defender) > 1.5:
                continue

            attacker.use_energy(10)

            damage = attacker.genes["strength"]

            # Defender reduces damage
            if defender.defending:
                damage *= 0.4

            # Dodge can avoid damage
            elif defender.dodging:
                if random.random() < 0.6:
                    damage = 0

            # Apply defence as a damage reduction
            damage = max(
                0,
                damage - defender.genes["defence"] * 0.25
            )

            attacks.append((attacker, defender, damage))

        # Apply all damage after calculating attacks
        for attacker, defender, damage in attacks:

            defender.health -= damage

            if defender.health <= 0:
                defender.health = 0
                defender.alive = False

            print(
                "Damage:",
                round(damage, 2)
            )

        # --------------------------------
        # DISTANCE CALCULATION
        # --------------------------------

    def get_distance(self, a, b):

        return math.sqrt(
            (a.x - b.x) ** 2 +
            (a.y - b.y) ** 2
        )


    # --------------------------------
    # GET ENEMY INFORMATION
    # --------------------------------

    def get_observation(self, agent, enemy):
        return {
            "distance": self.get_distance(agent, enemy),
            "health":   enemy.health,
            "energy":   enemy.energy,
            "x":        enemy.x,
            "y":        enemy.y,
        }

    # --------------------------------
    # MOVEMENT
    # --------------------------------

    def move(self, agent, direction):

        speed = agent.genes["speed"]

        if direction == "forward":
            agent.x += speed

        elif direction == "backward":
            agent.x -= speed

        elif direction == "up":
            agent.y -= speed

        elif direction == "down":
            agent.y += speed

        # Keep agent inside arena
        agent.x = max(0, min(
            self.arena_width - 1, agent.x
        ))

        agent.y = max(0, min(
            self.arena_height - 1, agent.y
        ))

        agent.use_energy(2)


    # --------------------------------
    # ATTACK
    # --------------------------------

    def attack(self, attacker, defender):
        #damage = max(1.0, damage)   # every hit does at least 1 HP
        if attacker.energy < 10:
            return
        attacker.use_energy(10)

        raw = attacker.genes["strength"]

        # Defence gives 0–70% mitigation, never 100%, never a flat wall
        mitigation = min(0.7, defender.genes["defence"] * 0.05)
        damage = raw * (1 - mitigation)

        # Defending stance halves it
        if defender.defending:
            damage *= 0.5

        if random.random() < 0.15:      # 15% crit
            damage *= 2
            print("  CRIT!")

        # Dodging may avoid entirely
        if defender.dodging and random.random() < 0.6:
            print("Attack dodged!")
            return

        defender.take_damage(damage)
        print(
            f"Attack: raw={raw:.2f}  mitigation={mitigation:.2f}  "
            f"dealt={damage:.2f}  defender_hp={defender.health:.2f}"
        )


    # --------------------------------
    # DEFEND
    # --------------------------------

    def defend(self, agent):

        agent.defending = True

        agent.use_energy(3)


    # --------------------------------
    # DODGE
    # --------------------------------

    def dodge(self, agent, enemy):

        if agent.energy < 8:
            return

        agent.dodging = True

        agent.use_energy(8)

        # Move away from enemy
        direction = 1 if agent.x < enemy.x else -1

        agent.x += direction * -agent.genes["speed"]

        agent.x = max(0, min(
            self.arena_width - 1, agent.x
        ))


    # --------------------------------
    # RECOVER ENERGY
    # --------------------------------

    def recover(self, agent):

        agent.recover_energy(15)


    # --------------------------------
    # EXECUTE ACTION
    # --------------------------------

    def execute_action(self, agent, enemy, action):

        agent.defending = False
        agent.dodging = False

        if action == "attack":
            self.attack(agent, enemy)

        elif action == "forward":
            self.move(agent, "forward")

        elif action == "backward":
            self.move(agent, "backward")

        elif action == "defend":
            self.defend(agent)

        elif action == "dodge":
            self.dodge(agent, enemy)

        elif action == "rest":
            self.recover(agent)

        elif action == "retreat":
            self.move(agent, "backward")

        elif action == "pursue":
            self.move(agent, "forward")


    # --------------------------------
    # BATTLE LOOP
    # --------------------------------

    def run(self):

        while not self.finished and self.turn < self.max_turns:

            self.turn += 1

            print("\nTURN:", self.turn)

            # Reset temporary combat states
            self.agent1.defending = False
            self.agent2.defending = False
            self.agent1.dodging = False
            self.agent2.dodging = False

            # Get observations
            observation1 = self.get_observation(self.agent1, self.agent2)
            observation2 = self.get_observation(self.agent2, self.agent1)

            # Ask each AI to make a decision
            action1 = self.agent1.make_decision(observation1)
            action2 = self.agent2.make_decision(observation2)

            # Recover energy
            if action1 == "rest":
                self.agent1.recover_energy(25)     # ← change 15 to 25

            if action2 == "rest":
                self.agent2.recover_energy(25)     # ← change 15 to 25

            # Execute decisions
            # Both decisions are selected before either action executes
            self.execute_action(
                self.agent1, self.agent2, action1
            )

            self.execute_action(
                self.agent2, self.agent1, action2
            )

            # Display status
            print("Agent 1:", action1)
            print("Agent 2:", action2)

            print("Agent 1 health:", self.agent1.health)
            print("Agent 2 health:", self.agent2.health)

            # Check for death
            if not self.agent1.alive and not self.agent2.alive:
                self.winner = "Draw"
                self.finished = True

            elif not self.agent1.alive:
                self.winner = "Agent 2"

                self.finished = True

            elif not self.agent2.alive:
                self.winner = "Agent 1"

                self.finished = True

        # Maximum turn limit
        if not self.finished:

            health1 = self.agent1.health / self.agent1.max_health
            health2 = self.agent2.health / self.agent2.max_health

            if health1 > health2:
                self.winner = "Agent 1"

            elif health2 > health1:
                self.winner = "Agent 2"

            else:
                self.winner = "Draw"

        print("\n======================")
        print("BATTLE FINISHED")
        print("WINNER:", self.winner)
        print("TURNS:", self.turn)
        print("======================")
