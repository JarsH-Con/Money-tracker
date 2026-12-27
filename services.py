from sqlalchemy import select, func, case, extract
from database import SessionLocal
from models import Transaction


def _apply_dates(stmt, start, end):
    if start is not None:
        stmt = stmt.where(Transaction.transaction_date >= start)
    if end is not None:
        stmt = stmt.where(Transaction.transaction_date <= end)
    return stmt


def add_transaction(kind, amount, category, description, when, at_time):
    with SessionLocal() as session:
        tx = Transaction(
            type=kind,
            amount=amount,
            category=category,
            description=description,
            transaction_date=when,
            transaction_time=at_time,
        )
        session.add(tx)
        session.commit()
        return tx.id


def list_transactions(start=None, end=None):
    with SessionLocal() as session:
        stmt = select(Transaction).order_by(
            Transaction.transaction_date.desc(),
            Transaction.transaction_time.desc().nulls_last(),
            Transaction.id.desc(),
        )
        stmt = _apply_dates(stmt, start, end)
        return session.scalars(stmt).all()


def delete_transaction(tx_id):
    with SessionLocal() as session:
        tx = session.get(Transaction, tx_id)
        if tx is None:
            return False
        session.delete(tx)
        session.commit()
        return True
    

EDITABLE_FIELDS = {
    'type', 'amount', 'category', 'description',
    'transaction_date', 'transaction_time',
}


def get_transaction(tx_id):
    with SessionLocal() as session:
        return session.get(Transaction, tx_id)


def update_transaction(tx_id, **changes):
    unknown = set(changes) - EDITABLE_FIELDS
    if unknown:
        raise ValueError(f'Cannot edit these fields: {sorted(unknown)}')
    with SessionLocal() as session:
        tx = session.get(Transaction, tx_id)
        if tx is None:
            return False
        for field, value in changes.items():
            setattr(tx, field, value)
        session.commit()
        return True


def _total_for(session, kind, start, end):
    stmt = select(func.coalesce(func.sum(Transaction.amount), 0)).where(Transaction.type == kind)
    stmt = _apply_dates(stmt, start, end)
    return session.scalar(stmt)


def get_totals(start=None, end=None):
    with SessionLocal() as session:
        income = _total_for(session, 'income', start, end)
        expense = _total_for(session, 'expense', start, end)
        return income, expense, income - expense


def summary_by_category(kind, start=None, end=None):
    with SessionLocal() as session:
        total = func.sum(Transaction.amount)
        stmt = (
            select(Transaction.category, total)
            .where(Transaction.type == kind)
            .group_by(Transaction.category)
            .order_by(total.desc())
        )
        stmt = _apply_dates(stmt, start, end)
        return session.execute(stmt).all()


def monthly_overview():
    with SessionLocal() as session:
        year = extract('year', Transaction.transaction_date)
        month = extract('month', Transaction.transaction_date)
        income = func.coalesce(
            func.sum(case((Transaction.type == 'income', Transaction.amount), else_=0)), 0
        )
        expense = func.coalesce(
            func.sum(case((Transaction.type == 'expense', Transaction.amount), else_=0)), 0
        )
        stmt = (
            select(year, month, income, expense)
            .group_by(year, month)
            .order_by(year.desc(), month.desc())
        )
        rows = session.execute(stmt).all()
        return [(f'{int(y)}-{int(m):02d}', i, e, i - e) for y, m, i, e in rows]


def spending_by_hour():
    with SessionLocal() as session:
        hour = extract('hour', Transaction.transaction_time)
        stmt = (
            select(hour, func.sum(Transaction.amount), func.count())
            .where(Transaction.type == 'expense')
            .where(Transaction.transaction_time.is_not(None))
            .group_by(hour)
            .order_by(hour)
        )
        return [(int(h), total, n) for h, total, n in session.execute(stmt).all()]


def spending_by_weekday():
    with SessionLocal() as session:
        day = extract('isodow', Transaction.transaction_date)
        stmt = (
            select(day, func.sum(Transaction.amount), func.count())
            .where(Transaction.type == 'expense')
            .group_by(day)
            .order_by(day)
        )
        return [(int(d), total, n) for d, total, n in session.execute(stmt).all()]