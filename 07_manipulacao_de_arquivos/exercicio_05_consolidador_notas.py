"""
EXERCÍCIO 05: Consolidador de Notas em Arquivo
Disciplina: Lógica de Programação com Python

ENUNCIADO:
Leia a nota final de 5 alunos, armazene em uma lista e, ao final,
salve cada nota em uma nova linha do arquivo `notas_finais_2026.txt`.
"""

# TODO: Desenvolva o algoritmo abaixo:

notas_finais = "notas_finais_2026.txt"
notas = []

for i in range(5):
    nota = float(input(f"Digite a nota do {i + 1}: "))
    notas.append(nota)
for i in (notas):
            print(i)

with open(notas_finais,"a",) as arquivo:
   for i in (notas):
       
       arquivo.write(i)