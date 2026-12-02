"""Validate every browser-provided state before applying a team mutation."""
from .data_loader import BY_ID, EXAMPLE_TEAM


def normalize(team):
    if not isinstance(team, list):
        return list(EXAMPLE_TEAM)
    result, seen = [], set()
    for entry in (team + [None] * 6)[:6]:
        if isinstance(entry, str) and entry in BY_ID and entry not in seen:
            result.append(entry)
            seen.add(entry)
        else:
            result.append(None)
    return result


def propose(team, slot, candidate):
    team = normalize(team)
    if not isinstance(slot, int) or isinstance(slot, bool) or not 0 <= slot < 6:
        raise ValueError('Choose a team slot first.')
    if candidate not in BY_ID:
        raise ValueError('Choose a candidate first.')
    if candidate == team[slot]:
        raise ValueError('This Pokémon already occupies the selected slot.')
    if candidate in team:
        raise ValueError('This entry is already on your team. Choose another candidate.')
    proposed = list(team)
    proposed[slot] = candidate
    return proposed


def candidates(team, type_name='', generation='', legendary=True, speed=0, attack='', safe=False):
    from .data_loader import ROWS
    from .matchups import multiplier
    team = normalize(team)
    return [r for r in ROWS if r['id'] not in team
            and (not type_name or type_name in r['types'])
            and (not generation or r['Generation'] == int(generation))
            and (legendary or not r['Legendary']) and r['Speed'] >= (speed or 0)
            and (not safe or not attack or multiplier(r, attack) < 1)]
