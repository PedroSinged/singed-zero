import machine
import ssd1306
import time

from input import Botoes
from oled import ui
import settings
from configs import executar_configs
from wifi.scanner import executar_scan
from wifi.beacon import executar_beacon
from bluetooth.ble_scanner import executar_ble_scan
from bluetooth.ble_spam import executar_ble_spam
from bluetooth.ble_spam_android import executar_ble_spam_android

# Hardware
i2c = machine.I2C(0, scl=machine.Pin(22), sda=machine.Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

if hasattr(oled, "contrast"):
    try:
        oled.contrast(int(settings.obter("contraste")))
    except Exception:
        pass

botoes = Botoes(
    machine.Pin(15, machine.Pin.IN, machine.Pin.PULL_UP),
    machine.Pin(4, machine.Pin.IN, machine.Pin.PULL_UP),
    machine.Pin(5, machine.Pin.IN, machine.Pin.PULL_UP),
)

# Estado atual
estado_atual = "menu_principal"
menu_pos = 0

# Resultados do scan Wi-Fi
redes_24 = []
redes_5g = []
redes_pos = 0
origem_scan = "scan_24"

# Resultados do scan BLE
dispositivos_ble = []
ble_pos = 0

MSG_VAZIA_REDES = ("Nenhuma rede", "encontrada.")
MSG_VAZIA_BLE = ("Nenhum disp.", "encontrado.")

# Menus
menus = {
    "menu_principal": ["Wi-Fi", "Bluetooth", "Sub-GHz", "Configs"],
    "menu_wifi":      ["Scanner 2.4G", "Scanner 5G+", "Beacon Spam", "Deauth", "Voltar"],
    "menu_beacon":    ["Singed Mode", "Hacker Mode", "Random Mode", "Voltar"],
    "menu_bluetooth": ["BLE Scanner", "Apple Spam", "Android Spam", "Voltar"],
}

navegacao = {
    "menu_principal": ["menu_wifi", "menu_bluetooth", None, "configs"],
    "menu_wifi":      ["scan_24", "scan_5g", "menu_beacon", None, "menu_principal"],
    "menu_beacon":    ["beacon_singed", "beacon_hacker", "beacon_random", "menu_wifi"],
    "menu_bluetooth": ["ble_scan", "ble_spam", "ble_spam_android", "menu_principal"],
}


def formatar_rede(rede):
    return rede['ssid'][:12], str(rede['rssi'])


def formatar_ble(disp):
    return disp['nome'][:12], str(disp['rssi'])


def desenhar_detalhes(rede):
    seg = ["Open", "WEP", "WPA", "WPA2", "WPA/WPA2"]
    oled.fill(0)
    ui.cabecalho(oled, rede['ssid'][:16])
    oled.text("CH:" + str(rede['canal']), 0, 14)
    oled.text(str(rede['rssi']) + "dBm", 60, 14)
    oled.text(seg[rede['seguranca']] if rede['seguranca'] < len(seg) else "???", 0, 28)
    oled.text(rede['bssid'], 0, 42)
    oled.text(rede['faixa'], 0, 56)
    oled.show()


def desenhar_detalhes_ble(disp):
    oled.fill(0)
    ui.cabecalho(oled, disp['nome'][:16])
    oled.text("MAC:", 0, 14)
    oled.text(disp['mac'][:17], 0, 24)
    oled.text("RSSI:", 0, 38)
    oled.text(str(disp['rssi']) + " dBm", 40, 38)
    ui.rodape(oled, "[any] voltar")
    oled.show()


# Loop principal
time.sleep(0.5)
ui.desenhar_menu(oled, menus[estado_atual], menu_pos)

while True:
    # Navegacao em menus
    if estado_atual in menus:
        itens = menus[estado_atual]

        if botoes.cima.pressionado():
            menu_pos = (menu_pos - 1) % len(itens)
            ui.desenhar_menu(oled, itens, menu_pos)

        if botoes.baixo.pressionado():
            menu_pos = (menu_pos + 1) % len(itens)
            ui.desenhar_menu(oled, itens, menu_pos)

        if botoes.select.pressionado():
            proximo = navegacao[estado_atual][menu_pos]
            if proximo in ("scan_24", "scan_5g"):
                redes_24, redes_5g = executar_scan(oled)
                origem_scan = proximo
                estado_atual = proximo
                redes_pos = 0
                redes = redes_24 if proximo == "scan_24" else redes_5g
                ui.desenhar_lista(oled, redes, redes_pos, formatar_rede, MSG_VAZIA_REDES)
            elif proximo in ("beacon_singed", "beacon_hacker", "beacon_random"):
                estado_atual = proximo
                modo = proximo.replace("beacon_", "")
                executar_beacon(oled, modo, botoes.select)
                estado_atual = "menu_beacon"
                menu_pos = 0
                ui.desenhar_menu(oled, menus["menu_beacon"], menu_pos)
            elif proximo == "ble_scan":
                dispositivos_ble = executar_ble_scan(oled, botoes.select)
                estado_atual = "lista_ble"
                ble_pos = 0
                ui.desenhar_lista(oled, dispositivos_ble, ble_pos, formatar_ble, MSG_VAZIA_BLE)
            elif proximo == "ble_spam":
                estado_atual = proximo
                executar_ble_spam(oled, botoes.select)
                estado_atual = "menu_bluetooth"
                menu_pos = 0
                ui.desenhar_menu(oled, menus["menu_bluetooth"], menu_pos)
            elif proximo == "ble_spam_android":
                estado_atual = proximo
                executar_ble_spam_android(oled, botoes.select)
                estado_atual = "menu_bluetooth"
                menu_pos = 0
                ui.desenhar_menu(oled, menus["menu_bluetooth"], menu_pos)
            elif proximo == "configs":
                executar_configs(oled, botoes)
                ui.desenhar_menu(oled, itens, menu_pos)
            elif proximo:
                estado_atual = proximo
                menu_pos = 0
                ui.desenhar_menu(oled, menus[estado_atual], menu_pos)
            else:
                ui.em_breve(oled)
                ui.desenhar_menu(oled, itens, menu_pos)

    # Navegacao na lista de redes Wi-Fi
    elif estado_atual in ("scan_24", "scan_5g"):
        redes = redes_24 if estado_atual == "scan_24" else redes_5g

        if botoes.cima.pressionado():
            if redes:
                redes_pos = (redes_pos - 1) % len(redes)
                ui.desenhar_lista(oled, redes, redes_pos, formatar_rede, MSG_VAZIA_REDES)

        if botoes.baixo.pressionado():
            if redes:
                redes_pos = (redes_pos + 1) % len(redes)
                ui.desenhar_lista(oled, redes, redes_pos, formatar_rede, MSG_VAZIA_REDES)

        if botoes.select.pressionado():
            if redes:
                estado_atual = "detalhes_rede"
                desenhar_detalhes(redes[redes_pos])
            else:
                estado_atual = "menu_wifi"
                menu_pos = 0
                ui.desenhar_menu(oled, menus["menu_wifi"], menu_pos)

    # Tela de detalhes Wi-Fi
    elif estado_atual == "detalhes_rede":
        if botoes.select.pressionado() or botoes.cima.pressionado() or botoes.baixo.pressionado():
            estado_atual = origem_scan
            redes = redes_24 if origem_scan == "scan_24" else redes_5g
            ui.desenhar_lista(oled, redes, redes_pos, formatar_rede, MSG_VAZIA_REDES)

    # Navegacao na lista BLE
    elif estado_atual == "lista_ble":
        if botoes.cima.pressionado():
            if dispositivos_ble:
                ble_pos = (ble_pos - 1) % len(dispositivos_ble)
                ui.desenhar_lista(oled, dispositivos_ble, ble_pos, formatar_ble, MSG_VAZIA_BLE)

        if botoes.baixo.pressionado():
            if dispositivos_ble:
                ble_pos = (ble_pos + 1) % len(dispositivos_ble)
                ui.desenhar_lista(oled, dispositivos_ble, ble_pos, formatar_ble, MSG_VAZIA_BLE)

        if botoes.select.pressionado():
            if dispositivos_ble:
                estado_atual = "detalhes_ble"
                desenhar_detalhes_ble(dispositivos_ble[ble_pos])
            else:
                estado_atual = "menu_bluetooth"
                menu_pos = 0
                ui.desenhar_menu(oled, menus["menu_bluetooth"], menu_pos)

    # Tela de detalhes BLE
    elif estado_atual == "detalhes_ble":
        if botoes.select.pressionado() or botoes.cima.pressionado() or botoes.baixo.pressionado():
            estado_atual = "lista_ble"
            ui.desenhar_lista(oled, dispositivos_ble, ble_pos, formatar_ble, MSG_VAZIA_BLE)

    time.sleep(0.02)
