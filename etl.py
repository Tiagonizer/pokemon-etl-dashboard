import sqlite3
import requests
import pandas as pd

ULTIMO_ID = 1025

LIMITES_GERACAO = [
    (151, 1), (251, 2), (386, 3), (493, 4), (649, 5),
    (721, 6), (809, 7), (905, 8), (1025, 9),
]


def descobrir_geracao(id_pokemon):
    """Devolve a geração a que o pokémon pertence, pelo número da Pokédex."""
    for limite, geracao in LIMITES_GERACAO:
        if id_pokemon <= limite:
            return geracao


def extract(ultimo_id):
    """Busca os dados brutos de cada pokémon na PokéAPI."""
    dados_brutos = []

    with requests.Session() as sessao:
        for id in range(1, ultimo_id + 1):
            url = f"https://pokeapi.co/api/v2/pokemon/{id}"
            response = sessao.get(url, timeout=10)
            response.raise_for_status()
            dados_brutos.append(response.json())

            if id % 100 == 0:
                print(f"{id} de {ultimo_id} baixados...")

    return dados_brutos


def transform(dados_brutos):
    """Transforma o JSON bruto em uma tabela limpa."""
    lista_limpa = []

    for p in dados_brutos:
        tipos = [t['type']['name'] for t in p['types']]
        stats_dict = {s['stat']['name']: s['base_stat'] for s in p['stats']}

        lista_limpa.append({
            'id': p['id'],
            'nome': p['name'],
            'geracao': descobrir_geracao(p['id']),
            'tipo_1': tipos[0],
            'tipo_2': tipos[1] if len(tipos) > 1 else None,
            'hp': stats_dict['hp'],
            'attack': stats_dict['attack'],
            'defense': stats_dict['defense'],
            'sp_attack': stats_dict['special-attack'],
            'sp_defense': stats_dict['special-defense'],
            'speed': stats_dict['speed'],
            'altura_m': p['height'] / 10,
            'peso_kg': p['weight'] / 10,
            'experiencia_base': p['base_experience'],
            'imagem': p['sprites']['front_default'],
        })

    return pd.DataFrame(lista_limpa)


def load(df, nome_banco='pokemon.db'):
    """Salva a tabela no banco SQLite."""
    conexao = sqlite3.connect(nome_banco)
    df.to_sql('pokemons', conexao, if_exists='replace', index=False)
    conexao.close()


def main():
    dados_brutos = extract(ULTIMO_ID)
    df = transform(dados_brutos)
    load(df)
    print(f"{len(df)} pokémons salvos no banco.")


if __name__ == "__main__":
    main()