import settings
from oled import ui

# chave, minimo, maximo, passo
_ITENS = [
    ("contraste", 50, 255, 15),
    ("intervalo_beacon", 0.1, 2.0, 0.1),
    ("intervalo_ble_spam", 0.1, 2.0, 0.1),
]

_ROTULOS = {
    "contraste": "Contraste",
    "intervalo_beacon": "Interv. Beacon",
    "intervalo_ble_spam": "Interv. BLE",
}


def executar_configs(oled, botoes):
    """Tela de configuracoes. Cima/baixo navegam, select incrementa o
    valor selecionado (ou sai, no item 'Voltar')."""
    cfg = settings.carregar()
    pos = 0
    total = len(_ITENS) + 1  # + "Voltar"

    botoes.select.aguardar_solto()

    def desenhar():
        oled.fill(0)
        ui.cabecalho(oled, "Configuracoes")
        for i, (chave, _min, _max, _passo) in enumerate(_ITENS):
            y = 14 + i * 12
            marcador = ">" if i == pos else " "
            oled.text("{} {}:{}".format(marcador, _ROTULOS[chave], round(cfg[chave], 2)), 0, y)
        y = 14 + len(_ITENS) * 12
        oled.text(("> " if pos == len(_ITENS) else "  ") + "Voltar", 0, y)
        ui.rodape(oled, "select: +/ok")
        oled.show()

    desenhar()
    while True:
        if botoes.cima.pressionado():
            pos = (pos - 1) % total
            desenhar()

        if botoes.baixo.pressionado():
            pos = (pos + 1) % total
            desenhar()

        if botoes.select.pressionado():
            if pos == len(_ITENS):
                break
            chave, minimo, maximo, passo = _ITENS[pos]
            novo = round(cfg[chave] + passo, 2)
            cfg[chave] = minimo if novo > maximo else novo
            desenhar()

    settings.salvar()
    if hasattr(oled, "contrast"):
        try:
            oled.contrast(int(cfg["contraste"]))
        except Exception:
            pass
