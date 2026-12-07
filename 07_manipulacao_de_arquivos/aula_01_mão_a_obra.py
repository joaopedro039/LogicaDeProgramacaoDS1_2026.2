# TODO: Implemente a escrita dos 3 softwares no arquivo

nome_arquivo = "meus_softwares.txt"
with open(nome_arquivo, "a", encoding = "utf-8") as arquivo:

    for i in range(3):
        software = input(f"Digite o nome do software {i + 1}: ").strip()
        arquivo.write(software + "\n")
print(arquivo)