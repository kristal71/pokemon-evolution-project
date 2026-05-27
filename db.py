import sqlite3
import csv

def create_tables(conn) -> None:
    """Создание таблиц и индексов"""

    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS pokemon")
    cursor.execute("DROP TABLE IF EXISTS evolutions")


    cursor.execute('''
       CREATE TABLE IF NOT EXISTS pokemon(
           pokemon_id INTEGER PRIMARY KEY,
           name TEXT NOT NULL,
           type1 TEXT NOT NULL,
           type2 TEXT,
           hp INTEGER,
           attack INTEGER,
           defense INTEGER,
           generation INTEGER
       )''')

    cursor.execute('CREATE INDEX IF NOT EXISTS idx_pokemon_type1 ON pokemon(type1)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_pokemon_hp ON pokemon(hp)')


    cursor.execute('''
       CREATE TABLE IF NOT EXISTS evolution(
           evolution_id INTEGER PRIMARY KEY AUTOINCREMENT,
           from_pokemon_id INTEGER NOT NULL,
           to_pokemon_id INTEGER NOT NULL,
           trigger TEXT NOT NULL,
           level_required INTEGER,
           FOREIGN KEY (from_pokemon_id) REFERENCES pokemon(pokemon_id) ON DELETE CASCADE,
           FOREIGN KEY (to_pokemon_id) REFERENCES pokemon(pokemon_id) ON DELETE CASCADE
       )''')

    cursor.execute('CREATE INDEX IF NOT EXISTS idx_evolution_trigger ON evolution(trigger)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_evolution_from ON evolution(from_pokemon_id)')

    conn.commit()

def load_pokemon(path, db_path, conn) -> None:
    """Загружает покемонов в базу данных."""

    cursor = conn.cursor()
    cursor.execute('''DELETE FROM pokemon''')

    try:
        with open(path, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = []

            str_num = 1
            for r in reader:
                try:
                    pokemon_id = safe_int(r['pokemon_id'])
                    name = safe_str(r['name'])

                    if pokemon_id is None or name == 'unknown':
                        print(f"Строка {str_num} из pokemons пропущена в связи с критической неисправностью данных")
                        continue

                    hp = safe_int(r['hp'])
                    attack = safe_int(r['attack'])
                    defense = safe_int(r['defense'])
                    generation = safe_int(r['generation'])
                    type1 = safe_str(r['type1'])
                    type2 = r['type2'] if r['type2'] else None

                    rows.append((
                        pokemon_id, name, type1, type2,
                        hp, attack, defense, generation
                    ))

                except Exception as e:
                    print(f"Ошибка pokemons в строке {str_num}: {e}")
                    continue

                str_num +=1

            try:
                cursor.executemany('''
                        INSERT INTO pokemon
                        (pokemon_id, name, type1, type2, hp, attack, defense, generation)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', rows)
                conn.commit()
            except sqlite3.IntegrityError as e:
                print(f"Ошибка в pokemon, проблемные записи не будут записаны: {e}")
                conn.rollback()
                cursor.executemany('''
                            INSERT OR IGNORE INTO pokemon
                            (pokemon_id, name, type1, type2, hp, attack, defense, generation)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                            ''', rows)
                conn.commit()

    except FileNotFoundError:
        print(f"Файл {path} не найден. Покемоны не загружены.")
        return

def load_evolution(path, db_path, conn) -> None:
    """Загружает эволюции в базу данных."""

    cursor = conn.cursor()
    cursor.execute('''DELETE FROM evolution''')

    try:
        with open(path, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = []

            str_num = 1
            for r in reader:
                try:
                    from_id = safe_int(r['from_pokemon_id'])
                    to_id = safe_int(r['to_pokemon_id'])
                    trigger = safe_str(r['trigger'])
                    level = safe_int(r['level_required'])

                    if from_id is None or to_id is None:
                        print(f"Строка {str_num} файла evolutions пропущена (некоректные id)")
                        continue

                    rows.append((from_id, to_id, trigger, level))

                except Exception as e:
                    print(f"Ошибка evolutions в строке {str_num}: {e}")
                    continue

                str_num += 1

        try:
            cursor.executemany('''
            INSERT INTO evolution
            (from_pokemon_id, to_pokemon_id, trigger, level_required)
            VALUES (?, ?, ?, ?)
            ''', rows)
            conn.commit()

        except sqlite3.IntegrityError as e:
            print(f"Ошибка evolution, проблемные записи не будут записаны : {e}")
            conn.rollback()
            cursor.executemany('''
                    INSERT OR IGNORE INTO evolution
                    (from_pokemon_id, to_pokemon_id, trigger, level_required)
                    VALUES (?, ?, ?, ?)
                    ''', rows)

            conn.commit()

    except FileNotFoundError:
        print(f"Файл {path} не найден. Эволюции не загружены.")
        conn.close()
        return


def safe_int(value, default=None):
    """Преобразует значение в int без выброса ошибок"""

    if value is None or str(value).strip() == '':
        return default
    try:
        return int(value) if int(value) > 0 else default
    except (ValueError, TypeError):
        return default

def safe_str(value, default: str = 'unknown') -> str:
    """Преобразует значение в str правильно"""

    if value is None or str(value).strip() == '':
        return default
    return str(value).strip()

