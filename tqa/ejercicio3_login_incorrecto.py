"""
Práctica 2 - Selenium WebDriver con Python
Ejercicio 3: Inicio de Sesión Incorrecto
Sitio: https://automationexercise.com
"""

import os
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.firefox.options import Options

# ── Configuración ──────────────────────────────────────────────
BASE_URL       = "https://automationexercise.com"
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# Credenciales inválidas (no deben existir en el sistema)
INVALID_EMAIL = "usuario_invalido_xyz@noexiste.com"
INVALID_PASS  = "ContraseñaIncorrecta999"
EXPECTED_ERROR = "Your email or password is incorrect!"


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
class TestLoginIncorrecto:

    def setup_method(self):
        self.driver = get_driver()
        self.wait   = WebDriverWait(self.driver, 15)

    def teardown_method(self):
        self.driver.quit()

    def test_login_invalido(self):
        driver = self.driver
        wait   = self.wait

        # 1. Abrir sitio
        driver.get(BASE_URL)
        assert "Automation Exercise" in driver.title, "Título de página incorrecto"
        screenshot(driver, "ej3_01_homepage")
        print("  [PASO 1] Página de inicio cargada correctamente")

        # 2. Navegar a Login
        driver.find_element(By.XPATH, "//a[@href='/login']").click()
        wait.until(EC.visibility_of_element_located(
            (By.XPATH, "//div[@class='login-form']/h2")
        ))

        # VALIDACIÓN: Formulario de login visible
        login_title = driver.find_element(By.XPATH, "//div[@class='login-form']/h2").text
        assert login_title == "Login to your account", \
            f"Se esperaba 'Login to your account' pero se obtuvo '{login_title}'"
        print(f"  [ASSERT OK] Título formulario: '{login_title}'")
        screenshot(driver, "ej3_02_login_form")

        # 3. Ingresar credenciales inválidas
        driver.find_element(By.XPATH, "//input[@data-qa='login-email']").send_keys(INVALID_EMAIL)
        driver.find_element(By.XPATH, "//input[@data-qa='login-password']").send_keys(INVALID_PASS)
        screenshot(driver, "ej3_03_credenciales_invalidas")
        print(f"  [PASO 2] Credenciales inválidas ingresadas | Email: {INVALID_EMAIL}")

        # 4. Intentar login
        driver.find_element(By.XPATH, "//button[@data-qa='login-button']").click()
        wait.until(EC.visibility_of_element_located(
            (By.XPATH, f"//p[contains(text(), 'incorrect')]")
        ))

        # VALIDACIÓN PRINCIPAL: Mensaje de error mostrado
        error_msg = driver.find_element(
            By.XPATH, "//p[contains(text(), 'incorrect')]"
        ).text
        assert EXPECTED_ERROR in error_msg, \
            f"Mensaje de error incorrecto. Se obtuvo: '{error_msg}'"
        print(f"  [ASSERT OK] Mensaje de error: '{error_msg}'")
        screenshot(driver, "ej3_04_mensaje_error")

        # VALIDACIÓN: Error es visible en pantalla
        error_elem = driver.find_element(By.XPATH, "//p[contains(text(), 'incorrect')]")
        assert error_elem.is_displayed(), "El mensaje de error no es visible"
        print("  [ASSERT OK] Mensaje de error visible en pantalla")

        # VALIDACIÓN: No hay sesión activa
        logged_in_elements = driver.find_elements(By.XPATH, "//a[contains(., 'Logged in as')]")
        assert len(logged_in_elements) == 0, \
            "Se encontró sesión activa cuando no debería existir"
        print("  [ASSERT OK] Sin sesión activa → acceso denegado correctamente")

        # VALIDACIÓN: URL sigue siendo /login
        current_url = driver.current_url
        assert "/login" in current_url, \
            f"La URL no es /login tras fallo de autenticación: '{current_url}'"
        print(f"  [ASSERT OK] URL permanece en login: '{current_url}'")
        screenshot(driver, "ej3_05_url_login")

        print("\n  --------------------------------------")
        print("  OK EJERCICIO 3 COMPLETADO EXITOSAMENTE")
        print("  --------------------------------------")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
