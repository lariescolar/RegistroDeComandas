"""Funções auxiliares de leitura de dados digitados pelo usuário."""


def ler_int(mensagem: str) -> int:
    """Lê um número inteiro, repetindo a pergunta até receber um valor válido."""
    while True:
        try:
            return int(input(mensagem))
        except ValueError:
            print("Valor inválido. Digite um número inteiro.")


def ler_float(mensagem: str) -> float:
    """Lê um número decimal (aceita vírgula), repetindo até receber um valor válido."""
    while True:
        try:
            return float(input(mensagem).replace(",", "."))
        except ValueError:
            print("Valor inválido. Digite um número.")