import time


def cabecalho(oled, titulo):
    x = max(0, (128 - len(titulo) * 8) // 2)
    oled.text(titulo, x, 0)
    oled.hline(0, 10, 128, 1)


def rodape(oled, texto):
    x = max(0, (128 - len(texto) * 8) // 2)
    oled.text(texto, x, 54)


def em_breve(oled, texto="Em breve"):
    oled.fill(0)
    x = max(0, (128 - len(texto) * 8) // 2)
    oled.text(texto, x, 28)
    oled.show()
    time.sleep(1)


def loading(oled, texto="Scanneando", ciclos=6, delay=0.4):
    for i in range(ciclos):
        oled.fill(0)
        oled.text(texto + "." * ((i % 3) + 1), 10, 28)
        oled.show()
        time.sleep(delay)


def desenhar_menu(oled, itens, pos, por_pagina=4):
    oled.fill(0)
    altura = 64 // por_pagina
    inicio = (pos // por_pagina) * por_pagina
    for i, idx in enumerate(range(inicio, min(inicio + por_pagina, len(itens)))):
        y = i * altura
        if idx == pos:
            oled.fill_rect(0, y, 128, altura, 1)
            oled.text("> " + itens[idx], 4, y + 4, 0)
        else:
            oled.text("  " + itens[idx], 4, y + 4, 1)
    oled.show()


def desenhar_lista(oled, itens, pos, formatar_item, msg_vazia,
                    rodape_txt="[select] voltar", por_pagina=3):
    """Lista paginada generica.

    formatar_item(item) -> (texto_principal, texto_secundario)
    msg_vazia -> (linha1, linha2) exibidas quando a lista esta vazia
    """
    oled.fill(0)
    if not itens:
        oled.text(msg_vazia[0], 10, 16)
        oled.text(msg_vazia[1], 10, 32)
        oled.text(rodape_txt, 4, 50)
        oled.show()
        return

    altura = 20
    inicio = (pos // por_pagina) * por_pagina
    for i, idx in enumerate(range(inicio, min(inicio + por_pagina, len(itens)))):
        y = i * altura
        if y + 18 > 64:
            break
        principal, secundario = formatar_item(itens[idx])
        if idx == pos:
            oled.fill_rect(0, y, 128, 18, 1)
            oled.text(principal, 4, y + 2, 0)
            oled.text(secundario, 96, y + 2, 0)
        else:
            oled.text(principal, 4, y + 2, 1)
            oled.text(secundario, 96, y + 2, 1)
    oled.show()


def desenhar_status(oled, titulo, linhas, rodape_txt="[select] parar"):
    """Tela de status generica: cabecalho + N linhas (texto, x, y) + rodape.

    Usada pelos loops de scan/spam (BLE scanner, beacon spam, BLE spam).
    """
    oled.fill(0)
    cabecalho(oled, titulo)
    for texto, x, y in linhas:
        oled.text(texto, x, y)
    rodape(oled, rodape_txt)
    oled.show()
