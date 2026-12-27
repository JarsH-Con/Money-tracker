from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from database import Base, engine
import models  
import services


def ask_type(current=None):
    hint = '' if current is None else f' [{current}] (Enter to keep)'
    while True:
        choice = input(f'Type (1 = income, 2 = expense){hint}: ').strip()
        if choice == '' and current is not None:
            return current
        if choice == '1':
            return 'income'
        if choice == '2':
            return 'expense'
        print('Please type 1 or 2.')


MAX_AMOUNT = Decimal('9999999999.99')


def ask_amount(current=None):
    if current is None:
        prompt = 'Amount: '
    else:
        prompt = f'Amount [{current:.2f}] (Enter to keep): '
    while True:
        text = input(prompt).strip()
        if text == '' and current is not None:
            return current
        try:
            amount = Decimal(text)
        except InvalidOperation:
            print('Enter a valid number.')
            continue
        if not amount.is_finite() or amount <= 0:
            print('Amount must be a number greater than zero.')
            continue
        if amount > MAX_AMOUNT:
            print('Amount is too large.')
            continue
        amount = amount.quantize(Decimal('0.01'))
        if amount <= 0:
            print('Amount is too small.')
            continue
        return amount


def ask_date(current=None):
    if current is None:
        prompt = 'Date (YYYY-MM-DD, Enter for today): '
    else:
        prompt = f'Date [{current}] (YYYY-MM-DD, Enter to keep): '
    while True:
        text = input(prompt).strip()
        if text == '':
            return date.today() if current is None else current
        try:
            return datetime.strptime(text, '%Y-%m-%d').date()
        except ValueError:
            print('Invalid date. Use YYYY-MM-DD, e.g. 2026-11-27.')


def ask_time(editing=False, current=None):
    if not editing:
        prompt = 'Time of purchase (HH:MM, 24-hour, Enter for now): '
    else:
        prompt = f'Time [{fmt_time(current)}] (HH:MM, Enter to keep): '
    while True:
        text = input(prompt).strip()
        if text == '':
            if editing:
                return current
            return datetime.now().time().replace(second=0, microsecond=0)
        try:
            return datetime.strptime(text, '%H:%M').time()
        except ValueError:
            print('Invalid time. Use HH:MM in 24-hour format, e.g. 14:30.')

def fmt_time(value):
    return value.strftime('%H:%M') if value else '--:--'


def ask_text(prompt, max_length, default=''):
    while True:
        text = input(prompt).strip()
        if text == '':
            return default
        if len(text) > max_length:
            print(f'Too long. Maximum is {max_length} characters.')
            continue
        return text


def handle_add():
    kind = ask_type()
    amount = ask_amount()
    category = ask_text('Category (salary, food, rent...): ', 50, 'other').lower()
    description = ask_text('Description: ', 255)
    if category == '':
        category = 'other'
    when = ask_date()
    at_time = ask_time()
    new_id = services.add_transaction(kind, amount, category, description, when, at_time)
    print(f'Saved! (ID {new_id})')


def handle_view():
    rows = services.list_transactions()
    if not rows:
        print('No transactions yet.')
        return
    print('\nID | Date | Time | Type | Category | Amount | Description | Logged at')
    for t in rows:
        logged = t.created_at.astimezone().strftime('%Y-%m-%d %H:%M')
        print(f'{t.id} | {t.transaction_date} | {fmt_time(t.transaction_time)} | {t.type} | {t.category} | {t.amount:.2f} | {t.description} | {logged}')


def handle_delete():
    try:
        tx_id = int(input('ID to delete: '))
    except ValueError:
        print('Please enter a valid ID number.')
        return
    if input(f'Delete transaction {tx_id}? (y/n): ').strip().lower() != 'y':
        print('Cancelled.')
        return
    if services.delete_transaction(tx_id):
        print('Deleted.')
    else:
        print('No transaction with that ID.')


def handle_balance():
    income, expense, balance = services.get_totals()
    print(f'Income:  {income:.2f}')
    print(f'Expense: {expense:.2f}')
    print(f'Balance: {balance:.2f}')



WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
TIME_BUCKETS = [
    'Morning (05:00-11:59)',
    'Afternoon (12:00-16:59)',
    'Evening (17:00-20:59)',
    'Night (21:00-04:59)',
]


