"""
Genetic algorithm created for minimization problem

F = C_w P_w_max + C_s P_w_max + C_bat T_bat + C_H2 V_H2 + C_FC B_FC_max + C_E B_E_max
C =
"""
import os.path
import numpy as np
from islander.model.wind import wind_restriction
from .storage import calculate_storage
from decimal import Decimal
import multiprocessing as mp
import random


manager = mp.Manager()

# Battery
previous_storage_level = 0.0

# Coefficients
C_wind = 0.2
C_solar = 0.1
C_battery = 0.02
C_h2 = 0.003
C_h2_e = 0.19
C_h2_fc = 0.25


def get_F(P_max_wind,
          N_solar,
          maximum_storage):
    """
    Objective function in the problem of minimization, without H2
    """
    return C_wind * P_max_wind + \
           C_solar * N_solar + \
           C_battery * maximum_storage


C_net = 10**8


def fitness(P_max_wind,
            N_solar,
            maximum_storage,
            net):
    constraint = C_net * np.abs(net).max()
    F = get_F(P_max_wind=P_max_wind,
              N_solar=N_solar,
              maximum_storage=maximum_storage)
    return F + constraint


def mutator(elite_population: dict,
            size: int,
            scale_wind: float = 10.0,
            scale_solar: int = 5,
            scale_storage: float = 10.0,
            max_wind: float = 2000.0,
            max_solar: int = 200,
            max_storage: float = 1000.0):
    """
    Mutate the elements of the population dict.
    Continuous values are mutated with a normal,
    """
    mutated_population = {
        'P_max_wind': np.clip(np.random.normal(loc=elite_population['P_max_wind'],
                                               scale=scale_wind,
                                               size=size),
                              a_min=0, a_max=max_wind),
        'maximum_storage': np.clip(np.random.normal(loc=elite_population['maximum_storage'],
                                                    scale=scale_storage,
                                                    size=size),
                                   a_min=0, a_max=max_storage),
        'N_solar': np.clip(elite_population['N_solar'] + np.random.randint(low=-scale_solar,
                                                                           high=scale_solar,
                                                                           size=size),
                           a_min=0, a_max=max_solar),
    }
    return mutated_population


def generator(N_samples: int,
              max_wind: float = 10000.0,
              max_solar: int = 1000,
              max_storage: float = 10000.0):
    """
    Generate a sample of the population.
    """
    population_dict = {
        'P_max_wind': np.random.uniform(low=0.0,
                                        high=max_wind,
                                        size=N_samples),
        'N_solar': np.random.randint(low=0,
                                     high=max_solar,
                                     size=N_samples),
        'maximum_storage': np.random.uniform(low=0.0,
                                             high=max_storage,
                                             size=N_samples),
    }
    return population_dict


def update_population_dict(population_1, population_2):
    for key, value in population_2.items():
        array = np.array(value)
        population_1[key] = np.concatenate([population_1[key],
                                            array])
    return population_1


def calculate_net(P_max_wind,
                  N_solar,
                  maximum_storage,
                  wind_speed,
                  wind_generation_parameter,
                  power_solar_pv,
                  consumption):
    # Wind power
    power_wind = wind_restriction(wind_speed=wind_speed,
                                  max_installed_power=P_max_wind,
                                  wind_generation_parameter=wind_generation_parameter)

    # Solar power
    power_solar = N_solar * power_solar_pv

    # Net and Batteries
    L = power_solar + power_wind - consumption
    previous_storage_level = 0.0
    net = np.empty_like(L)
    # lithium
    B_storage = np.empty_like(L)
    E_storage = np.empty_like(L)
    E_max_storage = np.empty_like(L)
    for t, l in enumerate(L):
        battery_dict = calculate_storage(previous_storage_level=previous_storage_level,
                                         exchanged_energy=l,
                                         maximum_storage=maximum_storage)
        # Saving data
        net[t] = battery_dict['N_t']
        B_storage[t] = battery_dict['B_t']
        E_storage[t] = battery_dict['E_t']
        E_max_storage[t] = battery_dict['E_max_t']
        # For next step
        previous_storage_level = battery_dict['E_max_t']
    storage_results = {'E': E_storage,
                       'B': B_storage,
                       'E_max': E_max_storage}
    return net, storage_results


