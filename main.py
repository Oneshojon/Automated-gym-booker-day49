"""
Automated Gym Class Booker (Day 49 Project)
A robust Selenium script that logs in, books Spin/Yoga/HIIT classes on next Tuesday & Thursday at 6 PM,
joins waitlists if full, skips already-booked classes, verifies post-click success, and validates final bookings.
Handles network flakiness with retries and confirmation checks.
"""

from selenium.common import TimeoutException
import time
from dotenv import load_dotenv
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from datetime import datetime, timedelta

# Load environment variables from .env file (contains EMAIL and PASSWORD)
load_dotenv()

email = os.getenv("EMAIL")
password = os.getenv("PASSWORD")

# Chrome options: keep browser open after script ends and use persistent profile
chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach", True)

# Use a custom Chrome profile to persist login cookies across runs
user_data_dir = os.path.join(os.getcwd(), "chrome_profile")
chrome_options.add_argument(f'--user-data-dir={user_data_dir}')

# Initialize WebDriver with options
driver = webdriver.Chrome(options=chrome_options)

# Global explicit wait — 12 seconds timeout for most operations
wait = WebDriverWait(driver, 12)


def retry(func, retries=7):
    """
    Simple retry wrapper.
    Calls the function up to 'retries' times until it returns something other than False.
    Used for login, booking, and verification steps to handle transient failures.
    """
    res = None
    for attempt in range(1, retries + 1):
        res = func()
        if res is not False:
            return res
        print(f"Retry {attempt}/{retries} failed. Trying again...")
        time.sleep(3)  # Optional: small delay between retries
    return res


def login():
    """
    Logs into the gym website.
    Returns True on success (detected by presence of #type-filter element after login),
    False otherwise.
    """
    driver.get("https://appbrewery.github.io/gym/")
    try:
        # Wait for and click the login button
        login_button = wait.until(EC.element_to_be_clickable((By.ID, "login-button")))
        print("Login button found. Clicking now...")
        login_button.click()
    except Exception:
        print("Login button not found.")
        return False

    try:
        # Fill email and password fields
        email_input_box = wait.until(EC.element_to_be_clickable((By.ID, "email-input")))
        pass_input_box = wait.until(EC.element_to_be_clickable((By.ID, "password-input")))

        email_input_box.send_keys(email)
        pass_input_box.send_keys(password)

        # Submit the form
        submit_button = driver.find_element(By.ID, "submit-button")
        submit_button.click()

        # Confirm login success by waiting for a post-login element
        wait.until(EC.presence_of_element_located((By.ID, "type-filter")))
        print("Logged in successfully!")
        return True
    except Exception:
        print("Login form failed to load or submit. Retrying...")
        return False


# Calculate next Tuesday at 6:00 PM (skip today if past 6 PM)
now = datetime.now()
days_ahead = (1 - now.weekday()) % 7
if days_ahead == 0 and now.hour >= 18:  # If today is Tuesday and after 6 PM
    days_ahead = 7
next_tuesday = (now + timedelta(days=days_ahead)).replace(hour=18, minute=0, second=0, microsecond=0)

# Calculate next Thursday at 6:00 PM (skip today if past 6 PM)
days_ahead = (3 - now.weekday()) % 7
if days_ahead == 0 and now.hour >= 18:
    days_ahead = 7
next_thursday = (now + timedelta(days=days_ahead)).replace(hour=18, minute=0, second=0, microsecond=0)

# Target class times
target_dates = [next_tuesday, next_thursday]

# Desired class types (must match lowercase in HTML IDs)
classes_to_book = ["spin", "yoga", "hiit"]

# List to collect human-readable booking summary (currently unused but kept for future)
class_list = []


def summarize(booking_type, cl_type: str, targ_date):
    """
    Adds a friendly message to class_list for new bookings or waitlist joins.
    Helps generate a readable summary (e.g., for notifications).
    """
    day_ = targ_date.strftime("%a, %b %d")
    delta_days = (targ_date.date() - now.date()).days
    if delta_days == 0:
        desc = "today"
    elif delta_days == 1:
        desc = "tomorrow"
    else:
        desc = f"on {day_}"
    class_list.append(f"•[New {booking_type}] {cl_type.title()} Class {desc} ({day_})")


