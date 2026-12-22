"""AY 2026-27 (FY 2025-26). Resident individual below 60, salary + normal-rate
income only. No capital gains, no surcharge (refuses above Rs 50 lakh)."""

SLABS = {
    "new": [(400000, 0), (800000, .05), (1200000, .10), (1600000, .15),
            (2000000, .20), (2400000, .25), (float("inf"), .30)],
    "old": [(250000, 0), (500000, .05), (1000000, .20), (float("inf"), .30)],
}

def compute(regime, gross_salary, other_income=0, hra_exempt=0, professional_tax=0,
            sec80c=0, sec80ccd1b=0, sec80d=0, home_loan_interest=0, tds=0):
    if regime == "new":
        income = max(gross_salary - 75000, 0) + other_income
    else:
        salary = max(gross_salary - hra_exempt - 50000 - professional_tax, 0)
        deductions = (min(sec80c, 150000) + min(sec80ccd1b, 50000) + sec80d
                      + min(home_loan_interest, 200000))   # self-occupied house
        income = max(salary + other_income - deductions, 0)
    income = int(income / 10 + 0.5) * 10
    if income > 5000000:
        raise ValueError("Above Rs 50 lakh: surcharge is not implemented.")

    tax, low = 0.0, 0
    for high, rate in SLABS[regime]:
        tax += max(min(income, high) - low, 0) * rate
        low = high

    if regime == "new":
        if income <= 1200000:
            tax -= min(tax, 60000)                 # rebate u/s 87A
        else:
            tax = min(tax, income - 1200000)       # marginal relief
    elif income <= 500000:
        tax -= min(tax, 12500)

    total = int((tax * 1.04) / 10 + 0.5) * 10      # 4% cess
    return {"regime": regime, "taxable_income": income, "tax": total,
            "payable_or_refund": total - tds}      # negative means refund
