"""
EXERCÍCIO 03: Adição ao Final de Arquivo (Append)
Disciplina: Lógica de Programação com Python

ENUNCIADO:
Abra o arquivo `despesas_viagem.txt` no modo 'a' e anexe uma nova linha
de despesa sem apagar o histórico anterior.
"""

# TODO: Desenvolva o algoritmo abaixo:

acessos_laboratorio = "acessos_laboratorio.txt"

with open(acessos_laboratorio, "a", encoding = "utf-8") as arquivo:
    for i in range(3):
        arquivo.write("\n")