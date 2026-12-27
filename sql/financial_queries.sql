-- SQLite: run after python -m src.engine
SELECT year, SUM(revenue) revenue, SUM(revenue-cogs-variable_opex-fixed_opex) ebitda FROM transactions GROUP BY year;
SELECT division, SUM(revenue-cogs-variable_opex-fixed_opex)/SUM(revenue) margin FROM transactions GROUP BY division ORDER BY margin;
SELECT month, SUM(revenue-budget_revenue) revenue_variance, SUM(budget_cost-cogs-variable_opex-fixed_opex) favorable_cost_variance FROM transactions GROUP BY month;
