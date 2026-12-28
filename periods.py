from datetime import date, timedelta


def period_for(choice, today=None):
    today = today or date.today()
    if choice == 'today':
        return today, today
    if choice == 'week':
        return today - timedelta(days=today.weekday()), today
    if choice == 'month':
        return today.replace(day=1), today
    if choice == 'last_month':
        last_day = today.replace(day=1) - timedelta(days=1)
        return last_day.replace(day=1), last_day
    raise ValueError(f'Unknown period: {choice}')