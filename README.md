# ISLANDER Project Repository

## Project Summary

This repository encompasses the code for the ISLANDER project, which addresses the following key areas:

1.  Prediction of the Borkum consumption.
2.  Optimization of the island (energy hub) installations.

---

# Optimization Efficiency Module

## Summary

The **Optimization Efficiency** module provides a complete, extensible, and configurable framework for calculating, scoring, and evaluating operational efficiency indicators across multiple assets.

It is specifically designed for:
* Energy systems
* Industrial performance monitoring
* Digital twins
* Large-scale telemetry processing pipelines.

The module offers a clear separation between:
* **Metric calculation**
* **Metric scoring**
* **Rule-based evaluation**
* **Aggregation**
* **Efficiency classification**

It is built in pure Java with no infrastructure dependencies and is easily embeddable into Spring Boot, microservices, edge applications, or standalone batch jobs.

---

## 🚀 Key Features

| Feature | Description | Ideal Use Cases |
| :--- | :--- | :--- |
| **Modular Architecture** | Each step (calculation, scoring, rule evaluation, aggregation) is a replaceable and independent component. | High customizability and maintainability. |
| **Strategy & Rule Engines** | Supports custom scoring strategies, multiple evaluation rules, and rule chains that execute before or after metric scoring. | Applying complex business logic and contextual adjustments. |
| **Fully Configurable** | Weights, scoring thresholds, penalty factors, and metric definitions are externally configurable (YAML, JSON, env variables, DB, etc.). | Rapid adjustments without code changes. |
| **Transparent Output** | Produces a global efficiency score, a categorized efficiency level, full intermediate metric contributions, and traceable rule impacts. | Auditing and clear visibility into the final score derivation. |
| **High Extensibility** | New KPIs, scoring strategies, and rules can be added with minimal effort thanks to clear, well-defined interfaces. | Future-proofing for new monitoring requirements. |
| **Battle-tested Design** | Ideal for systems handling energy performance (COP, temperature deltas, load balance), operational efficiency (availability, uptime), environmental indicators, and predictive maintenance KPIs. | Mission-critical, large-scale systems. |

---

## 🧬 Architectural Overview

### 📌 High-Level Flow

```text
Telemetry/Input Data
│
▼
+------------------+
| Calculator(s)    | ---> Produce raw KPI metrics
+------------------+
│
▼
+---------------------------+
| Scoring Strategy Engine   | ---> Normalize KPI score (0–1)
+---------------------------+
│
▼
+------------------------+
| Evaluation Rule Engine | ---> Apply penalties/boosts/context
+------------------------+
│
▼
+----------------------+
| Weighted Aggregation |
+----------------------+
│
▼
+-------------------------+
| Efficiency Classification|
+-------------------------+
│
▼
Final Efficiency Result

📌 Class Diagram (Textual UML)
+------------------+         +-------------------------------+
| EfficiencyOrchestrator | -- uses --> | Calculator (interface)       |
+------------------+         +-------------------------------+
| + runEvaluation(context) |         | + calculate(context)          |
+------------------+         +-------------------------------+
                                    |
                                  +---+
                                  | |
                +-------------------+-----------------+
                |                   |                 |
    +-----------------+     +-----------------+     +--------------------------+
    | CopCalculator   |     | TempCalculator  |     | MetricScoringStrategy |
    +-----------------+     +-----------------+     +--------------------------+
                                                      | + score(value) → double |
                                                      +--------------------------+
                                                            |
                                                          +---+
                                                          | |
                                        +-------------------+--------------------+
                                        |                   |                    |
                                +-----------------+ +-----------------------+
                                | LinearStrategy  | | ThresholdStrategy     |
                                +-----------------+ +-----------------------+

                                                      +--------------------------+
                                                      | EvaluationRule (interface)|
                                                      +--------------------------+
                                                      | + apply(context)         |
                                                      +--------------------------+
                                                            |
                                                          +---+
                                                          | |
                                        +-------------------+--------------------+
                                        |                   |                    |
                                +-----------------+ +-----------------------+
                                | PenaltyRule     | | BoostRule             |
                                +-----------------+ +-----------------------+


📌 Project Structure
optimizationEfficiency/
├── calculator/                 # Raw KPI calculation logic
│ ├── Calculator.java
│ ├── AbstractCalculator.java
│ └── ... custom KPI calculators (CopCalculator, TemperatureCalculator, etc.)
│
├── scoring/                    # Metric normalization and scoring strategies
│ ├── MetricScoringStrategy.java
│ └── Custom strategies (LinearMetricScoringStrategy, ThresholdMetricScoringStrategy, etc.)
│
├── evaluation/                 # Rule-based logic (penalties, boosts, overrides)
│ ├── EvaluationRule.java
│ └── Rules (ThresholdPenaltyRule, BoostRule, ConditionalOverrideRule, etc.)
│
├── model/                      # Data transfer objects and context
│ ├── EfficiencyContext.java
│ └── Data models (EfficiencyResult, MetricContribution, EfficiencyLevel, etc.)
│
├── service/                    # Core orchestration layer
│ └── EfficiencyOrchestrator.java
│
└── configuration/              # Configuration classes
└── EfficiencyConfig.java

```
⚙ Configuration & Strategies

