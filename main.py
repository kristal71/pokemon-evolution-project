import sqlite3
import db
from analytics import get_dataframes_from_db
from algorithm import demo
from graphs import get_plots


def main():
    db_path = 'pokemon_game.db'
    conn = sqlite3.connect(db_path)

    db.create_tables(conn)
    db.load_pokemon('data/pokemons.csv', db_path, conn)
    db.load_evolution('data/evolutions.csv', db_path, conn)

    get_dataframes_from_db(db_path)
    get_plots()
    demo(conn)


    conn.close()

if __name__ == '__main__':
    main()