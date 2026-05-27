def get_pokemon_count_by_type(conn):
    """Возвращает количество покемонов по каждому типу"""

    cursor = conn.cursor()
    cursor.execute('''
        SELECT type1, COUNT(*) as count 
        FROM pokemon 
        GROUP BY type1 
        ORDER BY count DESC
    ''')
    return cursor.fetchall()

def get_pokemon_stats_by_generation(conn):
    """Возвращает hp, attack, defense, generation"""

    cursor = conn.cursor()
    cursor.execute('''
        SELECT generation, hp, attack, defense 
        FROM pokemon
    ''')
    return cursor.fetchall()


def get_pokemon_attack_defense_by_type(conn):
    """Возвращает name, type1, attack, defense"""

    cursor = conn.cursor()
    cursor.execute('''
        SELECT name, type1, attack, defense 
        FROM pokemon 
        WHERE attack IS NOT NULL AND defense IS NOT NULL
    ''')
    return cursor.fetchall()


def get_pokemon_name(conn, pokemon_id):
    """Возвращает имя покемона по id"""

    cursor = conn.cursor()
    cursor.execute('SELECT name FROM pokemon WHERE pokemon_id = ?', (pokemon_id,))
    result = cursor.fetchone()
    return result[0] if result else None


def get_evolutions(conn, pokemon_id):
    """Возвращает список покемонов, в которые может эволюционировать данный"""

    cursor = conn.cursor()
    cursor.execute('SELECT to_pokemon_id FROM evolution WHERE from_pokemon_id = ?', (pokemon_id,))
    return [row[0] for row in cursor.fetchall()]


def get_pre_evolution(conn, pokemon_id):
    """Возвращает предка покемона"""

    cursor = conn.cursor()
    cursor.execute('SELECT from_pokemon_id FROM evolution WHERE to_pokemon_id = ?', (pokemon_id,))
    result = cursor.fetchone()
    return result[0] if result else None


def get_base_form_of(conn, pokemon_id):
    """Возвращает базовую форму покемона"""

    current_id = pokemon_id
    visited = set()

    while True:
        if current_id in visited:
            break
        visited.add(current_id)
        parent_id = get_pre_evolution(conn, current_id)
        if parent_id is None:
            break
        current_id = parent_id

    cursor = conn.cursor()
    cursor.execute('SELECT pokemon_id, name, type1, type2, generation FROM pokemon WHERE pokemon_id = ?', (current_id,))
    result = cursor.fetchone()

    if result:
        return {
            'pokemon_id': result[0],
            'name': result[1],
            'type1': result[2],
            'type2': result[3],
            'generation': result[4]
        }
    return None


def get_avg_hp_attack_by_type(conn, min_avg_hp = 0, min_avg_attack = 0):
    """Средние hp и attack по каждому типу с возможностью выбрать сильных"""

    cursor = conn.cursor()
    cursor.execute('''
        SELECT type1, COUNT(*) as count,
            ROUND(AVG(hp)) as avg_hp,
            ROUND(AVG(attack)) as avg_attack
        FROM pokemon
        GROUP BY type1
        HAVING AVG(hp) > ? AND AVG(attack) > ?
        ORDER BY avg_hp + avg_attack DESC
        ''', (min_avg_hp, min_avg_attack))
    return cursor.fetchall()


def get_top_attack(conn, cnt_top):
    """Топ покемонов по силе атаки"""

    cursor = conn.cursor()
    cursor.execute('''
        SELECT name, type1, type2, hp, attack, defense FROM pokemon
        ORDER BY attack DESC
        LIMIT ?
    ''', (int(cnt_top),))
    return cursor.fetchall()

def get_pokemon_without_child(conn):
    """Покемоны без потомков"""
    cursor = conn.cursor()
    cursor.execute('''
    SELECT p.pokemon_id, p.name, p.type1, p.type2, p.hp, p.attack, p.defense, p.generation
    FROM pokemon p
    LEFT JOIN evolution e ON p.pokemon_id = e.from_pokemon_id
    WHERE e.evolution_id IS NULL
    ORDER BY p.pokemon_id
    ''')
    return cursor.fetchall()


def get_pokemon_without_parents(conn):
    """Покемоны без предков"""
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.pokemon_id, p.name, p.type1, p.type2, p.hp, p.attack, p.defense, p.generation
        FROM pokemon p
        LEFT JOIN evolution e ON p.pokemon_id = e.to_pokemon_id
        WHERE e.evolution_id IS NULL
        ORDER BY p.pokemon_id
    ''')
    return cursor.fetchall()


def get_pokemon_in_evolutions(conn):
    """Покемоны, которые участвуют в эволюциях"""

    cursor = conn.cursor()
    cursor.execute('''
        SELECT DISTINCT p.pokemon_id, p.name, p.type1, p.hp, p.attack, p.defense
        FROM pokemon p
        INNER JOIN evolution e ON p.pokemon_id = e.from_pokemon_id 
           OR p.pokemon_id = e.to_pokemon_id
        ORDER BY p.pokemon_id
    ''')
    return cursor.fetchall()



