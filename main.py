from selenium.common import TimeoutException

import time

from dotenv import load_dotenv
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait  # Correct
from datetime import datetime, timedelta

load_dotenv()

email = os.getenv("EMAIL")
password = os.getenv("PASSWORD")

chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach", True)

user_data_dir = os.path.join(os.getcwd(), "chrome_profile")
chrome_options.add_argument(f'--user-data-dir={user_data_dir}')

driver = webdriver.Chrome(options=chrome_options)


wait = WebDriverWait(driver, 12)

# task 2

def retry(func, retries=0):
    res = None
    while retries > 0:
        res = func()
        if res is False:
            retries -= 1
        else:
            break
    return res

def login():
    driver.get("https://appbrewery.github.io/gym/")
    try:
        login_button = wait.until(EC.element_to_be_clickable((By.ID, "login-button")))
        print("Login button is found. Clicking now...")
        login_button.click()
    except:
        print("Login button not found.")

    try:
        email_input_box = wait.until(EC.element_to_be_clickable((By.ID, "email-input")))
        pass_input_box = wait.until(EC.element_to_be_clickable((By.ID, "password-input")))
        submit_button = driver.find_element(By.ID, "submit-button")

        if email_input_box:
            email_input_box.send_keys(email)
            pass_input_box.send_keys(password)
            submit_button.click()
            wait.until(EC.presence_of_element_located((By.ID, "type-filter")))
            print("Logged in successfully!")
            return True
    except:
        print("Form is not loaded. Try again!")
        return False


# getting next Tuesdays date
now = datetime.now()
days_ahead = (1 - now.weekday()) % 7
if days_ahead == 0 and now.hour >= 18:
    days_ahead = 7
next_tuesday = (now + timedelta(days_ahead)).replace(hour=18, minute=0, second=0, microsecond=0)
next_tuesday_str = (str(next_tuesday.date())+"-1800")

# getting next Thurday date
days_ahead = (3 - now.weekday()) % 7
if days_ahead == 0 and now.hour >= 18:
    days_ahead = 7
next_thursday = (now + timedelta(days_ahead)).replace(hour=18, minute=0, second=0, microsecond=0)


target_dates = [next_tuesday, next_thursday]  # e.g., "2025-12-23-1800"

classes_to_book = ["spin", "yoga", "hiit"]  # lowercase to match your pattern

# Wait for at least one card to be present


class_list = []

def summarize(booking_type, cl_type:str, targ_date):
    day_ = targ_date.strftime("%a, %b %d")
    if targ_date.day - now.day == 0:
        class_list.append(f"•[New {booking_type}] {cl_type.title()} Class today ({day_})")
    elif targ_date.day - now.day == 1:
        class_list.append(f"•[New {booking_type}] {cl_type.title()} Class for tomorrow ({day_})")
    else:
        class_list.append(f"•[New {booking_type}] {cl_type.title()} Class on ({day_})")

def confirm_booking(booking_id):
    try:
        wait.until(EC.any_of(
            EC.text_to_be_present_in_element((By.ID, booking_id), "Booked"),
            EC.text_to_be_present_in_element((By.ID, booking_id), "Waitlisted")
        ))
        return True
    except TimeoutException:
        print("Booking confirmation failed (Timeout)!")
        return False

def book_class():
    wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "ClassCard_card__KpCx5")))

    all_bookings = driver.find_elements(By.CLASS_NAME, "ClassCard_card__KpCx5")
    booked_class = 0
    waitlist = 0
    already_b_or_j = 0
    count = 0

    booked = False
    for booking in all_bookings:
        for item in target_dates:
            t_date = item.strftime('%Y-%m-%d')
            booking_date = item.strftime("%a, %b %d")
            target_date_str = f"{t_date}-1800"
            card_id = booking.get_attribute("id")
            if card_id and target_date_str in card_id:  # Safer: just check if date is in ID
                for c_type in classes_to_book:
                    if c_type in card_id:
                        count += 1
                        id_ = f"book-button-{c_type}-{target_date_str}"
                        button = driver.find_element(By.ID, id_)
                        button_text = button.text
                        if button_text == "Booked":
                            already_b_or_j += 1
                            booked = True
                            print(f"✓ Already booked: {c_type} Class on {booking_date}")
                        elif button_text == "Waitlisted":
                            already_b_or_j += 1
                            booked = True
                            print(f"✓ Already on waitlist: {c_type} Class on {booking_date}")
                        elif button_text == "Join Waitlist":
                            button.click()
                            if not confirm_booking(id_):
                                return False
                            else:
                                summarize("Waitlist", cl_type=c_type, targ_date=item)
                                waitlist += 1
                                booked = True
                                print(f"✓ Joined waitlist for: {c_type} Class on {booking_date}")
                        else:
                            button.click()
                            if not confirm_booking(id_):
                                return False
                            else:
                                summarize("Booking", cl_type=c_type, targ_date=item)
                                booked_class += 1
                                booked = True
                                print(f"✓ Booked for: {c_type} Class on {booking_date}")

    classes_processed = booked_class + waitlist + already_b_or_j
    # print(f"-------Booking Summary----------\n"
    #       f"Classes booked: {booked_class}\n"
    #       f"Waitlist joined: {waitlist}\n"
    #       f"Already booked/waitlisted: {already_b_or_j}\n"
    #       f"Total classes processed for tuesday & thursday 6pm: {booked_class+waitlist+already_b_or_j}")
    # print("\n----------Detailed Class List-------")
    # for data in class_list:
    #     print(data)
    # Optional: break if you only want one booking
    # Or add time.sleep(2) if page refreshes after each click

    if not booked:
        print(f"No Spin, Yoga, or HIIT class found for Tuesday and Thursday")
    if count == classes_processed:
        return  classes_processed
    else:
        return False

# Task 7
def get_my_bookings():
    classes_processed = processed_class
    try:
        bookings_button = wait.until(EC.element_to_be_clickable((By.ID, "my-bookings-link")))
        if bookings_button:
            bookings_button.click()
            time.sleep(5)

        bookings = driver.find_elements(By.CSS_SELECTOR, "#my-bookings-page .MyBookings_bookingCard__VRdrR")
        no_of_booked_classes = len(bookings)

        print("--- VERIFYING ON MY BOOKINGS PAGE ---")
        for class_ in bookings:
            class_booked = class_.find_element(By.CSS_SELECTOR, "div h3").text
            print(f"✓ Verified: {class_booked}")
        print("--- VERIFICATION RESULT ---")
        print(f"Expected: {classes_processed} bookings\n"
              f"Found: {no_of_booked_classes} bookings")
        diff = classes_processed - no_of_booked_classes
        if diff == 0:
            print("✅ SUCCESS: All bookings verified!")
        else:
            print(f"❌ MISMATCH: Missing {diff} bookings")
        return True
    except:
        print("Fail error. Retry")
        return False
retry(login, 8)

processed_class = retry(book_class, 9)
#
retry(get_my_bookings, 8)