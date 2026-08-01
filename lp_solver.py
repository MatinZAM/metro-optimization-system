"""
Metro LP/MILP Solver Module.
This module uses PuLP to optimize train dispatch frequencies.
"""
import pulp
from typing import Dict, Any

class MetroLPSolver:
    """
    Object-Oriented LP Solver for Metro Train Dispatch Frequency.
    """
    def __init__(self, capacity: int = 1000):
        """
        Initializes the LP Solver.
        
        Args:
            capacity (int): Maximum capacity of a single train.
        """
        self.capacity = capacity
        self.model = pulp.LpProblem("Metro_Dispatch_Optimization", pulp.LpMinimize)
        self.variables: Dict[str, pulp.LpVariable] = {}
        self.constraints: Dict[str, pulp.LpConstraint] = {}

    def build_model(self, demand_peak: float, demand_offpeak: float,
                    cost_peak: float, cost_offpeak: float,
                    min_freq: float, max_freq: float) -> None:
        """
        Constructs the mathematical model (Variables, Objective, Constraints).
        """
        # Variables: Continuous to allow shadow price (Dual) calculation
        self.variables['x_peak'] = pulp.LpVariable('Freq_Peak', lowBound=min_freq, upBound=max_freq, cat='Continuous')
        self.variables['x_offpeak'] = pulp.LpVariable('Freq_OffPeak', lowBound=min_freq, upBound=max_freq, cat='Continuous')

        # Objective Function: Minimize energy/dispatch costs
        self.model += (cost_peak * self.variables['x_peak'] + cost_offpeak * self.variables['x_offpeak'], "Total_Cost")

        # Constraints: Demand satisfaction
        self.constraints['Demand_Peak'] = self.variables['x_peak'] * self.capacity >= demand_peak
        self.constraints['Demand_OffPeak'] = self.variables['x_offpeak'] * self.capacity >= demand_offpeak

        # Add constraints to model
        self.model += self.constraints['Demand_Peak'], "Demand_Peak_Constraint"
        self.model += self.constraints['Demand_OffPeak'], "Demand_OffPeak_Constraint"

    def solve(self) -> Dict[str, Any]:
        """
        Solves the LP model and extracts variables and shadow prices.
        
        Returns:
            Dict[str, Any]: Dictionary containing status, objective value, frequencies, and shadow prices.
        """
        self.model.solve(pulp.PULP_CBC_CMD(msg=False))
        
        status = pulp.LpStatus[self.model.status]
        
        if status != 'Optimal':
            return {"status": status}
            
        results = {
            "status": status,
            "total_cost": pulp.value(self.model.objective),
            "freq_peak": self.variables['x_peak'].varValue,
            "freq_offpeak": self.variables['x_offpeak'].varValue,
            "shadow_prices": {
                "peak_demand_shadow_price": self.model.constraints["Demand_Peak_Constraint"].pi,
                "offpeak_demand_shadow_price": self.model.constraints["Demand_OffPeak_Constraint"].pi
            }
        }
        return results