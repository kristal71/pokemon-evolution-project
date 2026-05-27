import sqlite3
import pandas as pd


def get_dataframes_from_db(db_path: str):
    """Загрузка данных и вызов аналитических функций"""

    conn = sqlite3.connect(db_path)
    df_pokemon = pd.read_sql_query('SELECT * FROM pokemon', conn)
    df_evolutions = pd.read_sql_query('SELECT * FROM evolution', conn)

    print("=" * 60)
    print("АНАЛИЗ ДАННЫХ ПОКЕМОНОВ (ЗАДАНИЕ 4)")
    print("=" * 60)
    print(f"\nЗагружено покемонов: {len(df_pokemon)}")
    print(f"Загружено эволюций: {len(df_evolutions)}\n")

    get_generation_distribution(df_pokemon)
    get_avg_hp_attack_by_type(df_pokemon)
    get_pokemon_with_two_types(df_pokemon)
    get_pokemon_merge_with_evolutions(df_pokemon, df_evolutions)
    get_pokemon_by_generations(df_pokemon)
    add_total_power_column(df_pokemon)


    conn.close()
    return df_pokemon, df_evolutions



def get_generation_distribution(df_pokemon):
    """Распределение по generation"""

    result = df_pokemon['generation'].value_counts().sort_index()
    print("1. Распределение покемонов по поколениям:")
    print(result)

    return result


def get_avg_hp_attack_by_type(df_pokemon):
    """Средние hp и attack по type1"""

    result = df_pokemon.groupby('type1').agg({
        'hp': 'mean',
        'attack': 'mean'
    }).round(1).sort_values('attack', ascending=False)

    print("2. Средние HP и Attack по типам покемонов:")
    print(result)

    return result


def get_pokemon_with_two_types(df_pokemon):
    """Покемоны с двумя типами """

    df_pokemon['type2'] = df_pokemon['type2'].fillna('(none)')
    two_types = df_pokemon[df_pokemon['type2'] != '(none)']
    result = two_types[['pokemon_id', 'name', 'type1', 'type2']]

    print("3. Покемоны с двумя типами:")
    print(result.head(5))
    print(f"Всего: {len(result)} покемонов")

    return result


def get_pokemon_merge_with_evolutions(df_pokemon, df_evolutions):
    """Таблица покемонов и количество их эволюций"""

    evo_count = df_evolutions.groupby('from_pokemon_id').size().reset_index(name='evolves_to_count')

    result = df_pokemon.merge(evo_count, left_on='pokemon_id', right_on='from_pokemon_id', how='left')
    result['evolves_to_count'] = result['evolves_to_count'].fillna(0).astype(int)

    print("4. Покемоны и количество их эволюций:")
    print(result[result['evolves_to_count'] > 0][['name', 'type1', 'evolves_to_count']].head(5))

    return result


def get_pokemon_by_generations(df_pokemon, generations=[1, 2]):
    """Покемоны из интересующих поколений (1,2) - по умолчанию"""

    result = df_pokemon[df_pokemon['generation'].isin(generations)]
    print(f"5. Покемоны из {generations} поколений:")
    print(result[['name', 'type1', 'generation']].head(5))
    print(f"Всего: {len(result)} покемонов\n")

    return result


def add_total_power_column(df_pokemon):
    """Добавление вычисляемого столбца total_power (hp + attack + defense)"""

    copy = df_pokemon.copy()
    copy['total_power'] = copy['hp'] + copy['attack'] + copy['defense']
    print("6. Покемоны с total_power (hp + attack + defence):")
    print(copy[['name', 'hp', 'attack', 'defense', 'total_power']].head(5))

    return copy
