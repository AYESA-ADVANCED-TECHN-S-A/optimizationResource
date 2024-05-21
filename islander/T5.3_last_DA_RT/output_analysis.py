import pandas as pd


def prevent_simultaneous_charging_discharging(model):
    t_range = getattr(model, "period_range")
    p_range = getattr(model, "prosumers_range")
    s_range = getattr(model, "scenarios_range")


    for s in s_range:
        for p in p_range:
            for t in t_range:
                if getattr(model, "battery_charging")[s, p, t].value > 0.000001 and getattr(model, "battery_discharging")[
                    s, p, t].value > 0.0000001:

                    print(f" Simultaneous Charging Discharging Scenario {s} Prosumer {p} Time{t}")
