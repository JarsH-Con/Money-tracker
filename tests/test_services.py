from datetime import date, time
from decimal import Decimal
import pytest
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

def test_date_filter():
    add_sample(when=date(2026, 11, 1))
    add_sample(when=date(2026, 11, 20))
    rows = services.list_transactions(date(2026, 11, 15), date(2026, 11, 30))
    assert len(rows) == 1
    assert rows[0].transaction_date == date(2026, 11, 20)


def test_summary_by_category_is_sorted_by_total():
    add_sample(category='food', amount='30.00')
    add_sample(category='food', amount='20.00')
    add_sample(category='rent', amount='100.00')
    rows = services.summary_by_category('expense')
    assert tuple(rows[0]) == ('rent', Decimal('100.00'))
    assert tuple(rows[1]) == ('food', Decimal('50.00'))


def test_monthly_overview():
    add_sample('income', '500.00', 'salary', date(2026, 10, 5))
    add_sample('expense', '120.00', 'food', date(2026, 10, 9))
    rows = services.monthly_overview()
    assert rows[0] == ('2026-10', Decimal('500.00'), Decimal('120.00'), Decimal('380.00'))


def test_spending_by_hour_skips_unknown_time():
    add_sample(at=time(8, 30), amount='10.00')
    add_sample(at=None, amount='99.00')
    assert services.spending_by_hour() == [(8, Decimal('10.00'), 1)]


def test_update_changes_fields_and_updated_at():
    new_id = add_sample()
    before = services.get_transaction(new_id)
    assert services.update_transaction(new_id, amount=Decimal('55.00'), category='transport') is True
    after = services.get_transaction(new_id)
    assert after.amount == Decimal('55.00')
    assert after.category == 'transport'
    assert after.created_at == before.created_at
    assert after.updated_at > before.updated_at


def test_update_missing_returns_false():
    assert services.update_transaction(9999, amount=Decimal('1.00')) is False


def test_update_rejects_unknown_field():
    new_id = add_sample()
    with pytest.raises(ValueError):
        services.update_transaction(new_id, created_at='2020-01-01')

def test_income_summary_ignores_expenses():
    add_sample('income', '1000.00', 'gift')  
    add_sample('expense', '200.00', 'gift')   
    rows = services.summary_by_category('income')
    assert len(rows) == 1
    assert tuple(rows[0]) == ('gift', Decimal('1000.00'))