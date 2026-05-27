import sqlite3
from sql_requests import get_pokemon_name, get_evolutions, get_base_form_of, get_pokemon_without_child, get_pokemon_without_parents


def evolution_chain(conn, start_id):
    """Возвращает полную цепочку эволюций, начинающихся с start_id"""

    def dfs(current_id, visited):
        """Рекурсивно обходит дерево эволюций"""

        if current_id in visited:
            return {'name': get_pokemon_name(conn, current_id), 'children': []}

        visited.add(current_id)
        name = get_pokemon_name(conn, current_id)

        if name is None:
            return {'name': 'Unknown', 'children': []}

        evolution_ids = get_evolutions(conn, current_id)
        children = []
        for evo_id in evolution_ids:
            child_tree = dfs(evo_id, visited.copy())
            children.append(child_tree)

        return {
            'name': name,
            'children': children
        }

    return dfs(start_id, set())


def print_tree(tree, level=0):
    """Выводит дерево эволюций"""

    indent = "  " * level
    if level == 0:
        print(tree['name'])
    else:
        print(indent + "-> " + tree['name'])

    for child in tree['children']:
        print_tree(child, level + 1)


def demo(conn):
    """Демонстрация алгоритма"""

    print("=" * 60)
    print("ДЕРЕВО ЭВОЛЮЦИЙ ЗАДАНИЕ 6")
    print("=" * 60)

    print("\n1. Эволюции Bulbasaur (id=1):")
    tree = evolution_chain(conn, 1)
    print_tree(tree)

    print("\n2. Базовая форма Venusaur (id=3):")
    base = get_base_form_of(conn, 3)
    if base:
        print(f"    {base['name']} (id: {base['pokemon_id']})")

    print("\n3. Конечные формы:".format(len(get_pokemon_without_child(conn))))
    finals = get_pokemon_without_child(conn)
    for f in finals[:5]:
        print(f"   * {f[1]} (ID: {f[0]})")


    print("\n4. Базовые формы:".format(len(get_pokemon_without_parents(conn))))
    parents = get_pokemon_without_parents(conn)
    for p in parents[:5]:
        print(f"   * {p[1]} (ID: {p[0]})")
