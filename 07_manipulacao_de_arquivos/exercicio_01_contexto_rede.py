"""
EXERCÍCIO 01: Gerenciador de Contexto e Log de Rede
Disciplina: Lógica de Programação com Python

ENUNCIADO:
Use `with open("acessos_laboratorio.txt", "w")` para criar e salvar
os horários de entrada e saída de 3 turmas no laboratório.
"""

# TODO: Desenvolva o algoritmo abaixo:

acessos_laboratorio = "acessos_laboratorio.txt"

with open(acessos_laboratorio, "w", encoding = "utf-8") as arquivo:
    for i in range(3):
        truma = input(f"Digite o nome da truma {i + 1}: ")
        entrada = input(f"Digite o horario de entrada da truma {i + 1}: ")
        saida = input(f"Digite o horario de saida da truma {i + 1}: ")
        arquivo.write(truma + "\n")
        arquivo.write(entrada + "\n")
        arquivo.write(saida + "\n")