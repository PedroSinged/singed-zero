import time


class Botao:
    """Botao com deteccao de borda (debounced) e leitura bruta.

    pressionado() dispara no maximo uma vez por toque, sem bloquear o loop.
    segurando() da o estado bruto do pino, usado nos loops de scan/spam que
    precisam continuar desenhando a tela enquanto o botao nao e solto.
    """

    def __init__(self, pino, debounce_ms=200):
        self._pino = pino
        self._debounce_ms = debounce_ms
        self._ultimo_estado = 1
        self._ultima_borda = 0

    def pressionado(self):
        estado = self._pino.value()
        agora = time.ticks_ms()
        borda = estado == 0 and self._ultimo_estado == 1
        self._ultimo_estado = estado
        if borda and time.ticks_diff(agora, self._ultima_borda) > self._debounce_ms:
            self._ultima_borda = agora
            return True
        return False

    def segurando(self):
        return self._pino.value() == 0

    def aguardar_solto(self):
        """Bloqueia ate soltar o botao. Evita que o mesmo toque que abriu
        uma tela de spam/scan seja lido de novo como comando de parar."""
        while self._pino.value() == 0:
            time.sleep(0.05)
        time.sleep(0.2)


class Botoes:
    """Agrupa os 3 botoes fisicos do dispositivo."""

    def __init__(self, pino_cima, pino_baixo, pino_select):
        self.cima = Botao(pino_cima)
        self.baixo = Botao(pino_baixo)
        self.select = Botao(pino_select)
