"""A conta de um valor da ficha: uma lista de (motivo, quanto soma ou tira)."""


def total(conta: list) -> int:
    return sum(valor for _, valor in conta)


def aplicar_ajustes(conta: list, ajustes: list[dict]) -> None:
    """'definir' troca o valor calculado; os 'somar' entram por cima."""
    for ajuste in ajustes:
        if ajuste["operacao"] == "definir":
            conta.append((f"{ajuste['motivo']} (define {ajuste['valor']})", ajuste["valor"] - total(conta)))
    conta += [(ajuste["motivo"], ajuste["valor"] * ajuste["vezes"]) for ajuste in ajustes if ajuste["operacao"] == "somar"]


def sem_acumular(partes: list[tuple]) -> list[tuple]:
    """Bônus da mesma fonte não se somam: fica o maior bônus e a pior penalidade.

    partes: (de onde veio, motivo, valor). O que veio do mesmo lugar é somado antes de comparar.
    """
    escolhidas = []
    for sinal in (1, -1):
        por_dono = {}
        for dono, motivo, valor in partes:
            if valor * sinal > 0:
                por_dono.setdefault(dono, []).append((motivo, valor))
        if por_dono:
            escolhidas += max(por_dono.values(), key=lambda conta: total(conta) * sinal)
    return escolhidas


def numero(valor: float) -> str:
    """1.0 vira '1', 0.5 vira '0,5' e -5 vira '–5'."""
    return f"{valor:g}".replace(".", ",").replace("-", "–")


def texto_da_conta(conta: list) -> str:
    """'116 = 86 de Combatente + 10 de Calejado'. Motivos repetidos entram juntos."""
    juntos = {}
    for motivo, valor in conta:
        juntos[motivo] = juntos.get(motivo, 0) + valor
    partes = [(f"{'–' if valor < 0 else '+'} " if i else "–" * (valor < 0)) + f"{numero(abs(valor))} de {motivo}"
              for i, (motivo, valor) in enumerate((m, v) for m, v in juntos.items() if v)]
    return numero(total(conta)) + (f" = {' '.join(partes)}" if len(partes) > 1 else "")