def fitness_individual(fitness_array,
                       population_dict: dict,
                       p: int,
                       data_dict: dict):
    P_max_wind = population_dict['P_max_wind'][p]
    N_solar = population_dict['N_solar'][p]
    maximum_storage = population_dict['maximum_storage'][p]

    net, _ = calculate_net(P_max_wind=P_max_wind,
                           N_solar=N_solar,
                           maximum_storage=maximum_storage,
                           wind_speed=data_dict['wind_speed'],
                           wind_generation_parameter=data_dict['wind_generation_parameter'],
                           power_solar_pv=data_dict['power_solar_pv'],
                           consumption=data_dict['consumption'])

    fitness_array[p] = fitness(P_max_wind=P_max_wind,
                               N_solar=N_solar,
                               maximum_storage=maximum_storage,
                               net=net)
    population_dict['maximum_net'][p] = np.max(np.abs(net))


def fitness_population_pool(population_dict: dict,
                            size: int,
                            pool: mp.Pool,
                            data_dict: dict):
    fitness_array = manager.Array('f', range(size))
    population_dict['maximum_net'] = manager.Array('f', range(size))
    pool.starmap(fitness_individual,
                 [(fitness_array, population_dict, p, data_dict)
                  for p in range(size)])
    return fitness_array


def elite_selector(population_dict: dict,
                   fitness_array,
                   size: int):
    fitness_array = np.array(fitness_array)
    population_dict['maximum_net'] = np.array(population_dict['maximum_net'])
    index_sorted = np.argsort(fitness_array)[:size]
    elite_f = fitness_array[index_sorted]
    elite_population = {key: array[index_sorted] for key, array in population_dict.items()}
    return elite_population, elite_f


def crossover_individual(elite_population: dict,
                         new_population: dict,
                         size: int,
                         p: int):
    keys = list(elite_population.keys())
    for k in keys:
        new_population[k][p] = elite_population[k][random.choice(range(size))]
    return new_population


def crossover_pool(elite_population: dict, size: int, pool: mp.Pool):
    keys = elite_population.keys()
    new_population = {k: manager.Array('f', range(size)) for k in keys}
    pool.starmap(crossover_individual,
                 [(elite_population, new_population, size, p)
                  for p in range(size)])
    return new_population


def genetic_algorithm_pool(data_dict: dict,
                           total_population: int = 100,
                           iterations: int = 100):
    selected = total_population // 4  # Same as crossover. Mutated twice of this number
    crossoved = selected
    mutated = crossoved
    new_samples = total_population - (selected + crossoved + mutated)
    if new_samples < 0:
        raise ValueError('Too much elite population')
    print('Selected samples =', selected,
          ', mutated samples =', mutated,
          ', crossoved samples =', crossoved,
          ', new samples', new_samples)

    max_wind: float = 10 ** 7
    max_solar: int = 10 ** 6
    max_storage: float = 10 ** 7

    population_dict = {'P_max_wind': max_wind * np.zeros(total_population),
                       'N_solar': max_solar // 4 * np.ones(total_population),
                       'maximum_storage': max_storage / 4 * np.ones(total_population),
                       }

    best_fitness_array = np.empty(iterations)
    best_sample = dict()
    pool = mp.Pool()
    for i in range(iterations):
        fitness_array = fitness_population_pool(population_dict,
                                                size=total_population,
                                                pool=pool,
                                                data_dict=data_dict)
        elite_population, elite_f = elite_selector(population_dict,
                                                   fitness_array,
                                                   size=selected)

        best_fitness = elite_f[0]
        best_fitness_array[i] = best_fitness
        print('Iteration', i + 1,
              'best fitness is',
              '{:.5E}'.format(Decimal(best_fitness)))
        for k, v in elite_population.items():
            best_sample.update({k: v[0]})
            print('Best', k, '=', v[0])
        # if previous_best_fitness < elite_f[0]:  # Check no needed
        #     raise ValueError('Fitness values is not being stored correctly')
        # else:
        #     previous_best_fitness = elite_f[0]

        crossoved_population = crossover_pool(elite_population=elite_population,
                                              size=selected,
                                              pool=pool)

        mutated_population = mutator(elite_population=elite_population,
                                     size=mutated,
                                     max_wind=max_wind,
                                     max_solar=max_solar,
                                     max_storage=max_storage
                                     )

        # if new_samples > 0:  # Check no need
        new_population = generator(new_samples,
                                   max_wind=max_wind,
                                   max_solar=max_solar,
                                   max_storage=max_storage)

        population_dict = update_population_dict(elite_population, crossoved_population)
        population_dict = update_population_dict(population_dict, mutated_population)
        population_dict = update_population_dict(population_dict, new_population)

        print()

    if pool is not None:
        pool.close()
        pool.join()
    print('Solution: fitness =', best_fitness)
    for k, v in best_sample.items():
        best_sample.update({k: v})
        print(' Best', k, '=', v)

    return best_sample, best_fitness_array
