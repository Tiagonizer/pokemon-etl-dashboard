import sqlite3
import io
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Análise de Pokémon", layout="wide")

CORES_TIPOS = {
    'normal': '#A8A878', 'fire': '#F08030', 'water': '#6890F0',
    'electric': '#F8D030', 'grass': '#78C850', 'ice': '#98D8D8',
    'fighting': '#C03028', 'poison': '#A040A0', 'ground': '#E0C068',
    'flying': '#A890F0', 'psychic': '#F85888', 'bug': '#A8B820',
    'rock': '#B8A038', 'ghost': '#705898', 'dragon': '#7038F8',
    'dark': '#705848', 'steel': '#B8B8D0', 'fairy': '#EE99AC'
}

STATS = ['hp', 'attack', 'defense', 'sp_attack', 'sp_defense', 'speed']
ROTULOS = {'hp': 'HP', 'attack': 'Atq', 'defense': 'Def',
           'sp_attack': 'SpA', 'sp_defense': 'SpD', 'speed': 'Vel'}

@st.cache_data
def carregar_dados():
    conexao = sqlite3.connect('pokemon.db')
    df = pd.read_sql('SELECT * FROM pokemons', conexao)
    conexao.close()
    return df


def grafico_tipos(df):
    contagem = df.groupby(['geracao', 'tipo_1']).size().unstack(fill_value=0)
    cores = [CORES_TIPOS[tipo] for tipo in contagem.columns]

    fig, ax = plt.subplots(figsize=(14, 5))
    contagem.plot(kind='bar', ax=ax, color=cores)
    ax.set_xlabel('Geração')
    ax.set_ylabel('Quantidade de pokémon')
    ax.tick_params(axis='x', rotation=0)
    ax.legend(title='Tipo', bbox_to_anchor=(1.01, 1), loc='upper left')
    return fig


def grafico_top5(df, stat):
    top5 = df.nlargest(5, stat)

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(top5['nome'], top5[stat], color='crimson')
    ax.invert_yaxis()
    ax.set_xlabel(stat)
    return fig


def grafico_medias(df):
    medias = df.groupby('geracao')[STATS].mean()

    fig, ax = plt.subplots(figsize=(10, 4))
    medias.plot(kind='bar', ax=ax)
    ax.set_xlabel('Geração')
    ax.set_ylabel('Valor médio')
    ax.tick_params(axis='x', rotation=0)
    return fig


def descrever_tipos(p):
    tipos = [p['tipo_1']]
    if pd.notna(p['tipo_2']):
        tipos.append(p['tipo_2'])
    return " / ".join(tipos)


def grafico_radar(p1, p2):
    angulos = np.linspace(0, 2 * np.pi, len(STATS), endpoint=False).tolist()
    angulos += angulos[:1]  # repete o primeiro para fechar o polígono

    fig, ax = plt.subplots(figsize=(4.5, 4.5), subplot_kw={'polar': True})

    for p, cor in [(p1, 'crimson'), (p2, 'steelblue')]:
        valores = [p[s] for s in STATS]
        valores += valores[:1]
        ax.plot(angulos, valores, color=cor, linewidth=2, label=p['nome'].capitalize())
        ax.fill(angulos, valores, color=cor, alpha=0.25)

    ax.set_xticks(angulos[:-1])
    ax.set_xticklabels([ROTULOS[s] for s in STATS])
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.08), ncol=2, frameon=False)
    return fig


df = carregar_dados()

st.title("Análise de Pokémon - Todas as Gerações")

# ---------- Barra lateral: filtros ----------
st.sidebar.header("Filtros")

busca = st.sidebar.text_input("Buscar por nome")

todas_geracoes = sorted(df['geracao'].unique())
geracoes = st.sidebar.multiselect("Geração", todas_geracoes, default=todas_geracoes)

tipos = st.sidebar.multiselect("Tipo", sorted(CORES_TIPOS.keys()))

