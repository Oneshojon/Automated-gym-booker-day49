from datetime import date, timedelta, datetime


# today = date.today()
#
# tomorrow = today + timedelta(days=1)
#
# print(tomorrow)

# def next_friday(hour, minutes=0):
#     now = datetime.now()
#
#     current_weekday = now.weekday()
#
#     days_ahead = 4 - current_weekday % 7
#
#     if days_ahead == 0:
#         days_ahead += 7
#
#     next_friday_date = (now + timedelta(days=days_ahead)).date()
#
#     next_friday = datetime.combine(next_friday_date, datetime.min.time())
#     next_friday = next_friday.replace(hour=hour, minute=minutes)
#     return next_friday

now = datetime.now()
days_ahead = (1 - now.weekday()) % 7 or 7
next_tuesday = (now + timedelta(days_ahead)).replace(hour=18, minute=0, second=0, microsecond=0)
next_tuesday_str = next_tuesday
day = next_tuesday.strftime("%a, %b %d")
print(now.hour)
# now = datetime.now(
# days_ahead = (1 - now.weekday()) % 7 or 7
# next_tuesday = (now + timedelta(days_ahead)).replace(hour=18, minute=0, second=0, microsecond=0)
# next_tuesday_str = (str(next_tuesday.date())+"-1800")
# print(next_tuesday.strftime("%c")[:-14])

# print(next_tuesday_str)