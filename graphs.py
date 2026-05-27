import matplotlib.pyplot as plt
import sqlite3
import os
import pandas as pd
from sql_requests import get_pokemon_count_by_type, get_pokemon_stats_by_generation, get_pokemon_attack_defense_by_type

def get_plots():
    """Создаёт папку report и строит все графики"""

    report_dir = 'report'
    os.makedirs(report_dir, exist_ok=True)

    print("\n" + "=" * 60)
    print("ПОСТРОЕНИЕ ГРАФИКОВ (ЗАДАНИЕ 5)")
    print("=" * 60)

    get_bar_plot(report_dir)
    get_subplots_2x2(report_dir)
    get_scatter_plot(report_dir)

    print(f"\n графики сохранены в папку '{report_dir}/'")


def get_bar_plot(report_dir: str):
    """Столбчатая диаграмма (количество покемонов по type1)"""

    conn = sqlite3.connect('pokemon_game.db')
    data = get_pokemon_count_by_type(conn)
    conn.close()

    types = [row[0] for row in data]
    counts = [row[1] for row in data]

    plt.figure(figsize=(10, 6))
    plt.bar(types, counts, color='#fe81ed', edgecolor='black')
    plt.title('Количество покемонов по type1')
    plt.tight_layout()
    plt.savefig(f'{report_dir}/bar_pokemon_by_type1.png')
    plt.close()
    print("bar_pokemon_by_type1.png - сохранён")


def get_subplots_2x2(report_dir: str):
    """Subplots (2,2) — распределение hp/attack/defense/generation по поколениям"""

    conn = sqlite3.connect('pokemon_game.db')
    data = get_pokemon_stats_by_generation(conn)
    conn.close()
    df = pd.DataFrame(data, columns=['generation', 'hp', 'attack', 'defense'])

    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    fig.suptitle('Статистика покемонов по поколениям', fontsize=14)
    generations = sorted(df['generation'].unique())

    hp_data = [df[df['generation'] == g]['hp'].dropna() for g in generations]
    axes[0, 0].boxplot(hp_data)
    axes[0, 0].set_title('HP')

    attack_data = [df[df['generation'] == g]['attack'].dropna() for g in generations]
    axes[0, 1].boxplot(attack_data)
    axes[0, 1].set_title('Attack')

    defense_data = [df[df['generation'] == g]['defense'].dropna() for g in generations]
    axes[1, 0].boxplot(defense_data)
    axes[1, 0].set_title('Defense')

    gen_counts = df['generation'].value_counts().sort_index()
    axes[1, 1].bar(gen_counts.index.astype(str), gen_counts.values, color='#fe81ed')
    axes[1, 1].set_title('Количество')

    plt.tight_layout()
    plt.savefig(f'{report_dir}/subplots_stats_by_generation.png')
    plt.close()
    print("subplots_stats_by_generation.png - сохранён")


def get_scatter_plot(report_dir: str):
    """Scatter (attack vs Defense с цветом по type1)"""

    conn = sqlite3.connect('pokemon_game.db')
    data = get_pokemon_attack_defense_by_type(conn)
    conn.close()

    df = pd.DataFrame(data, columns=['name', 'type1', 'attack', 'defense'])

    plt.figure(figsize=(8, 5))
    for type_name in df['type1'].unique():
        subset = df[df['type1'] == type_name]
        plt.scatter(subset['attack'], subset['defense'], alpha=0.5)

    plt.xlabel('Attack')
    plt.ylabel('Defense')
    plt.title('Attack vs Defense')
    plt.tight_layout()
    plt.savefig(f'{report_dir}/scatter_attack_vs_defense.png')
    plt.close()
    print("scatter_attack_vs_defense.png - сохранён")
