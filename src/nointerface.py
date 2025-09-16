import time
import subprocess
import pyautogui
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By


def coletar_noticias(limit=5):
    """Coleta títulos, links e conteúdo de notícias da Binance."""
    driver_path = "/usr/local/bin/chromedriver"
    service = Service(driver_path)
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(service=service, options=options)
    driver.get("https://www.binance.com/en/square/news/all")
    time.sleep(5)

    noticias = driver.find_elements(By.CSS_SELECTOR, 'h3[data-bn-type="text"]')

    dados = []
    for noticia in noticias[:limit]:
        try:
            titulo = noticia.text
            link = noticia.find_element(By.XPATH, "..").get_attribute("href")

            driver.execute_script(f"window.open('{link}', '_blank');")
            driver.switch_to.window(driver.window_handles[-1])
            time.sleep(3)

            paragrafos = driver.find_elements(By.TAG_NAME, "p")
            conteudo = "\n".join(
                [p.text for p in paragrafos if p.text.strip() != ""]
            )

            dados.append((titulo, link, conteudo[:1000]))

            driver.close()
            driver.switch_to.window(driver.window_handles[0])
        except Exception as e:
            print("Erro:", e)

    driver.quit()
    return dados


def escrever_no_writer(dados):
    """Abre o LibreOffice Writer e escreve os dados coletados."""
    try:
        subprocess.Popen(["libreoffice", "--writer"])
    except FileNotFoundError:
        subprocess.Popen(["soffice", "--writer"])

    time.sleep(5)
    pyautogui.click(600, 400)  # ajuste se necessário

    for titulo, link, conteudo in dados:
        pyautogui.write(titulo, interval=0.02)
        pyautogui.press("enter")
        pyautogui.write(link, interval=0.02)
        pyautogui.press("enter")
        pyautogui.write(conteudo, interval=0.01)
        pyautogui.press("enter")
        pyautogui.press("enter")


if __name__ == "__main__":
    noticias = coletar_noticias(limit=5)
    escrever_no_writer(noticias)