def confirm_booking(booking_id):
    """
    Verifies that a booking/waitlist click succeeded by checking if button text
    changed to 'Booked' or 'Waitlisted' within timeout.
    Returns True on success, False on timeout.
    """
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
    """
    Main booking logic.
    Scans all class cards, finds target classes (date + type), and books or joins waitlist.
    Tracks how many targets were found vs successfully processed.
    Returns the number of processed classes if all found targets were handled,
    otherwise returns False to trigger retry.
    """
    # Wait for class cards to load
    wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "ClassCard_card__KpCx5")))
    all_bookings = driver.find_elements(By.CLASS_NAME, "ClassCard_card__KpCx5")

    found_targets = 0      # How many matching class-date combos were found
    processed_success = 0  # How many were successfully acted upon
    any_action = False     # Was any class processed?

    for booking in all_bookings:
        card_id = booking.get_attribute("id")
        if not card_id:
            continue

        # Match date
        matched_date = None
        for item in target_dates:
            if item.strftime('%Y-%m-%d') + "-1800" in card_id:
                matched_date = item
                break
        if not matched_date:
            continue

        # Match class type
        matched_type = None
        for c_type in classes_to_book:
            if c_type in card_id:
                matched_type = c_type
                break
        if not matched_type:
            continue

        # Valid target found
        found_targets += 1
        any_action = True
        booking_date = matched_date.strftime("%a, %b %d")
        button_id = f"book-button-{matched_type}-{matched_date.strftime('%Y-%m-%d')}-1800"

        try:
            button = driver.find_element(By.ID, button_id)
            button_text = button.text.strip()

            if button_text == "Booked":
                print(f"✓ Already booked: {matched_type.title()} Class on {booking_date}")
                processed_success += 1
            elif button_text == "Waitlisted":
                print(f"✓ Already on waitlist: {matched_type.title()} Class on {booking_date}")
                processed_success += 1
            elif button_text == "Join Waitlist":
                button.click()
                if confirm_booking(button_id):
                    summarize("Waitlist", matched_type, matched_date)
                    processed_success += 1
                    print(f"✓ Joined waitlist for: {matched_type.title()} Class on {booking_date}")
                else:
                    return False  # Confirmation failed → trigger retry
            else:  # Available to book
                button.click()
                if confirm_booking(button_id):
                    summarize("Booking", matched_type, matched_date)
                    processed_success += 1
                    print(f"✓ Booked: {matched_type.title()} Class on {booking_date}")
                else:
                    return False

        except Exception as e:
            print(f"✗ Error interacting with {matched_type} on {booking_date}: {e}")
            return False

    if not any_action:
        print("No Spin, Yoga, or HIIT class found for Tuesday and Thursday")

    # Success only if we found and processed the same number
    if found_targets == processed_success:
        return processed_success
    else:
        return False


def get_my_bookings():
    """
    Navigates to My Bookings page and verifies the number of bookings matches expected.
    """
    global processed_class  # Reference the global expected count
    try:
        bookings_button = wait.until(EC.element_to_be_clickable((By.ID, "my-bookings-link")))
        bookings_button.click()
        time.sleep(5)  # Allow page to load

        bookings = driver.find_elements(By.CSS_SELECTOR, "#my-bookings-page .MyBookings_bookingCard__VRdrR")
        found_count = len(bookings)

        print("--- VERIFYING ON MY BOOKINGS PAGE ---")
        for class_card in bookings:
            title = class_card.find_element(By.CSS_SELECTOR, "div h3").text
            print(f"✓ Verified: {title}")

        print("--- VERIFICATION RESULT ---")
        print(f"Expected: {processed_class} bookings\nFound: {found_count} bookings")
        if processed_class == found_count:
            print("✅ SUCCESS: All bookings verified!")
        else:
            print(f"❌ MISMATCH: Expected {processed_class}, found {found_count}")
        return True
    except Exception:
        print("Failed to verify bookings. Retrying...")
        return False


# === Execution Flow ===
retry(login, retries=8)

processed_class = retry(book_class, retries=9)

if processed_class is not False:
    retry(get_my_bookings, retries=8)