The module can load its configuration from external sources like YAML, JSON, or a database.
efficiency:
  metrics:
    temperature:
      weight: 0.15
      scoring:
        type: linear
        min: 0
        max: 40

    cop:
      weight: 0.40
      scoring:
        type: inverted
        min: 2
        max: 7

  rules:
    - type: thresholdPenalty
      metric: temperature
      threshold: 35
      penalty: 0.20

    - type: boost
      metric: cop
      condition: "value > 5"
      factor: 0.10

Supported Strategies & Rules

Type	Name	Description
Scoring	Linear Strategy	score = (value - min) / (max - min)
Scoring	Inverted Strategy	score = (max - value) / (max - min)
Scoring	Threshold Strategy	Defines discrete ranges with fixed scores.
Rule	Threshold Penalty Rule	Subtracts a percentage of the metric score if a threshold is exceeded.
Rule	Boost Rule	Adds a percentage to a score when a beneficial condition is met.
Rule	Override Rule	Replaces metric score under special conditions (e.g., sensor malfunction).

Aggregation & Final Efficiency Score

Global efficiency is computed based on weighted contributions and rule adjustments. The output provides full transparency:
{
  "globalScore": 0.71,
  "level": "GOOD",
  "contributions": [
    {
      "metric": "temperature",
      "rawValue": 29.1,
      "score": 0.73,
      "weight": 0.15,
      "weightedScore": 0.1095
    },
    {
      "metric": "cop",
      "rawValue": 4.8,
      "score": 0.55,
      "weight": 0.40,
      "weightedScore": 0.22
    }
  ],
  "rulesApplied": [
    "ThresholdPenaltyRule(temperature)"
  ]
}

Extending the Module

The modular design allows for easy expansion:
Component	Action	Example Implementation
New Metric	Implement the Calculator interface, register it, and add its config.	public class PressureCalculator implements Calculator { ... }
New Scoring Strategy	Implement the MetricScoringStrategy interface.	public class ExponentialScoringStrategy implements MetricScoringStrategy { ... }
New Rule	Implement the EvaluationRule interface.	public class SensorFaultOverrideRule implements EvaluationRule { ... }

Extending the Module

The modular design allows for easy expansion:
Component	Action	Example Implementation
New Metric	Implement the Calculator interface, register it, and add its config.	public class PressureCalculator implements Calculator { ... }
New Scoring Strategy	Implement the MetricScoringStrategy interface.	public class ExponentialScoringStrategy implements MetricScoringStrategy { ... }
New Rule	Implement the EvaluationRule interface.	public class SensorFaultOverrideRule implements EvaluationRule { ... }

⚡ Performance and Error Handling

    Performance Notes: Calculators are stateless (safe for parallel execution). Rule and scoring engines are O(N) relative to the number of metrics, making it suitable for thousands of assets per minute.

    Error Handling: The module handles missing metric values (gracefully sets score to 0), wraps scoring exceptions in EfficiencyEvaluationException, and detects invalid configurations at startup.

🔌 Integration Patterns

The module is versatile and supports various deployment models:

    Spring Boot Service: Register the orchestrator as a singleton bean.

    Batch Processing: Run periodically using Quartz or Spring Scheduler.

    Digital Twin Simulation: Feed artificial or predicted telemetry streams.

    Microservice: Expose /efficiency/evaluate with an input DTO.

📚 Full Documentation

To generate the complete HTML documentation, run the following command:
sphinx-build docs/source docs/
The documentation will be generated in the docs/ folder. It is recommended to open index.html first.