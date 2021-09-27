HOW TO RUN THE OPTIMIZATION PROBLEM
-------------------------------------

Branch: docker (2021-09-27)
=================================

- *2021/09/27* Timesteps number to start, end and the step of the list of values that
    are going to be calculated in `example/pyomo-time.py` is saved in the config file as

```ini
[TIME]
start_timesteps=120
step_timesteps=120
end_timesteps=3600
```

Branch: fix-battery-variables
=================================


- *2021/09/13*: The entry point is `example/entry_point.py`. You can run it with command
```bash
python example/entry_point.py
```

A configuration file should be added in `config/config_pyomo.ini`.
The format should be:

```ini
[PYOMO]
problem=general_problem
starting_day=2019-01-01
timesteps_number=100
hours_per_timestep=2
verbose=true
```

Now `problem_1`, `problem_2` and `island_sizing.py` are deprecated and should not be used.
Use `island_sizing_problem.py` instead.
