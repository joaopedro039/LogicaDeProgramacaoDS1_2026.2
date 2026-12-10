import os
from datetime import datetime

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Ibiapaba Petshop", layout="wide")

arq_clientes = "clientes.txt"
arq_pets = "pets.txt"
ARQUIVO_PRODUTOS = "petshop_produtos.csv"
ARQUIVO_VENDAS = "petshop_vendas.csv"
ARQUIVO_AGENDAMENTOS = "petshop_agendamentos.csv"


def carregar_linhas(caminho):
    if not os.path.exists(caminho):
        return []
    with open(caminho, "r", encoding="utf-8") as arquivo:
        return [linha.strip() for linha in arquivo if linha.strip()]


def carregar_csv(caminho):
  if not os.path.exists(caminho) or os.path.getsize(caminho) == 0:
    return []
  try:
    df = pd.read_csv(caminho)
    if df.empty:
      return []
    return df.to_dict(orient="records")
  except pd.errors.EmptyDataError:
    return []


def salvar_csv(caminho, lista):
    pd.DataFrame(lista).to_csv(caminho, index=False)


if "produtos" not in st.session_state:
    st.session_state.produtos = carregar_csv(ARQUIVO_PRODUTOS)
if "vendas" not in st.session_state:
    st.session_state.vendas = carregar_csv(ARQUIVO_VENDAS)
if "agendamentos" not in st.session_state:
    st.session_state.agendamentos = carregar_csv(ARQUIVO_AGENDAMENTOS)


def calcular_total(preco, quantidade, percentual_desconto=0):
    subtotal = preco * quantidade
    desconto = subtotal * percentual_desconto
    total = subtotal - desconto
    return subtotal, desconto, total

def procurar(nome):
    for p in st.session_state.produtos:
        if p["nome"].strip().lower() == nome.strip().lower():
            return p
    return None

def avisar(msg):
    st.session_state.aviso = msg

def mostraraviso():
    if "aviso" in st.session_state:
        st.success(st.session_state.pop("aviso"))


PRECOS_SERVICOS = {
    "Banho": 40.0,
    "Tosa": 35.0,
    "Cuidados Complementares": 20.0,
    "Higiene bocal": 25.0,
    "Consultas de rotina": 80.0,
    "Vacinação": 60.0,
}

st.sidebar.title("🐾 Ibiapaba Petshop")
pagina = st.sidebar.radio(
    "Navegação",
    ["Cadastro", "Agendamento", "Estoque", "Produtos", "Relatório"],
)

if pagina == "Cadastro":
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
                else:
                    st.warning("Preencha nome e telefone.")
    with col2:
        with st.container(border=True):
            st.subheader("Dados do pet")
            clientes = carregar_linhas(arq_clientes)
            if not clientes:
                st.info("Cadastre pelo menos um cliente antes de cadastrar um pet.")
            else:
                dono = st.selectbox("Dono do pet", clientes)
                nome_p = st.text_input("Nome do pet:")
                esp = st.selectbox("Espécie", ["Cão", "Gato"])
                port = st.selectbox("Porte", ["Pequeno", "Médio", "Grande"])
                if st.button("Salvar pet", type="primary", key="btn_pet"):
                    if nome_p.strip():
                        with open(arq_pets, "a", encoding="utf-8") as arquivo:
                            arquivo.write(
                                f"{dono} dono do pet: {nome_p.strip()} | {esp} | {port}\n"
                            )
                        st.success("pet salvo")
                    else:
                        st.warning("digite o nome do pet")

elif pagina == "Agendamento":
    st.title("Agendamento de Serviços")
    st.caption(
        "Selecione o pet, defina data e horário e escolha os serviços desejados."
    )
    st.divider()
    pets = carregar_linhas(arq_pets)
    if not pets:
        st.info(
            "Cadastre pelo menos um pet na aba Cadastro antes de realizar um"
            " agendamento."
        )
    else:
        col1, col2 = st.columns(2, gap="large")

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
            sum(PRECOS_SERVICOS.get(s, 0.0) for s in servicos_escolhidos)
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
                st.write(
                    f"**Serviços selecionados:** {', '.join(servicos_escolhidos)}"
                )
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
                        "Escolha pelo menos um serviço estético ou veterinário"
                        " antes de salvar."
                    )
                else:
                    st.session_state.agendamentos.append({
                        "pet": pet,
                        "data": str(data),
                        "hora": hora.strftime("%H:%M"),
                        "servicos": ", ".join(servicos_escolhidos),
                        "total": round(valor, 2),
                    })
                    salvar_csv(ARQUIVO_AGENDAMENTOS, st.session_state.agendamentos)
                    st.success("Agendamento salvo com sucesso!")
    if st.session_state.agendamentos:
        st.subheader("Agendamentos")
        st.dataframe(st.session_state.agendamentos, use_container_width=True)

