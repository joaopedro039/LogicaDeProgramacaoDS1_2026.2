import os
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="ibiapaba petshop", page_icon="🐾", layout="wide"
)

arq_clientes = "clientes.txt"
arq_pets = "pets.txt"
arq_produtos = "produtos.txt"


def carregar_clientes():
  if not os.path.exists(arq_clientes):
    return []
  else:
    with open(arq_clientes, "r", encoding="utf-8") as arquivo:
      return [linha.strip() for linha in arquivo if linha.strip()]

def carregar_pets():
  if not os.path.exists(arq_pets):
    return []
  else:
    with open(arq_pets, "r", encoding="utf-8") as arquivo:
      return [linha.strip() for linha in arquivo if linha.strip()]

colunas = ["codigo", "nome", "preco", "quantidade"]

def carregar_produtos():
  if not os.path.exists(arq_produtos):
    produtos_vazios = pd.DataFrame(columns=colunas)
    produtos_vazios.to_csv(arq_produtos, index=False)
    return produtos_vazios

  try:
    produtos = pd.read_csv(arq_produtos)
  except pd.errors.EmptyDataError:
    produtos = pd.DataFrame(columns=colunas)

  # Atualiza nomes antigos do CSV sem apagar os produtos já cadastrados.
  produtos = produtos.rename(columns={
      "código": "codigo",
      "preço": "preco",
      "código:": "codigo",
      "preço:": "preco",
      "nome:": "nome",
      "quantidade:": "quantidade",
  })

  for coluna in colunas:
    if coluna not in produtos.columns:
      produtos[coluna] = pd.Series(dtype="object")

  return produtos[colunas]

def salvar_produtos(produtos):
  produtos.to_csv(arq_produtos, index=False)


if "menu_atual" not in st.session_state:
  st.session_state.menu_atual = "Cadastro"

opcoes = [
    ("Cadastro", "Cadastro"),
    ("Agendamento", "Agendamento"),
    ("Relatório", "Relatório"),
    ("Estoque","Estoque")
]

with st.sidebar:
  st.title("ibiapaba petshop")

  for rotulo, chave in opcoes:
    ativa = st.session_state.menu_atual == chave
    if st.button(
        rotulo,
        key=f"nav_{chave}",
        use_container_width=True,
        type="primary" if ativa else "secondary",
    ):
      st.session_state.menu_atual = chave
      st.rerun()

menu = st.session_state.menu_atual

if menu == "Cadastro":
  st.title("Cadastro de Clientes e Pets")
  st.caption("Cadastre primeiro o cliente e, em seguida, vincule o pet a ele.")
  st.divider()

  col1, col2 = st.columns(2, gap="large")

  with col1:
    with st.container(border=True):
      st.subheader("Dados do cliente")
      nome_h = st.text_input("Nome do cliente:")
      tel = st.text_input("Telefone:")
      if st.button("Salvar cliente", type="primary", key="btn_cliente"):
        if nome_h.strip() and tel.strip():
          with open(arq_clientes, "a", encoding="utf-8") as arquivo:
            arquivo.write(f"{nome_h.strip()} | {tel.strip()}\n")
          st.success("Cliente salvo com sucesso!")
          st.rerun()
        else:
          st.warning("Preencha nome e telefone.")

  with col2:
    with st.container(border=True):
      st.subheader("Dados do pet")
      clientes = carregar_clientes()
      if not clientes:
        st.info("Cadastre pelo menos um cliente antes de cadastrar um pet.")
      else:
        dono = st.selectbox("Dono do pet", clientes)
        nome_p = st.text_input("Nome do pet:")
        cat = st.selectbox("Espécie", ["Cão", "Gato"])
        port = st.selectbox("Porte", ["Pequeno", "Médio", "Grande"])
        if st.button("Salvar pet", type="primary", key="btn_pet"):
          if nome_p.strip():
            with open(arq_pets, "a", encoding="utf-8") as arquivo:
              arquivo.write(
                  f"Dono: {dono} | Pet: {nome_p.strip()} | {cat} | {port}\n"
              )
            st.success("Pet salvo com sucesso!")
          else:
            st.warning("Digite o nome do pet.")

elif menu == "Agendamento":
  st.title("Agendamento de Serviços")
  pets = carregar_pets()
  if not pets:
    st.info("Cadastre pelo menos um pet antes de agendar.")
  else:
    pet = st.selectbox("Escolha o pet", pets)
    data = st.date_input("Digite a data do agendamento:")
    hora = st.time_input("Digite a hora do agendamento:")
    serviços_e = st.multiselect(
        "Escolha os serviços estéticos",
        ["Banho", "Tosa", "Cuidados Complementares", "Higiene bucal"],
    )
    serviços_v = st.multiselect(
        "Escolha os serviços veterinários",
        ["Consultas de rotina", "Vacinação"],
    )
    if st.button("Salvar", key="btn_serviços"):
      if not serviços_e and not serviços_v:
        st.warning("Escolha pelo menos um serviço estético ou veterinário.")
      else:
        st.success(f"Agendamento preparado para {pet} em {data} às {hora}.")

elif menu == "Estoque":
  aba_cadastro, aba_vendas = st.tabs(["produtos","compras"])

  with aba_cadastro:

    produtos = carregar_produtos()

    st.subheader("Cadastra produtos")

    with st.form("Infromações do produto"):
      codigo = st.text_input("Coloque o código do produto:")
      nome = st.text_input("Coloque o nome do produto:")
      preco= st.number_input("preço (R$):", min_value= 0.01, step=0.50)
      quantidade = st.number_input("quantidade inicial:", min_value= 1, step=1 )

      if st.form_submit_button("Adicionar produto"):
        codigo = codigo.strip()
        nome = nome.strip()
        if codigo == "" or nome == "":
          st.warning("cadastre o nome e código do produto")
        elif codigo in produtos["codigo"].astype(str).values:
          st.warning("Esse código já está cadastrado")
        else:
          novo_produto = {
              "codigo": codigo,
              "nome": nome,
              "preco": preco,
              "quantidade": int(quantidade),
          }
          produtos.loc[len(produtos)] = novo_produto
          salvar_produtos(produtos)
          st.success("Produto cadastrado.")

    st.subheader("Produtos cadastrados")
    st.dataframe(carregar_produtos(), hide_index=True)


elif menu == "Relatório":
  st.title("Relatório Financeiro")
