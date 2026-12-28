from datetime import date, time
from decimal import Decimal

import main


def feed_inputs(monkeypatch, answers):
    answers = iter(answers)
    monkeypatch.setattr('builtins.input', lambda prompt='': next(answers))


def test_ask_amount_retries_until_valid(monkeypatch):
    feed_inputs(monkeypatch, ['abc', '-5', '0', '12.5'])
    assert main.ask_amount() == Decimal('12.50')


def test_ask_amount_rejects_too_large(monkeypatch):
    feed_inputs(monkeypatch, ['99999999999', '5'])
    assert main.ask_amount() == Decimal('5.00')


def test_ask_amount_keeps_current_on_enter(monkeypatch):
    feed_inputs(monkeypatch, [''])
    assert main.ask_amount(Decimal('40.00')) == Decimal('40.00')


def test_ask_date_retries_until_valid(monkeypatch):
    feed_inputs(monkeypatch, ['hello', '2003-20-15', '2026-11-27'])
    assert main.ask_date() == date(2026, 11, 27)


def test_ask_time_retries_until_valid(monkeypatch):
    feed_inputs(monkeypatch, ['25:99', '14:30'])
    assert main.ask_time() == time(14, 30)


def test_ask_text_rejects_too_long(monkeypatch):
    feed_inputs(monkeypatch, ['x' * 60, 'food'])
    assert main.ask_text('Category: ', 50, 'other') == 'food'