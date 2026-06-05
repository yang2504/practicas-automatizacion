"""
Práctica 2 - Selenium WebDriver con Python
Ejercicio 2: Inicio de Sesión Correcto
Sitio: https://automationexercise.com

NOTA: Antes de ejecutar, asegúrate de haber ejecutado el Ejercicio 1
      o tener una cuenta válida registrada. Actualiza TEST_EMAIL y TEST_PASS.
"""

import time
import os
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.firefox.options import Options

# ── Configuración ──────────────────────────────────────────────
BASE_URL       = "https://automationexercise.com"
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# ⚠️ Actualiza con el email registrado en el Ejercicio 1
TEST_EMAIL = "jared_selenium_XXXXXXXXXX@testmail.com"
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
class TestLoginCorrecto:

    def setup_method(self):
        self.driver = get_driver()
        self.wait   = WebDriverWait(self.driver, 15)

    def teardown_method(self):
        self.driver.quit()

    def test_login_exitoso(self):
        driver = self.driver
        wait   = self.wait

        # 1. Abrir sitio
        driver.get(BASE_URL)
        assert "Automation Exercise" in driver.title, "Título de página incorrecto"
        screenshot(driver, "ej2_01_homepage")
        print("  [PASO 1] Página de inicio cargada correctamente")

        # 2. Navegar a Login
        driver.find_element(By.XPATH, "//a[@href='/login']").click()
        wait.until(EC.visibility_of_element_located(
            (By.XPATH, "//div[@class='login-form']/h2")
        ))
        screenshot(driver, "ej2_02_login_form")

        # VALIDACIÓN: Formulario de login visible
        login_title = driver.find_element(By.XPATH, "//div[@class='login-form']/h2").text
        assert login_title == "Login to your account", \
            f"Se esperaba 'Login to your account' pero se obtuvo '{login_title}'"
        print(f"  [ASSERT OK] Título formulario login: '{login_title}'")

        # 3. Ingresar credenciales válidas
        assert "XXXXXXXXXX" not in TEST_EMAIL, (
            "Actualiza TEST_EMAIL con el email registrado en el Ejercicio 1 antes de ejecutar este test."
        )
        driver.find_element(By.XPATH, "//input[@data-qa='login-email']").send_keys(TEST_EMAIL)
        driver.find_element(By.XPATH, "//input[@data-qa='login-password']").send_keys(TEST_PASS)
        screenshot(driver, "ej2_03_credenciales")
        print(f"  [PASO 2] Credenciales ingresadas | Email: {TEST_EMAIL}")

        # 4. Clic en Login
        driver.find_element(By.XPATH, "//button[@data-qa='login-button']").click()
        try:
            wait.until(EC.visibility_of_element_located(
                (By.XPATH, "//a[contains(., 'Logged in as')]")
            ))
        except TimeoutException:
            screenshot(driver, "ej2_04_login_error")
            error_messages = driver.find_elements(By.XPATH, "//p[contains(., 'incorrect') or contains(., 'Invalid') or contains(., 'error')]")
            error_text = error_messages[0].text if error_messages else "No se encontró mensaje de error visible."
            raise AssertionError(
                f"Login falló después de enviar credenciales. Revisa TEST_EMAIL/TEST_PASS.\nMensaje de error: {error_text}"
            )

        # VALIDACIÓN PRINCIPAL: Sesión activa en navbar
        logged_in = driver.find_element(By.XPATH, "//a[contains(., 'Logged in as')]").text
        assert "Logged in as" in logged_in, \
            f"No se encontró sesión activa. Navbar: '{logged_in}'"
        print(f"  [ASSERT OK] Sesión activa: '{logged_in}'")
        screenshot(driver, "ej2_04_logged_in")

        # VALIDACIÓN: URL redirigida a página de inicio
        current_url = driver.current_url
        assert current_url == f"{BASE_URL}/", \
            f"URL inesperada tras login: '{current_url}'"
        print(f"  [ASSERT OK] URL correcta: '{current_url}'")

        # VALIDACIÓN: Botón Logout presente (confirma sesión activa)
        logout_btn = driver.find_element(By.XPATH, "//a[@href='/logout']")
        assert logout_btn.is_displayed(), "El botón Logout no es visible"
        print("  [ASSERT OK] Botón Logout visible → sesión activa confirmada")
        screenshot(driver, "ej2_05_logout_visible")

        print("\n  --------------------------------------")
        print("  OK EJERCICIO 2 COMPLETADO EXITOSAMENTE")
        print("  --------------------------------------")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
