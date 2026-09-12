import json

_ARQUIVO = "config.json"

_PADRAO = {
    "contraste": 255,
    "intervalo_beacon": 0.2,
    "intervalo_ble_spam": 0.1,
}

_config = None


def carregar():
    """Le config.json do flash uma unica vez (cache em memoria).
    Se o arquivo nao existir ou estiver corrompido, usa os padroes."""
    global _config
    if _config is not None:
        return _config
    try:
        with open(_ARQUIVO) as f:
            _config = json.load(f)
        for chave, valor in _PADRAO.items():
            _config.setdefault(chave, valor)
    except (OSError, ValueError):
        _config = dict(_PADRAO)
    return _config


def salvar():
    if _config is None:
        return
    try:
        with open(_ARQUIVO, "w") as f:
            json.dump(_config, f)
    except OSError:
        pass


def obter(chave):
    return carregar().get(chave, _PADRAO.get(chave))


def definir(chave, valor):
    carregar()[chave] = valor
    salvar()
