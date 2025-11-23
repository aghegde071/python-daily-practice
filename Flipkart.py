# flipkart_search.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def setup_driver():
    options = webdriver.ChromeOptions()
    options.add_experimental_option("excludeSwitches", ["enable-logging"])  # quieter logs
    # options.add_argument("--headless=new")  # uncomment to run headless
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.maximize_window()
    return driver

def close_login_popup_if_present(driver):
    try:
        wait = WebDriverWait(driver, 5)
        # Flipkart login popup close '✕' often is a button or span with that text
        close_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(@class,'_2KpZ6l') and contains(.,'✕')] | //button[contains(.,'✕')] | //span[text()='✕']")))
        close_btn.click()
    except Exception:
        # popup did not appear or couldn't be found — ignore
        pass

def search_and_click_first_samsung(driver, query="Samsung 24 mobile"):
    wait = WebDriverWait(driver, 15)

    # 1) Open Flipkart
    driver.get("https://www.flipkart.com/")

    # 2) Close login popup (if present)
    close_login_popup_if_present(driver)

    # 3) Wait for search box and type query
    search_box = wait.until(EC.presence_of_element_located((By.NAME, "q")))
    search_box.clear()
    search_box.send_keys(query)
    search_box.send_keys(Keys.RETURN)

    # 4) Wait for results container to load
    # Flipkart layout can have two types: grid of cards or list; look for items with 'Samsung' text
    # We'll wait for product cards to appear then find the first Samsung match
    wait.until(EC.presence_of_all_elements_located((By.XPATH, "//div[contains(@class,'_1YokD2')]")))

    # 5) Find first product whose title contains 'Samsung'
    # We search product title nodes and click the ancestor anchor
    product_xpath = "(//a[contains(@href,'/p/') and .//div[contains(text(),'Samsung')] | //div[contains(@class,'_4rR01T') and contains(.,'Samsung')]/ancestor::a)[1]"
    try:
        first_samsung = wait.until(EC.element_to_be_clickable((By.XPATH, product_xpath)))
    except Exception:
        # fallback: find first product card with 'Samsung' in any text
        fallback_xpath = "(//a[contains(@href,'/p/') and contains(.,'Samsung')])[1]"
        first_samsung = wait.until(EC.element_to_be_clickable((By.XPATH, fallback_xpath)))

    # 6) Open product (it may open a new tab)
    first_samsung.click()

    # 7) Handle new tab/window: switch if one opened
    time.sleep(1)  # small pause for new tab to open
    handles = driver.window_handles
    if len(handles) > 1:
        driver.switch_to.window(handles[-1])

    # 8) Wait for product page title or 'Add to cart' button to ensure page loaded
    try:
        wait.until(EC.presence_of_element_located((By.XPATH, "//button[contains(.,'ADD TO CART') or contains(.,'Add to cart') or contains(.,'Buy Now') or contains(@class,'_2KpZ6l _2U9uOA _3v1-ww')]")))
    except Exception:
        # If page didn't load in expected way, continue anyway
        pass

def main():
    driver = setup_driver()
    try:
        search_and_click_first_samsung(driver, "Samsung 24 mobile")
        print("Clicked first Samsung product. You can extend to add-to-cart or validations.")
        time.sleep(5)  # keep browser open to visually verify
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
