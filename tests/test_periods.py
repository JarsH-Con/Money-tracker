from datetime import date

import pytest

from periods import period_for


def test_today():
    assert period_for('today', date(2026, 12, 27)) == (date(2026, 12, 27), date(2026, 12, 27))


def test_week_starts_on_monday():
    # 27 December 2026 is a Sunday, so its week began on Monday the 21st
    assert period_for('week', date(2026, 12, 27)) == (date(2026, 12, 21), date(2026, 12, 27))


def test_month():
    assert period_for('month', date(2026, 12, 27)) == (date(2026, 12, 1), date(2026, 12, 27))


def test_last_month_crosses_the_year():
    assert period_for('last_month', date(2026, 1, 15)) == (date(2025, 12, 1), date(2025, 12, 31))


def test_last_month_from_a_month_end():
    assert period_for('last_month', date(2026, 3, 31)) == (date(2026, 2, 1), date(2026, 2, 28))


def test_unknown_period_raises():
    with pytest.raises(ValueError):
        period_for('decade', date(2026, 12, 27))