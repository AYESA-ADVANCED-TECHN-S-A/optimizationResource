# ISLANDER

WORK IN PROGRESS


## Summary

This repository implements the following tasks:

1. Prediction of the Borkum consumption
2. Optimization of the island (energy hub) installations
3. WORK IN PROGRESS

## Full Documentation

To generate the documentation, run:

```bash
sphinx-build docs/source docs/
```
The html documentation will be generated in `docs/` folder.
It is recommended to open first `index.html`

## Deployment

Current implementation uses Jenkins as deployment tool to:
1. Tool to optimize the installations sizing of an island (energy hub). 
   Run the file examples\pyomo-opt.py with .csv input data, and a .json config file with design parameters.
   Config file example:
   
![img.png](img.png)
   Config file should contain all the parameters for the modules that have the flag activated.
2. WORK IN PROGRESS 
3. WORK IN PROGRESS

 Refer to Full Documentation for more info.
 
## Release Notes

WORK IN PROGRESS