elif pagina == "Estoque":
    st.title("Cadastro de Estoque")

    aba_novo, aba_reposicao = st.tabs(["novo produto", "repor/editar"])

    with aba_novo:
        nome = st.text_input("nome do produto")
        categoria = st.selectbox("Categoria", ["Alimento", "Higiene", "Brinquedos"])
        preco = st.number_input("preço")
        estoque = st.number_input("quantidade em estoque")

        if st.button("salvar produto"):
            if nome.strip() == "":
                st.error("nome vazio")
            elif preco <= 0:
                st.error("preço vazio")
            elif procurar(nome):
                st.error("esse produto já existe.")
            else:
                novo_produto = {
                    "nome": nome.strip(),
                    "categoria": categoria,
                    "preco": float(preco),
                    "estoque": int(estoque),
                }
                st.session_state.produtos.append(novo_produto)
                salvar_csv(ARQUIVO_PRODUTOS, st.session_state.produtos)
                avisar(f"produto '{nome.strip()}' cadastrado")
                st.rerun()
    with aba_reposicao:
        if not st.session_state.produtos:
            st.info("sem produtos cadastrados")
        else:
            nomes = [p["nome"] for p in st.session_state.produtos]
            escolha = st.selectbox("produto", nomes, key="sel_repor")
            p = procurar(escolha)

            st.write(f"Estoque atual: {p['estoque']}")
            qtd_add = st.number_input("quantidade a adicionar", key="qtd_add")
            novo_preco = st.number_input("Preço (R$)", value=float(p["preco"]), key=f"preco_{escolha}")

            if st.button("atualizar produto", key="btn_repor"):
                p["estoque"] += int(qtd_add)
                p["preco"] = float(novo_preco)
                salvar_csv(ARQUIVO_PRODUTOS, st.session_state.produtos)
                avisar(f"'{escolha}' atualizado. Estoque: {p['estoque']}")
                st.rerun()
            


    st.subheader("produtos em estoque")
    if len(st.session_state.produtos) > 0:
        st.dataframe(st.session_state.produtos, use_container_width=True)
    else:
        st.info("nenhum produto cadastrado")

