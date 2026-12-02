"""Load offline data. Entry IDs distinguish alternate forms of a species."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TYPE_DATA = json.loads((ROOT / 'data/type_effectiveness.json').read_text())
TYPES = TYPE_DATA['types']
MATRIX = TYPE_DATA['matrix']
STATS = ['HP', 'Attack', 'Defense', 'Sp. Atk', 'Sp. Def', 'Speed']


def load_pokemon():
    with (ROOT / 'data/pokemon.csv').open(encoding='utf-8-sig', newline='') as source:
        rows = list(csv.DictReader(source))
    for index, row in enumerate(rows):
        row['id'] = str(index)
        for key in ['#', 'Total', 'Generation'] + STATS:
            row[key] = int(row[key])
        row['Legendary'] = row['Legendary'].lower() == 'true'
        row['types'] = [row[k] for k in ['Type 1', 'Type 2'] if row[k]]
        row['bulk'] = row['Defense'] + row['Sp. Def']
        if not all(t in TYPES for t in row['types']):
            raise ValueError('Unknown type: ' + row['Name'])
        if row['Total'] != sum(row[k] for k in STATS):
            raise ValueError('Invalid stat total: ' + row['Name'])
    if len(rows) != 800:
        raise ValueError('Expected the documented 800-entry dataset.')
    return rows


ROWS = load_pokemon()
BY_ID = {r['id']: r for r in ROWS}
BY_NAME = {r['Name']: r['id'] for r in ROWS}
EXAMPLE_TEAM = [BY_NAME[n] for n in ['Charizard', 'Butterfree', 'Gyarados', 'Pikachu', 'Venusaur']] + [None]
