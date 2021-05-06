from pyeasyga.pyeasyga import GeneticAlgorithm


def fitness (individual, data):
    """
    Choose only 2 fruits, with the maximum profit.
    """
    f = 0
    if individual.count(1) == 2:
        for (selected, (fruit, profit)) in zip(individual, data.items()):
            if selected:
                f += profit
    return f


def pyeasyga_example():
    data = {'pear': 50,  # Fruit and its proffit
            'apple': 35,
            'banana': 40,
            'watermelon': 60}
    ga = GeneticAlgorithm(data,
                          population_size=10,
                          generations=20,
                          crossover_probability=0.8,
                          mutation_probability=0.05,
                          elitism=True,
                          maximise_fitness=True)
    ga.fitness_function = fitness
    ga.run()
    best = ga.best_individual()
    value = best[0]
    selected_keys = [b == 1 for b in best[1]]
    keys = [k for i, k in enumerate(data.keys())
            if selected_keys[i]]
    print('Best result', value,
          'Choosen fruits are', keys)


if __name__ == '__main__':
    pyeasyga_example()
