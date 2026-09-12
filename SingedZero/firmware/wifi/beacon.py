import network
import urandom
import time

import settings
from oled import ui

SSIDS_SINGED = [
    "Do not chase Singed",
    "Singed WiFi",
    "Potion Seller",
    "I am the chemist",
    "Insanity Potion",
    "Fling me if u can",
    "Proxy King",
    "Mixed a new one",
    "Zyra was a mistake",
]

SSIDS_HACKER = [
    "FBI Surveillance Van",
    "NSA_Monitor_Unit_3",
    "Not A Bomb",
    "Definitely Not FBI",
    "HackTheWifi",
    "WarDriving_Active",
    "P4ck3t_Sn1ff3r",
    "Rede_Segura_Confie",
    "SkyNet_Node_7",
]

CHARS = "abcdefghijklmnopqrstuvwxyz0123456789"


def gerar_ssid_random():
    tamanho = urandom.randint(6, 16)
    return ''.join([urandom.choice(CHARS) for _ in range(tamanho)])


def executar_beacon(oled, modo, botao_select):
    # Garante que o AP começa desligado antes de religar
    ap = network.WLAN(network.AP_IF)
    ap.active(False)
    time.sleep(0.3)
    ap.active(True)

    # authmode nao muda entre trocas de SSID - configurar uma vez so evita
    # que o ESP-IDF reprocesse esse campo a cada ap.config() do loop
    try:
        ap.config(authmode=0)
    except Exception:
        pass

    if modo == "singed":
        lista = SSIDS_SINGED
    elif modo == "hacker":
        lista = SSIDS_HACKER
    else:
        lista = None

    idx = 0
    intervalo = settings.obter("intervalo_beacon")

    # A troca de SSID (ap.config) forca o ESP-IDF a reiniciar o AP
    # internamente - isso e o gargalo real de velocidade, nao o firmware.
    # Redesenhar o OLED (I2C) a cada troca so soma mais atraso, entao a
    # tela e atualizada com menos frequencia que o SSID no ar.
    DESENHOS_POR_TROCAS = 3
    contagem = 0

    # Aguarda o botao ser solto antes de comecar
    botao_select.aguardar_solto()

    while True:
        if botao_select.segurando():
            botao_select.aguardar_solto()
            break

        # Escolhe o SSID
        if lista:
            ssid = lista[idx % len(lista)]
            idx += 1
        else:
            ssid = gerar_ssid_random()

        # Configura o AP
        try:
            ap.config(essid=ssid)
        except Exception:
            pass

        contagem += 1
        if contagem >= DESENHOS_POR_TROCAS:
            contagem = 0
            linhas = [(modo.upper(), 40, 14), (ssid[:16], 0, 32)]
            if len(ssid) > 16:
                linhas.append((ssid[16:], 0, 44))
            ui.desenhar_status(oled, "BEACON SPAM", linhas)

        time.sleep(intervalo)

    # Desliga o AP ao sair
    ap.active(False)
    time.sleep(0.2)
