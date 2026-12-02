"""Pure matchup calculations; no abilities, items, STAB, or move effects."""
from .data_loader import BY_ID, MATRIX, TYPES


def multiplier(pokemon, attacking_type):
    value = 1
    for defending_type in pokemon['types']:
        value *= MATRIX[attacking_type][defending_type]
    return value


def summarize(team):
    result = {}
    for attack in TYPES:
        values = [multiplier(BY_ID[entry], attack) for entry in team if entry is not None]
        result[attack] = {
            'weak': sum(v > 1 for v in values),
            'resist': sum(0 < v < 1 for v in values),
            'immune': sum(v == 0 for v in values),
            'neutral': sum(v == 1 for v in values),
        }
    return result


def compare(before, after):
    old, new = summarize(before), summarize(after)
    return {t: {k: new[t][k] - old[t][k] for k in old[t]} for t in TYPES}
