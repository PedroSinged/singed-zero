import ubluetooth
import time

from oled import ui

# Eventos BLE
_IRQ_SCAN_RESULT = 5
_IRQ_SCAN_DONE = 6

dispositivos = {}


def executar_ble_scan(oled, botao_select):
    ble = ubluetooth.BLE()
    ble.active(True)

    # Aguarda botao ser solto antes de comecar
    botao_select.aguardar_solto()

    # Limpa dispositivos anteriores
    dispositivos.clear()

    def callback(evento, dados):
        if evento == _IRQ_SCAN_RESULT:
            addr_type, addr, adv_type, rssi, adv_data = dados
            mac = ':'.join(['%02x' % b for b in bytes(addr)])
            nome = _extrair_nome(adv_data)
            dispositivos[mac] = {
                'mac': mac,
                'nome': nome if nome else '<Desconhecido>',
                'rssi': rssi
            }

    ble.irq(callback)
    ble.gap_scan(0, 30000, 30000, False)

    while True:
        if botao_select.segurando():
            botao_select.aguardar_solto()
            break

        # Atualiza contagem na tela
        ui.desenhar_status(oled, "BLE Scanner", [
            ("Dispositivos:", 0, 16),
            (str(len(dispositivos)), 100, 16),
            ("Scanneando...", 10, 32),
        ])
        time.sleep(0.5)

    ble.gap_scan(None)
    ble.active(False)
    return list(dispositivos.values())


def _extrair_nome(adv_data):
    i = 0
    while i < len(adv_data):
        length = adv_data[i]
        if length == 0:
            break
        tipo = adv_data[i + 1]
        if tipo in (0x08, 0x09):
            return bytes(adv_data[i + 2:i + 1 + length]).decode('utf-8', 'ignore')
        i += 1 + length
    return None