st.sidebar.header("Tabela")
altura_tabela = st.sidebar.slider("Altura da tabela (px)", 300, 1500, 800, step=50)
tamanho_imagem = st.sidebar.slider("Tamanho das imagens (px)", 35, 100, 60, step=5)

# ---------- Peneiras ----------
df_filtrado = df[df['geracao'].isin(geracoes)]

if busca:
    df_filtrado = df_filtrado[df_filtrado['nome'].str.contains(busca, case=False, regex=False)]

if tipos:
    df_filtrado = df_filtrado[
        df_filtrado['tipo_1'].isin(tipos) | df_filtrado['tipo_2'].isin(tipos)
    ]

# ---------- Abas ----------
aba_explorar, aba_graficos, aba_comparar = st.tabs(["Explorar", "Gráficos", "Comparar"])

with aba_explorar:
    st.write(f"{len(df_filtrado)} pokémons encontrados")

    config_colunas = {
        "imagem": st.column_config.ImageColumn("Img", width=tamanho_imagem),
        "id": st.column_config.NumberColumn("#", width=40),
        "nome": st.column_config.TextColumn("Nome", width=100),
        "geracao": st.column_config.NumberColumn("Ger.", width=45, help="Geração"),
        "tipo_1": st.column_config.TextColumn("Tipo 1", width=70),
        "tipo_2": st.column_config.TextColumn("Tipo 2", width=70),
        "hp": st.column_config.NumberColumn("HP", width=46),
        "attack": st.column_config.NumberColumn("Atq", width=46, help="Ataque"),
        "defense": st.column_config.NumberColumn("Def", width=46, help="Defesa"),
        "sp_attack": st.column_config.NumberColumn("SpA", width=46, help="Ataque especial"),
        "sp_defense": st.column_config.NumberColumn("SpD", width=46, help="Defesa especial"),
        "speed": st.column_config.NumberColumn("Vel", width=46, help="Velocidade"),
        "altura_m": st.column_config.NumberColumn("Alt", width=48, help="Altura em metros"),
        "peso_kg": st.column_config.NumberColumn("Peso", width=52, help="Peso em kg"),
    }

    st.dataframe(
        df_filtrado,
        width="stretch",
        height=altura_tabela,
        row_height=tamanho_imagem,
        column_config=config_colunas,
        column_order=['imagem', 'id', 'nome', 'geracao', 'tipo_1', 'tipo_2'] + STATS + ['altura_m', 'peso_kg'],
        hide_index=True,
    )

with aba_graficos:
    if df_filtrado.empty:
        st.warning("Nenhum pokémon com esses filtros.")
    else:
        st.subheader("Tipos mais comuns por geração")
        fig = grafico_tipos(df_filtrado)
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Top 5 por stat")
        stat = st.selectbox("Escolha o stat:", STATS)
        fig = grafico_top5(df_filtrado, stat)
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Média de stats por geração")
        fig = grafico_medias(df_filtrado)
        st.pyplot(fig)
        plt.close(fig)

with aba_comparar:
    nomes = sorted(df['nome'])
    col_a, col_b, col_radar = st.columns([2, 2, 3])

    escolhidos = []
    for coluna, rotulo, padrao in [
        (col_a, "Primeiro pokémon", "pikachu"),
        (col_b, "Segundo pokémon", "charizard"),
    ]:
        with coluna:
            nome = st.selectbox(rotulo, nomes, index=nomes.index(padrao))
            p = df[df['nome'] == nome].iloc[0]
            escolhidos.append(p)

            col_img, col_txt = st.columns([1, 2])
            with col_img:
                if pd.notna(p['imagem']):
                    st.image(p['imagem'], width=100)
            with col_txt:
                st.subheader(p['nome'].capitalize())
                st.write(descrever_tipos(p))

            tabela = p[STATS].astype(int).rename(index=ROTULOS).to_frame(name='valor')
            st.dataframe(tabela)

    p1, p2 = escolhidos

    with col_radar:
        fig = grafico_radar(p1, p2)
        buffer = io.BytesIO()
        fig.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
        plt.close(fig)
        st.image(buffer, width=440)