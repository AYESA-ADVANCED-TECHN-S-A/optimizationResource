These are three examples of utilization of the pyomo library.

To run 'KnapsackProblem.py' (or the 'DietProblem.py') with the data stored in the 'knapsack.dat' file (or the 'diet.dat' file), run the following cmd line:

        pyomo solve --solver=glpk KnapsackProblem.py knapsack.dat

add --summary to display the results on the terminal.

The results will be stored in 'results.json' by default
