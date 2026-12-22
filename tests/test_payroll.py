from app.payroll import compute_salary


def test_full_month_with_overtime():
    r = compute_salary(30000, present=20, half=2, overtime_hours=4)
    assert r["paid_days"] == 21
    assert r["base_pay"] == 21000
    assert r["overtime_pay"] == 1000
    assert r["total"] == 22000


def test_no_attendance_means_zero():
    r = compute_salary(15000, present=0, half=0, overtime_hours=0)
    assert r["total"] == 0