def time_of_day(hour):
    if 5 <= hour < 12:
        return TIME_BUCKETS[0]
    if 12 <= hour < 17:
        return TIME_BUCKETS[1]
    if 17 <= hour < 21:
        return TIME_BUCKETS[2]
    return TIME_BUCKETS[3]


def ask_period():
    today = date.today()
    while True:
        print('\n1. Today\n2. This week (Monday to today)\n3. This month\n4. Last month\n5. Custom dates')
        choice = input('Choose period: ').strip()
        if choice == '1':
            return today, today
        if choice == '2':
            return today - timedelta(days=today.weekday()), today
        if choice == '3':
            return today.replace(day=1), today
        if choice == '4':
            last_day = today.replace(day=1) - timedelta(days=1)
            return last_day.replace(day=1), last_day
        if choice == '5':
            print('Start date:')
            start = ask_date()
            print('End date:')
            end = ask_date()
            if end < start:
                start, end = end, start
            return start, end
        print('Please choose 1 to 5.')


def handle_period_report():
    start, end = ask_period()
    income, expense, net = services.get_totals(start, end)
    print(f'\nReport: {start} to {end}')
    print(f'Income:  {income:.2f}')
    print(f'Expense: {expense:.2f}')
    print(f'Net:     {net:.2f}')
    for kind in ('income', 'expense'):
        rows = services.summary_by_category(kind, start, end)
        print(f'\n{kind.upper()} by category:')
        if not rows:
            print('  none')
        for category, total in rows:
            print(f'  {category}: {total:.2f}')


def handle_monthly():
    rows = services.monthly_overview()
    if not rows:
        print('No transactions yet.')
        return
    print('\nMonth | Income | Expense | Net')
    for month, income, expense, net in rows:
        print(f'{month} | {income:.2f} | {expense:.2f} | {net:.2f}')


def handle_patterns():
    by_hour = services.spending_by_hour()
    if not by_hour:
        print('No expenses with a purchase time yet.')
        return
    buckets = {}
    for hour, total, count in by_hour:
        label = time_of_day(hour)
        buckets[label] = buckets.get(label, 0) + total
    print('\nSpending by time of day:')
    for label in TIME_BUCKETS:
        if label in buckets:
            print(f'  {label}: {buckets[label]:.2f}')
    print('\nSpending by weekday:')
    for day_number, total, count in services.spending_by_weekday():
        print(f'  {WEEKDAYS[day_number - 1]}: {total:.2f} ({count} purchases)')


def handle_edit():
    try:
        tx_id = int(input('ID to edit: '))
    except ValueError:
        print('Please enter a valid ID number.')
        return
    tx = services.get_transaction(tx_id)
    if tx is None:
        print('No transaction with that ID.')
        return
    print('Press Enter to keep the current value.')
    old_description = tx.description if tx.description else ''
    changes = {
        'type': ask_type(tx.type),
        'amount': ask_amount(tx.amount),
        'category': ask_text(f'Category [{tx.category}] (Enter to keep): ', 50, tx.category).lower(),
        'description': ask_text(f'Description [{old_description}] (Enter to keep): ', 255, old_description),
        'transaction_date': ask_date(tx.transaction_date),
        'transaction_time': ask_time(True, tx.transaction_time),
    }
    if input('Save these changes? (y/n): ').strip().lower() != 'y':
        print('Cancelled.')
        return
    services.update_transaction(tx_id, **changes)
    print('Updated.')


ACTIONS = {
    '1': handle_add,
    '2': handle_view,
    '3': handle_delete,
    '4': handle_balance,
    '5': handle_period_report,
    '6': handle_monthly,
    '7': handle_patterns,
    '8': handle_edit,
}


def main():
    try:
        Base.metadata.create_all(engine)
    except OperationalError:
        print('Cannot connect to the database. Check that PostgreSQL is running and DATABASE_URL in .env is correct.')
        return
    while True:
        print('\n1. Add transaction\n2. View transactions\n3. Delete transaction')
        print('4. Balance (all time)\n5. Report for a period\n6. Monthly overview')
        print('7. Spending patterns\n8. Edit transaction\n9. Quit')
        choice = input('Choose: ').strip()
        if choice == '9':
            print('Goodbye!')
            break
        action = ACTIONS.get(choice)
        if action is None:
            print('Invalid choice.')
            continue
        try:
            action()
        except SQLAlchemyError as error:
            print('Database error. Check that PostgreSQL is running.')
            print('Details:', getattr(error, 'orig', error))

            
if __name__ == '__main__':
    main()
