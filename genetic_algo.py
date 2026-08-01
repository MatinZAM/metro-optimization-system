"""
AI-Assisted Genetic Algorithm Module for Train Preventive Maintenance (PM).
This module solves the NP-Hard scheduling problem from scratch.
"""
import random
from typing import List, Tuple, Dict, Any

class MaintenanceGA:
    """
    Genetic Algorithm tailored for Preventive Maintenance (PM) Scheduling.
    
    Chromosome Design:
    A chromosome is a List of integers, length = num_trains.
    Index `i` represents Train ID.
    Value at index `i` represents the `Day` assigned for its maintenance (0 to days-1).
    Example: [2, 0, 1, 2] means Train 0 is maintained on Day 2, Train 1 on Day 0, etc.
    """
    def __init__(self, num_trains: int, days: int, max_pm_per_day: int,
                 pop_size: int = 50, generations: int = 100, mutation_rate: float = 0.1):
        self.num_trains = num_trains
        self.days = days
        self.max_pm_per_day = max_pm_per_day
        self.pop_size = pop_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.population: List[List[int]] = []

    def _initialize_population(self) -> None:
        """Generates the initial random population."""
        self.population = [
            [random.randint(0, self.days - 1) for _ in range(self.num_trains)]
            for _ in range(self.pop_size)
        ]

    def _fitness(self, chromosome: List[int]) -> float:
        """
        Calculates fitness of a chromosome.
        High penalty if the number of trains maintained on a single day exceeds capacity.
        """
        daily_pm_counts = {day: 0 for day in range(self.days)}
        for day in chromosome:
            daily_pm_counts[day] += 1
            
        penalty = 0
        for count in daily_pm_counts.values():
            if count > self.max_pm_per_day:
                penalty += (count - self.max_pm_per_day) * 100  # heavy penalty

        # Fitness is inversely proportional to penalty. Add 1 to avoid division by zero.
        return 1.0 / (1.0 + penalty)

    def _crossover(self, parent1: List[int], parent2: List[int]) -> Tuple[List[int], List[int]]:
        """
        Single-point crossover for PM scheduling.
        """
        crossover_point = random.randint(1, self.num_trains - 1)
        child1 = parent1[:crossover_point] + parent2[crossover_point:]
        child2 = parent2[:crossover_point] + parent1[crossover_point:]
        return child1, child2

    def _mutate(self, chromosome: List[int]) -> List[int]:
        """
        Randomly changes the maintenance day of a single train.
        """
        if random.random() < self.mutation_rate:
            mutate_idx = random.randint(0, self.num_trains - 1)
            new_day = random.randint(0, self.days - 1)
            chromosome[mutate_idx] = new_day
        return chromosome

    def run(self) -> Dict[str, Any]:
        """
        Executes the GA evolution process.
        
        Returns:
            Dict[str, Any]: Best schedule, fitness progression, and daily distribution.
        """
        self._initialize_population()
        best_fitness_history = []
        best_chromosome = []
        best_fitness_val = -1

        for _ in range(self.generations):
            # Evaluate fitness
            fitness_scores = [(chrom, self._fitness(chrom)) for chrom in self.population]
            fitness_scores.sort(key=lambda x: x[1], reverse=True)
            
            best_in_gen = fitness_scores[0]
            best_fitness_history.append(best_in_gen[1])
            
            if best_in_gen[1] > best_fitness_val:
                best_fitness_val = best_in_gen[1]
                best_chromosome = best_in_gen[0]

            # Elitism: keep top 10%
            new_population = [x[0] for x in fitness_scores[:int(self.pop_size * 0.1)]]

            # Fill the rest with crossover and mutation
            while len(new_population) < self.pop_size:
                # Tournament selection
                p1 = max(random.sample(fitness_scores, 3), key=lambda x: x[1])[0]
                p2 = max(random.sample(fitness_scores, 3), key=lambda x: x[1])[0]
                
                c1, c2 = self._crossover(p1, p2)
                new_population.extend([self._mutate(c1), self._mutate(c2)])

            self.population = new_population[:self.pop_size]

        # Calculate daily distribution of the best result
        daily_distribution = {f"Day {d}": 0 for d in range(self.days)}
        for day in best_chromosome:
            daily_distribution[f"Day {day}"] += 1

        return {
            "best_schedule": best_chromosome,
            "fitness_history": best_fitness_history,
            "daily_distribution": daily_distribution,
            "is_feasible": best_fitness_val == 1.0  # 1.0 means penalty = 0
        }