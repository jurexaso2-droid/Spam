# spamcall.py
# Lazada Seller Registration with Voice Call OTP (Headless)
# Requirements: Python 3.x, Playwright
# Install: pip install playwright
# Setup: playwright install

from playwright.sync_api import sync_playwright
import time


def register_seller_otp():
    PHONE_NUMBER = input("Enter your phone number (e.g., 0935XXXXXXX): ").strip()
    PASSWORD = "SecurePass123!"  # Must include: 1 number, 1 symbol, 8+ characters

    max_attempts = 10
    attempt_count = 1

    with sync_playwright() as p:
        # Launch Chromium headless (Termux-friendly)
        browser = p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-setuid-sandbox"]
        )
        page = browser.new_page()

        try:
            while attempt_count <= max_attempts:
                print("\n" + "=" * 50)
                print(f"🔄 ATTEMPT #{attempt_count}")
                print("=" * 50)

                success = run_single_registration_attempt(page, PHONE_NUMBER, PASSWORD)

                if success:
                    print(f"✅ Attempt #{attempt_count} completed successfully!")
                else:
                    print(f"❌ Attempt #{attempt_count} failed.")

                # --------------------------
                # Add 1-minute delay for attempts 2 - 10
                # --------------------------
                if attempt_count >= 2:
                    print("⏳ Waiting 60 seconds before next attempt...")
                    time.sleep(60)

                attempt_count += 1
                time.sleep(2)

            print(f"\n🛑 All attempts finished (max {max_attempts})")

        finally:
            print("\nBrowser closed.")
            browser.close()


def run_single_registration_attempt(page, phone_number, password):
    """Run a single registration attempt and return success status"""
    try:
        # 1) Navigate to registration page with higher timeout (50 seconds)
        page.goto(
            "https://sellercenter.lazada.com.ph/apps/register/index",
            timeout=50000
        )
        page.wait_for_load_state("networkidle", timeout=50000)

        # 2) Fill phone number
        print("Filling phone number...")
        phone_input = page.get_by_placeholder("Phone number")
        phone_input.wait_for(state="visible")
        phone_input.fill(phone_number)

        # 3) Fill password fields
        print("Filling password fields...")
        password_input = page.get_by_placeholder("New password")
        password_input.wait_for(state="visible")
        password_input.fill(password)

        confirm_password_input = page.get_by_placeholder("Confirm password")
        confirm_password_input.wait_for(state="visible")
        confirm_password_input.fill(password)

        print("✓ All fields filled successfully!")

        # 4) Click Send OTP button
        print("Looking for Send OTP button...")
        send_btn_selectors = [
            "button:has-text('Send OTP')",
            "button:has-text('Send')",
            "button:has-text('Verify')",
            "[data-action='send-otp']",
            "[data-testid='send-otp-button']",
            ".send-otp-btn"
        ]

        send_btn = None
        for selector in send_btn_selectors:
            try:
                candidate = page.locator(selector).first
                if candidate.is_visible():
                    send_btn = candidate
                    break
            except:
                continue

        if not send_btn or not send_btn.is_visible():
            print("❌ Could not find Send OTP button.")
            return False

        print("Clicking Send OTP button...")
        send_btn.click()
        page.wait_for_timeout(3000)

        # 5) Click Voice Call OTP option
        print("Looking for Voice Call option...")
        voice_call_selectors = [
            "button:has-text('Voice Call')",
            "button:has-text('Call Me')",
            "button:has-text('Call')",
            "[data-method='voice']",
            "[data-action='voice-call']",
            ".voice-call-btn",
            "button[value='voice']",
            "label:has-text('Voice Call')"
        ]

        voice_btn = None
        for selector in voice_call_selectors:
            try:
                candidate = page.locator(selector).first
                if candidate.is_visible():
                    voice_btn = candidate
                    break
            except:
                continue

        if not voice_btn or not voice_btn.is_visible():
            print("❌ Could not find Voice Call option.")
            return False

        print("Clicking Voice Call option...")
        voice_btn.click()
        page.wait_for_timeout(5000)

        print("🎉 Voice Call OTP request sent successfully!")
        return True

    except Exception as e:
        print(f"⚠️ Error during registration attempt: {e}")
        return False


if __name__ == "__main__":
    register_seller_otp()
