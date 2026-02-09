import streamlit as st
import pandas as pd
import requests

st.set_page_config(page_title="Casamento Caio & Dheiniffer", layout="centered")

# --- Configurações ---
# Já coloquei sua URL correta aqui:
API_URL = "https://script.google.com/macros/s/AKfycbxX2KTzpDG2XTBpnBT5OzysfVexh9-WvPGGLOsEdKzEqgWA2ADa2TyUIzCXGfBXlC3_/exec"

CHAVE_PIX = "caioewald2000@gmail.com"
NOME_NOIVOS = "Caio & Dheiniffer"

# --- Funções de Conexão ---
def get_data():
    try:
        response = requests.get(API_URL)
        data = response.json()
        df_presentes = pd.DataFrame(data['presentes'])
        # Garante que as colunas numéricas sejam números mesmo
        if not df_presentes.empty:
            df_presentes['id'] = pd.to_numeric(df_presentes['id'])
            df_presentes['valor'] = pd.to_numeric(df_presentes['valor'])
        
        return df_presentes
    except Exception as e:
        st.error(f"Erro ao conectar na planilha: {e}")
        return pd.DataFrame()

def enviar_presenca(nome, qtd, lista_nomes):
    payload = {
        "action": "confirmar_presenca",
        "nome_titular": nome,
        "qtd_pessoas": qtd,
        "lista_nomes": lista_nomes
    }
    requests.post(API_URL, json=payload)

def reservar_presente(id_item, nome_padrinho):
    payload = {
        "action": "reservar_presente",
        "id": int(id_item),
        "padrinho_nome": nome_padrinho
    }
    response = requests.post(API_URL, json=payload)
    return response.json()

# --- Interface ---
st.title(f"Casamento de {NOME_NOIVOS} 💍")
st.write("Confirme sua presença e nos ajude a construir nosso sonho!")
st.markdown("---")

# Carrega dados
df_presentes = get_data()

# 1. CONFIRMAÇÃO
with st.expander("📝 Confirmar Presença (Clique aqui)", expanded=True):
    st.warning("⚠️ O convite é pessoal. Confirme apenas as pessoas do convite.")
    with st.form("form_presenca"):
        nome_titular = st.text_input("Seu Nome Completo (Titular)")
        qtd = st.number_input("Quantas pessoas?", min_value=1, value=1, step=1)
        
        st.write("📋 **Nome dos acompanhantes:**")
        nomes_acompanhantes = []
        for i in range(int(qtd)):
            n = st.text_input(f"Nome da {i+1}ª pessoa:", key=f"nome_{i}")
            nomes_acompanhantes.append(n)
            
        if st.form_submit_button("✅ Confirmar"):
            if nome_titular and all(nomes_acompanhantes):
                lista_string = ", ".join(nomes_acompanhantes)
                enviar_presenca(nome_titular, qtd, lista_string)
                st.success(f"Confirmado! Lista enviada: {lista_string}")
                # Recarrega a página para limpar os campos
                st.rerun() 
            else:
                st.error("Preencha todos os nomes.")

st.divider()

# 2. LISTA DE PRESENTES
st.header("🎁 Lista de Presentes")

if not df_presentes.empty:
    # Filtra Disponíveis
    if 'status' in df_presentes.columns:
        itens_disponiveis = df_presentes[df_presentes['status'] == 'Disponível']
    else:
        itens_disponiveis = pd.DataFrame()

    if not itens_disponiveis.empty:
        opcoes = itens_disponiveis.apply(lambda x: f"{x['item']} | R$ {x['valor']}", axis=1)
        escolha = st.selectbox("Selecione um presente:", options=opcoes)
        
        # Pega ID do item
        index_escolhido = opcoes[opcoes == escolha].index[0]
        item_obj = itens_disponiveis.loc[index_escolhido]
        
        st.metric("Valor", f"R$ {item_obj['valor']}")
        nome_padrinho = st.text_input("Seu nome (para o cartão):")
        
        if st.button("🎁 Presentear Agora"):
            if nome_padrinho:
                # Chama a API para reservar
                resultado = reservar_presente(item_obj['id'], nome_padrinho)
                
                if resultado['status'] == 'sucesso':
                    st.balloons()
                    st.success(f"Obrigado, {nome_padrinho}! Item '{item_obj['item']}' reservado.")
                    st.markdown(f"""
                    <div style="background-color:#f0f2f6;padding:15px;border-radius:10px;">
                        <h3>💸 PIX: {CHAVE_PIX}</h3>
                        <p>Valor: <b>R$ {item_obj['valor']}</b></p>
                    </div>
                    """, unsafe_allow_html=True)
                    # Aguarda um pouco e recarrega para atualizar a lista
                    st.rerun()
                else:
                    st.error(f"Erro: {resultado['msg']}")
            else:
                st.warning("Preencha seu nome.")
    else:
        st.success("Lista zerada! Obrigado a todos.")
else:
    # Se a lista vier vazia por erro de conexão ou planilha vazia
    st.info("Carregando lista de presentes...")