elif pagina == "Produtos":
    st.title("venda de produtos e alimentos")
    if "carrinho_produtos" not in st.session_state:
        st.session_state.carrinho_produtos = []
    if len(st.session_state.produtos) == 0:
        st.warning("cadastre pelo menos um produto no Estoque antes de vender.")
    else:
        col1, col2 = st.columns(2, gap="large")
        with col1:
            with st.container(border=True):
                st.subheader("Adicionar item à venda")
                nomes_produtos = [p["nome"] for p in st.session_state.produtos]
                escolha = st.selectbox("selecione o produto", nomes_produtos)
                qtd = st.number_input("quantidade", min_value=1, step=1)
                produto_sel = None
                for p in st.session_state.produtos:
                    if p["nome"] == escolha:
                        produto_sel = p
                        break
                if produto_sel is not None:
                    st.write(f"Preço unitário: R$ {produto_sel['preco']:.2f}")
                    st.write(f"Estoque disponível: **{produto_sel['estoque']}** unidades")
                    if st.button("Adicionar ao carrinho", key="btn_add_carrinho"):
                        qtd_no_carrinho = sum(
                            item["quantidade"]
                            for item in st.session_state.carrinho_produtos
                            if item["produto"] == produto_sel["nome"]
                        )
                        if qtd_no_carrinho + int(qtd) > int(produto_sel["estoque"]):
                            st.error("estoque insuficiente para essa quantidade.")
                        else:
                            item_existente = None
                            for item in st.session_state.carrinho_produtos:
                                if item["produto"] == produto_sel["nome"]:
                                    item_existente = item
                                    break
                            _, _, subtotal_item = calcular_total(produto_sel["preco"], int(qtd))
                            if item_existente is not None:
                                item_existente["quantidade"] += int(qtd)
                                _, _, item_existente["subtotal"] = calcular_total(
                                    produto_sel["preco"], item_existente["quantidade"]
                                )
                                item_existente["subtotal"] = round(item_existente["subtotal"], 2)
                            else:
                                st.session_state.carrinho_produtos.append({
                                    "produto": produto_sel["nome"],
                                    "preco_unit": float(produto_sel["preco"]),
                                    "quantidade": int(qtd),
                                    "subtotal": round(subtotal_item, 2),
                                })
                            st.rerun()
        with col2:
            with st.container(border=True):
                st.subheader("Itens da venda atual")
                if not st.session_state.carrinho_produtos:
                    st.info("Nenhum item adicionado à venda ainda.")
                else:
                    st.dataframe(st.session_state.carrinho_produtos, use_container_width=True)
                    total_venda = sum(item["subtotal"] for item in st.session_state.carrinho_produtos)
                    st.write(f"**Total da venda: R$ {total_venda:.2f}**")
                    c_conf, c_limp = st.columns(2)
                    with c_conf:
                        if st.button("Confirmar venda", type="primary", key="btn_conf_venda"):
                            estoque_ok = True
                            for item in st.session_state.carrinho_produtos:
                                prod_ref = next(
                                    (p for p in st.session_state.produtos if p["nome"] == item["produto"]),
                                    None,
                                )
                                if prod_ref is None or item["quantidade"] > int(prod_ref["estoque"]):
                                    st.error(f"Estoque insuficiente para '{item['produto']}'.")
                                    estoque_ok = False
                                    break
                            if estoque_ok:
                                for item in st.session_state.carrinho_produtos:
                                    for p in st.session_state.produtos:
                                        if p["nome"] == item["produto"]:
                                            p["estoque"] = int(p["estoque"]) - int(item["quantidade"])
                                            break
                                    st.session_state.vendas.append({
                                        "produto": item["produto"],
                                        "quantidade": int(item["quantidade"]),
                                        "total": round(float(item["subtotal"]), 2),
                                    })
                                salvar_csv(ARQUIVO_PRODUTOS, st.session_state.produtos)
                                salvar_csv(ARQUIVO_VENDAS, st.session_state.vendas)
                                st.session_state.carrinho_produtos = []
                                st.success(f"Venda concluída! Total: R$ {total_venda:.2f}")
                                st.rerun()
                    with c_limp:
                        if st.button("Limpar itens", key="btn_limpar_carrinho"):
                            st.session_state.carrinho_produtos = []
                            st.rerun()

elif pagina == "Relatório":
    st.title("relatório")
    st.divider()

    vendas = st.session_state.vendas
    agendamentos = st.session_state.agendamentos

    fat_produtos = sum(v["total"] for v in vendas)
    fat_servicos = sum(a["total"] for a in agendamentos)
    fat_total = fat_produtos + fat_servicos

    col1, col2, col3 = st.columns(3)
    col1.metric("faturamento total", f"R$ {fat_total:.2f}")
    col2.metric("vendas de produtos", len(vendas))
    col3.metric("agendamentos", len(agendamentos))

    st.divider()
    st.subheader("faturamento por categoria")
    col1, col2 = st.columns(2)
    col1.metric("produtos", f"R$ {fat_produtos:.2f}")
    col2.metric("serviços", f"R$ {fat_servicos:.2f}")

    baixo = [p["nome"] for p in st.session_state.produtos if p["estoque"] <= 5]
    if baixo:
        st.warning("estoque baixo: " + ", ".join(baixo))

    st.divider()
    st.subheader("histórico de vendas")
    if vendas:
        st.dataframe(vendas, use_container_width=True)
    else:
        st.info("sem vendas")

    st.divider()
    st.subheader("histórico de agendamentos")
    if agendamentos:
        st.dataframe(agendamentos, use_container_width=True)
    else:
        st.info("nenhum agendamento registrado")