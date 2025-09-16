import tkinter as tk
from tkinter import messagebox
import time
import subprocess
import pyautogui
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By


def coletar_noticias(url, seletor, limit):
    driver_path = "/usr/local/bin/chromedriver"
    service = Service(driver_path)
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(service=service, options=options)
    driver.get(url)
    time.sleep(5)

    elementos = driver.find_elements(By.CSS_SELECTOR, seletor)
    dados = []

    for elemento in elementos[:limit]:
        try:
            titulo = elemento.text
            link = elemento.find_element(By.XPATH, "..").get_attribute("href")

            driver.execute_script(f"window.open('{link}', '_blank');")
            driver.switch_to.window(driver.window_handles[-1])
            time.sleep(3)

            paragrafos = driver.find_elements(By.TAG_NAME, "p")
            conteudo = "\n".join([p.text for p in paragrafos if p.text.strip() != ""])

            dados.append((titulo, link, conteudo[:1000]))

            driver.close()
            driver.switch_to.window(driver.window_handles[0])
        except Exception as e:
            print("Erro:", e)

    driver.quit()
    return dados


def escrever_no_writer(dados):
    try:
        subprocess.Popen(["libreoffice", "--writer"])
    except FileNotFoundError:
        subprocess.Popen(["soffice", "--writer"])

    time.sleep(5)
    pyautogui.click(600, 400)

    for titulo, link, conteudo in dados:
        pyautogui.write(titulo, interval=0.02)
        pyautogui.press("enter")
        pyautogui.write(link, interval=0.02)
        pyautogui.press("enter")
        pyautogui.write(conteudo, interval=0.01)
        pyautogui.press("enter")
        pyautogui.press("enter")


def iniciar():
    url = entry_url.get().strip()
    seletor = entry_seletor.get().strip()
    try:
        limit = int(entry_limit.get().strip())
    except ValueError:
        messagebox.showerror("Erro", "O limite precisa ser um número inteiro.")
        return

    if not url or not seletor:
        messagebox.showerror("Erro", "Preencha todos os campos!")
        return

    messagebox.showinfo("Coletando", "Iniciando a coleta de dados...")
    dados = coletar_noticias(url, seletor, limit)
    escrever_no_writer(dados)
    messagebox.showinfo("Sucesso", "As notícias foram exportadas para o Writer!")


# ------------------ Tkinter UI ------------------
root = tk.Tk()
root.title("Coletor de Notícias")
root.geometry("400x250")

tk.Label(root, text="URL do site:").pack(pady=5)
entry_url = tk.Entry(root, width=50)
entry_url.pack()

tk.Label(root, text="Seletor CSS:").pack(pady=5)
entry_seletor = tk.Entry(root, width=50)
entry_seletor.pack()

tk.Label(root, text="Limite de notícias:").pack(pady=5)
entry_limit = tk.Entry(root, width=10)
entry_limit.pack()

btn = tk.Button(root, text="Executar", command=iniciar)
btn.pack(pady=20)

root.mainloop()
