"""
Práctica 2 - Selenium WebDriver con Python
Ejercicio 1: Registro de Usuario
Sitio: https://automationexercise.com
"""

import time
import os
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.firefox.options import Options

# ── Configuración ──────────────────────────────────────────────
BASE_URL   = "https://automationexercise.com"
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# Datos de prueba
TEST_NAME  = "Jared Selenium"
TEST_EMAIL = f"jared_selenium_{int(time.time())}@testmail.com"
TEST_PASS  = "Test@12345"


# ── Helpers ────────────────────────────────────────────────────
def screenshot(driver, name):
    path = os.path.join(SCREENSHOT_DIR, f"{name}.png")
    driver.save_screenshot(path)
    print(f"  [CAPTURA] {path}")
    return path


def get_driver():
    opts = Options()
    opts.add_argument("--headless")
    opts.add_argument("--width=1280")
    opts.add_argument("--height=900")
    driver = webdriver.Firefox(options=opts)
    driver.implicitly_wait(10)
    return driver


# ── Test ───────────────────────────────────────────────────────
class TestRegistroUsuario:

    def setup_method(self):
        self.driver = get_driver()
        self.wait   = WebDriverWait(self.driver, 15)

    def teardown_method(self):
        self.driver.quit()

    def test_registro_exitoso(self):
        driver = self.driver
        wait   = self.wait

        # 1. Abrir sitio
        driver.get(BASE_URL)
        assert "Automation Exercise" in driver.title, "Título de página incorrecto"
        screenshot(driver, "ej1_01_homepage")
        print("  [PASO 1] Página de inicio cargada correctamente")

        # 2. Navegar a Signup / Login
        driver.find_element(By.XPATH, "//a[@href='/login']").click()
        wait.until(EC.visibility_of_element_located(
            (By.XPATH, "//div[@class='signup-form']/h2")
        ))
        screenshot(driver, "ej1_02_signup_form")
        print("  [PASO 2] Formulario de registro visible")

        # VALIDACIÓN: Título del formulario de registro
        signup_title = driver.find_element(By.XPATH, "//div[@class='signup-form']/h2").text
        assert signup_title == "New User Signup!", \
            f"Se esperaba 'New User Signup!' pero se obtuvo '{signup_title}'"
        print(f"  [ASSERT OK] Título formulario: '{signup_title}'")

        # 3. Ingresar nombre y email
        driver.find_element(
            By.XPATH, "/html/body/section/div/div/div[3]/div/form/input[2]"
        ).send_keys(TEST_NAME)

        driver.find_element(By.XPATH, "//input[@data-qa='signup-email']").send_keys(TEST_EMAIL)
        screenshot(driver, "ej1_03_datos_iniciales")
        print(f"  [PASO 3] Nombre: '{TEST_NAME}' | Email: '{TEST_EMAIL}'")

        # 4. Clic en Signup
        driver.find_element(By.XPATH, "//button[@data-qa='signup-button']").click()
        wait.until(EC.visibility_of_element_located(
            (By.XPATH, "//div[@class='login-form']/h2/b")
        ))

        # VALIDACIÓN: Página de información de cuenta
        account_title = driver.find_element(By.XPATH, "//div[@class='login-form']/h2/b").text
        assert account_title.strip().lower() == "enter account information", \
            f"Se esperaba 'Enter Account Information' pero se obtuvo '{account_title}'"
        print(f"  [ASSERT OK] Título cuenta: '{account_title}'")
        screenshot(driver, "ej1_04_account_info")

        # 5. Completar formulario de cuenta
        driver.find_element(By.ID, "id_gender1").click()                          # Mr.
        driver.find_element(By.ID, "password").send_keys(TEST_PASS)
        Select(driver.find_element(By.ID, "days")).select_by_value("15")
        Select(driver.find_element(By.ID, "months")).select_by_value("6")
        Select(driver.find_element(By.ID, "years")).select_by_value("1995")
        driver.find_element(By.ID, "first_name").send_keys("Jared")
        driver.find_element(By.ID, "last_name").send_keys("Selenium")
        driver.find_element(By.ID, "address1").send_keys("Av. Test 123")
        Select(driver.find_element(By.ID, "country")).select_by_value("United States")
        driver.find_element(By.ID, "state").send_keys("California")
        driver.find_element(By.ID, "city").send_keys("Los Angeles")
        driver.find_element(By.ID, "zipcode").send_keys("90001")
        driver.find_element(By.ID, "mobile_number").send_keys("5551234567")
        screenshot(driver, "ej1_05_formulario_completo")
        print("  [PASO 4] Formulario de cuenta completado")

        # 6. Crear cuenta
        driver.find_element(By.XPATH, "//button[@data-qa='create-account']").click()
        wait.until(EC.visibility_of_element_located(
            (By.XPATH, "//h2[@data-qa='account-created']")
        ))

        # VALIDACIÓN PRINCIPAL: Cuenta creada exitosamente
        created_msg = driver.find_element(By.XPATH, "//h2[@data-qa='account-created']").text
        assert created_msg == "ACCOUNT CREATED!", \
            f"Se esperaba 'ACCOUNT CREATED!' pero se obtuvo '{created_msg}'"
        print(f"  [ASSERT OK] Mensaje confirmación: '{created_msg}'")
        screenshot(driver, "ej1_06_account_created")

        # 7. Continuar y validar sesión activa
        driver.find_element(By.XPATH, "//a[@data-qa='continue-button']").click()
        wait.until(EC.visibility_of_element_located(
            (By.XPATH, "//a[contains(., 'Logged in as')]")
        ))

        # VALIDACIÓN FINAL: Usuario logueado en navbar
        logged_in = driver.find_element(By.XPATH, "//a[contains(., 'Logged in as')]").text
        assert "Logged in as" in logged_in, \
            f"No se encontró sesión activa. Texto navbar: '{logged_in}'"
        print(f"  [ASSERT OK] Sesión activa: '{logged_in}'")
        screenshot(driver, "ej1_07_logged_in")

        print("\n  --------------------------------------")
        print("  OK EJERCICIO 1 COMPLETADO EXITOSAMENTE")
        print("  --------------------------------------")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
