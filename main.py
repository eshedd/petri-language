import argparse
import numpy as np

from scripts.reality import World


NAMES = [
    'blinky', 'pinky', 'inky', 'clyde'
]


def main(width: int, height: int, seed: int):
    np.random.seed(seed)
    world = World(width, height)
    # population = 5
    # np.random.uniform(0, width, population).astype(int)
    # np.random.uniform(0, height, population).astype(int)
    person_a = world.create_person(0, 2, 'A')
    person_b = world.create_person(6, 2, 'B')

    world.show()
    print(world.population)

    person_a.perceive(world)
    person_a.stats(world)
    # world.population[0].act(world)
    # person_b.perceive(world)
    # person_b.stats(world)
    person_a.show_network()


if __name__ == '__main__':
    # TODO: figure out what to put in description
    parser = argparse.ArgumentParser(description='Insert description.')
    parser.add_argument('width', type=int, help='width of the map')
    parser.add_argument('height', type=int, help='height of the map')
    parser.add_argument('-l', '--seed', default=1, type=int,
                        help='set random seed')

    args = parser.parse_args()
    main(args.width, args.height, args.seed)


# TODO
# attention towards the novelties in the environment (e.g. new sounds, new objects)
# introduce mutation chances changing with individual and environment
# consolidate memories during a sleep cycle?
# https://www.simplypsychology.org/memory.html
# feed, then wander
# inner product of fourier
# add muted feature when speaking and control with human_audible in Mouth.speak

# Score Metrics:
# score similarity of connections between sounds and objects in memory(?)
# score by performance on a "test" to see what they've learned(?)
# score by how many generations they've survived(?)
# score by how many offspring they've had(?)


# Experiment 1 Steps:
# 1. Create a world with people A and B
# 2. Create one inanimate Z
# 3. Person A and B perceives world for few iterations
# 4. Person B speaks about object
# 5. Person A perceives speech and connects speech to surroundings
# 6. Repeat a few iterations
# 7. TEST: Person A perceives object and speaks about it,
#          Person B perceives speech and recalls object with x confidence
# 8. Use confidence to score performance and LEARN

# long-term memory
#   explicit/declariative
#       semantic memory (noetic consciousness) -> no self-awareness; object knowledge
#           Person A perceives object -> memory of object and its qualities
#       episodic memory (autonoetic consciousness) -> autobiographical
#           Person A perceives event -> self + when/where/what happened
# When -> timestamp
# Where -> coordinates
# What -> all perceived(?) objects + outcome
#   weight episodic memories with novel/important outcomes

# Person A perceives object A -> receives pos reward
# -> episodic mem (who, what, where, when) Person A perceive object A (timestamp, coord) -> pos reward (timestamp, coord)

# https://github.com/yonatanrozin/Modular-Pink-Trombone?utm_source=chatgpt.com
# https://github.com/davidmarttila/vocal-tract-grad?utm_source=chatgpt.com

# https://vvolhejn.com/blog/2026-08-17-samuel
# https://github.com/vvolhejn/samuel