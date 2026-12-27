from datetime import date, time
from decimal import Decimal

import services


def add_sample(kind='expense', amount='10.00', category='food',
               when=date(2026, 11, 20), at=time(12, 0)):
    return services.add_transaction(kind, Decimal(amount), category, 'test', when, at)


def test_add_and_list():
    new_id = add_sample()
    rows = services.list_transactions()
    assert len(rows) == 1
    assert rows[0].id == new_id
    assert rows[0].amount == Decimal('10.00')


def test_delete_existing_and_missing():
    new_id = add_sample()
    assert services.delete_transaction(new_id) is True
    assert services.delete_transaction(new_id) is False
    assert services.list_transactions() == []


def test_totals_and_balance():
    add_sample('income', '1000.00', 'salary')
    add_sample('expense', '250.50', 'rent')
    income, expense, balance = services.get_totals()
    assert income == Decimal('1000.00')
    assert expense == Decimal('250.50')
    assert balance == Decimal('749.50')


def test_totals_empty_database():
    assert services.get_totals() == (0, 0, 0)