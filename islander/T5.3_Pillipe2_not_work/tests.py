import pyomo.environ as pe


def cvar_objective(alpha, beta, model, nsc, forecasted_data, scenarios, period):
    # Define alpha (confidence level) and beta (penalty weight)
    # 95% confidence level, for example
    # Choose an appropriate value for beta based on risk aversion

    # Expected cost
    expected_cost_expr = sum(model.day_ahead[t] * forecasted_data['dam'][0, t]
                            - (model.regup_da[t] + model.regdown_da[t]) * forecasted_data['band'][0, t]
                            + sum((1 / nsc) * (model.imb_neg[s, t] * forecasted_data['imb_neg'][0, t]
                                            - model.imb_pos[s, t] * forecasted_data['imb_pos'][0, t]
                                            + model.regdown_rt[s, t] * forecasted_data['regdown'][0, t]
                                            - model.regup_rt[s, t] * forecasted_data['regup'][0, t]
                                            + (model.delta_regup[s, t] + model.delta_regdown[s, t]) * forecasted_data['bns'][0, t])
                                 for s in scenarios)
                            for t in period)

    # CVaR calculation
    sorted_costs = sorted(model.day_ahead[t] * forecasted_data['dam'][0, t]
                        - (model.regup_da[t] + model.regdown_da[t]) * forecasted_data['band'][0, t]
                        + sum((1 / nsc) * (model.imb_neg[s, t] * forecasted_data['imb_neg'][0, t]
                                        - model.imb_pos[s, t] * forecasted_data['imb_pos'][0, t]
                                        + model.regdown_rt[s, t] * forecasted_data['regdown'][0, t]
                                        - model.regup_rt[s, t] * forecasted_data['regup'][0, t]
                                        + (model.delta_regup[s, t] + model.delta_regdown[s, t]) * forecasted_data['bns'][0, t])
                                for s in scenarios)
                        for t in period)

    num_scenarios = len(sorted_costs)
    CVaR_index = int(num_scenarios * alpha)
    CVaR_expr = sum(sorted_costs[i] for i in range(CVaR_index, num_scenarios)) / (num_scenarios * (1 - alpha))

    # Combine expected cost and CVaR with the penalty weight beta
    total_cost_expr = expected_cost_expr + beta * CVaR_expr

    # Set the objective function
    model.objective = pe.Objective(expr=total_cost_expr, sense=pe.minimize)

    return model
