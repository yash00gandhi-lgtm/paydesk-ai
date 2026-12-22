def compute_salary(monthly_salary, present, half, overtime_hours):
    per_day = monthly_salary / 30
    paid_days = present + 0.5 * half
    base_pay = per_day * paid_days
    overtime_pay = (per_day / 8) * overtime_hours * 2
    return {
        "paid_days": paid_days,
        "base_pay": round(base_pay, 2),
        "overtime_pay": round(overtime_pay, 2),
        "total": round(base_pay + overtime_pay, 2),
    }