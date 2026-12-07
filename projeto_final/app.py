import os
import streamlit as st

st.set_page_config(
    page_title="ibiapaba petshop", page_icon="🐾", layout="wide"
)

arq_clientes = "clientes.txt"
arq_pets = "pets.txt"
arq_agendamentos = "agendamentos.txt"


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

if "menu_atual" not in st.session_state:
  st.session_state.menu_atual = "Cadastro"

opcoes = [
    ("Cadastro", "Cadastro"),
    ("Agendamento", "Agendamento"),
    ("Produtos", "Produtos"),
    ("Relatório", "Relatório"),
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
  st.caption(
      "Selecione o pet, defina data e horário e escolha os serviços desejados."
  )
  st.divider()
  pets = carregar_pets()
  if not pets:
    st.info(
        "Cadastre pelo menos um pet na aba Cadastro antes de realizar um"
        " agendamento."
    )
  else:
    col1, col2 = st.columns(2, gap="large")
    precos_base = {"Banho": 40.0,"Tosa": 35.0,"Cuidados Complementares": 20.0,"Higiene bocal": 25.0,"Consultas de rotina": 80.0,"Vacinação": 60.0,}

    def calcular_valor_final(valor_base, porte_pet, servicos):
      if porte_pet == "Pequeno":
        calc = valor_base * 1.00
      elif porte_pet == "Médio":
        calc = valor_base * 1.30
      elif porte_pet == "Grande":
        calc = valor_base * 1.60
      else:
        calc = valor_base
      if "Banho" in servicos and "Tosa" in servicos:
        calc = calc * 0.90
      return calc

    with col1:
      with st.container(border=True):
        st.subheader("Pet e horário")
        pet = st.selectbox("Escolha o pet:", pets)
        data = st.date_input("Data do agendamento:")
        hora = st.time_input("Hora do agendamento:")
    with col2:
      with st.container(border=True):
        st.subheader("Serviços")
        servicos_e = st.multiselect(
            "Serviços estéticos:",
            ["Banho", "Tosa", "Cuidados Complementares", "Higiene bocal"],
        )
        servicos_v = st.multiselect(
            "Serviços veterinários:",
            ["Consultas de rotina", "Vacinação"],
        )
    servicos_escolhidos = servicos_e + servicos_v
    porte = pet.split("|")[-1].strip() if pet else ""
    valor_base_total = (
        sum(precos_base.get(s, 0.0) for s in servicos_escolhidos)
        if servicos_escolhidos
        else 0.0
    )
    valor = (
        calcular_valor_final(valor_base_total, porte, servicos_escolhidos)
        if servicos_escolhidos
        else 0.0
    )
    st.divider()
    with st.container(border=True):
      st.subheader("Resumo e confirmação")
      if servicos_escolhidos:
        st.write(f"**Porte identificado:** {porte or 'Não informado'}")
        st.write(f"**Serviços selecionados:** {', '.join(servicos_escolhidos)}")
        if "Banho" in servicos_escolhidos and "Tosa" in servicos_escolhidos:
          st.info("Combo Banho + Tosa: 10% de desconto aplicado!")
        st.success(
            f"Valor final: R$ {valor:.2f} — se deseja confirmar o"
            " agendamento, clique em Confirmar agendamento."
        )
      else:
        st.warning("Escolha pelo menos um serviço estético ou veterinário.")
      if st.button(
          "Confirmar agendamento", type="primary", key="btn_confirmar_agend"
      ):
        if not servicos_escolhidos:
          st.warning(
              "Escolha pelo menos um serviço estético ou veterinário antes de"
              " salvar."
          )
        else:
          with open(arq_agendamentos, "a", encoding="utf-8") as arquivo:
            arquivo.write(
                f"{pet} | Data: {data} | Hora: {hora} | "
                f"Serviços: {', '.join(servicos_escolhidos)} | "
                f"Valor: R$ {valor:.2f}\n"
            )
          st.success("Agendamento salvo com sucesso!")

elif menu == "Produtos":
  st.title("Venda de Produtos e Alimentos")

elif menu == "Relatório":
  st.title("Relatório Financeiro")