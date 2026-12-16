"""A single reducer owns team state; figure rendering never mutates the team."""
from dash import Input, Output, State, ALL, ctx, html, no_update
from .data_loader import BY_ID, EXAMPLE_TEAM, TYPES
from .matchups import summarize, compare
from .team_state import normalize, propose, candidates
from .charts import heatmap, scatter


def clean_state(state):
    state = state if isinstance(state, dict) else {}
    slot = state.get('slot', 5)
    if not isinstance(slot, int) or not 0 <= slot < 6:
        slot = 5
    preview = state.get('preview')
    if not isinstance(preview, str) or preview not in BY_ID:
        preview = None
    return {'team': normalize(state.get('team')), 'slot': slot, 'preview': preview}


def summary_table(team, proposed=None):
    counts = summarize(team)
    after = summarize(proposed) if proposed is not None else counts

    def count(t, key):
        old, new = counts[t][key], after[t][key]
        return str(old) if old == new else f'{old} → {new}'

    return html.Table([
        html.Thead(html.Tr([html.Th('Members')] + [html.Th(t) for t in TYPES])),
        html.Tbody([html.Tr([html.Th(label)] + [html.Td(count(t, key), className='count-alert' if key == 'weak' and counts[t][key] >= 3 else '') for t in TYPES])
                    for key, label in [('weak', 'Weak >1×'), ('resist', 'Resists <1×'), ('immune', 'Immune 0×')]]),
    ], className='summary-table')


def team_cards(team, slot):
    cards = []
    for i, entry in enumerate(team):
        row = BY_ID.get(entry)
        cards.append(html.Div([
            html.Button([
                html.Span(f'SLOT {i+1}' + (' · SELECTED' if slot == i else ''), className='slot-label'),
                html.Strong(row['Name'] if row else 'Open slot'),
                html.Span(' / '.join(row['types']) if row else 'Select to add a Pokémon', className='slot-types'),
                html.Small(f'SPD {row["Speed"]}   DEF {row["Defense"]}   SP.DEF {row["Sp. Def"]}' if row else '', className='slot-stats'),
            ], id={'kind': 'slot', 'index': i}, n_clicks=0, className='slot-main', **{'aria-pressed': str(slot == i).lower()}),
            html.Button('Remove', id={'kind': 'remove', 'index': i}, n_clicks=0, className='remove', disabled=entry is None,
                        **{'aria-label': f'Remove {row["Name"]}' if row else f'Empty slot {i+1}'}),
        ], className='team-card' + (' active' if i == slot else '') + (' empty' if row is None else '')))
    return cards


def preview_details(team, slot, candidate):
    old = BY_ID.get(team[slot])
    target = f'Replace {old["Name"]} in slot {slot+1}' if old else f'Fill open slot {slot+1}'
    if not candidate:
        return [html.Div(target, className='target-label'), html.Div([
            html.P(f'Select a candidate to preview changes to slot {slot+1}.')], className='empty-preview')], True, 'Apply change'
    try:
        proposed = propose(team, slot, candidate)
    except ValueError as error:
        return [html.P(str(error), role='status')], True, 'Apply change'
    row = BY_ID[candidate]
    delta, before, after = compare(team, proposed), summarize(team), summarize(proposed)
    changes = [t for t in TYPES if any(delta[t][key] for key in ['weak', 'resist', 'immune'])]
    stats = html.Table([
        html.Thead(html.Tr([html.Th('Base stat'), html.Th('Current'), html.Th('Candidate'), html.Th('Change')])),
        html.Tbody([html.Tr([html.Th(k), html.Td(old[k] if old else '—'), html.Td(row[k]), html.Td(f'{row[k]-old[k]:+d}' if old else '—')])
                    for k in ['HP', 'Speed', 'Defense', 'Sp. Def']]),
    ], className='comparison-table')
    change_table = html.Table([
        html.Thead(html.Tr([html.Th('Attack type'), html.Th('Weak members'), html.Th('Resistant members'), html.Th('Immune members')])),
        html.Tbody([html.Tr([html.Th(t)] + [html.Td(f'{before[t][key]} → {after[t][key]}', className=('improved' if (delta[t][key] < 0 if key == 'weak' else delta[t][key] > 0) else 'worsened') if delta[t][key] else '') for key in ['weak', 'resist', 'immune']]) for t in changes]),
    ], className='comparison-table')
    return [html.Div(target, className='target-label'), html.H3(row['Name'], className='candidate-name'),
            html.P(' / '.join(row['types']) + f' · Generation {row["Generation"]}', className='candidate-meta'),
            stats, html.A('Compare both heatmaps', href='#matchups', className='compare-link'), html.H4('How this changes your team'), html.P('Before → After: number of team members, not damage multipliers.', className='small-note'), html.P('Weak: takes extra damage. Resistant: takes reduced damage. Immune: takes no damage.', className='small-note'),
            change_table if changes else html.P('No type-matchup changes. Compare the base-stat tradeoffs.'),
            html.P('Adding a member changes counts because the team is larger.' if old is None else 'Only changed attack types are listed.', className='small-note')], False, 'Replace member' if old else 'Add to team'


def register(app):
    @app.callback(Output('focus', 'value'), Output('filter-type', 'value'), Output('filter-generation', 'value'),
                  Output('min-speed', 'value'), Output('include-legendary', 'value'), Output('safe-only', 'value'),
                  Input('team-map', 'clickData'), Input('preview-map', 'clickData'), Input('reset-filters', 'n_clicks'), prevent_initial_call=True)
    def focus_type(click, preview_click, reset):
        if ctx.triggered_id == 'preview-map':
            click = preview_click
        if ctx.triggered_id == 'reset-filters':
            return None, None, None, 0, ['yes'], []
        if click and click.get('points') and click['points'][0].get('x') in TYPES:
            return click['points'][0]['x'], no_update, no_update, no_update, no_update, no_update
        return (no_update,) * 6

    @app.callback(Output('state', 'data'), Output('candidate-picker', 'value'), Output('message', 'children'),
                  Input({'kind': 'slot', 'index': ALL}, 'n_clicks'), Input({'kind': 'remove', 'index': ALL}, 'n_clicks'),
                  Input('candidate-chart', 'clickData'), Input('candidate-picker', 'value'),
                  Input('apply', 'n_clicks'), Input('cancel', 'n_clicks'), Input('example', 'n_clicks'), Input('clear-team', 'n_clicks'),
                  Input('filter-type', 'value'), Input('filter-generation', 'value'), Input('include-legendary', 'value'),
                  Input('min-speed', 'value'), Input('focus', 'value'), Input('safe-only', 'value'),
                  State('state', 'data'), prevent_initial_call=True)
    def reduce_state(slots, removes, click, chosen, apply, cancel, example, clear, type_name, generation, legends, speed, focus, safe, raw):
        state = clean_state(raw)
        event = ctx.triggered_id
        team, slot = state['team'], state['slot']
        message, picker = '', no_update
        if isinstance(event, dict):
            clicked = slots if event['kind'] == 'slot' else removes
            if not any(clicked or []):
                return no_update, no_update, no_update
            slot = event['index']
            state['slot'], state['preview'], picker = slot, None, None
            if event['kind'] == 'remove':
                team[slot] = None
                message = f'Slot {slot+1} is now empty.'
        elif event == 'example':
            state = {'team': list(EXAMPLE_TEAM), 'slot': 5, 'preview': None}
            picker, message = None, 'Example loaded. Three members share a Rock weakness. Explore a replacement or fill slot 6.'
        elif event == 'clear-team':
            state = {'team': [None] * 6, 'slot': 0, 'preview': None}
            picker, message = None, 'Team cleared. Select a candidate to fill slot 1.'
        elif event == 'cancel':
            state['preview'], picker, message = None, None, 'Preview discarded. Your team is unchanged.'
        elif event == 'apply':
            try:
                state['team'] = propose(team, slot, state['preview'])
                message = f'{BY_ID[state["preview"]]["Name"]} saved in slot {slot+1}.'
                state['preview'], picker = None, None
                if None in state['team']:
                    state['slot'] = state['team'].index(None)
            except ValueError as error:
                message = str(error)
        elif event in ['candidate-picker', 'candidate-chart']:
            candidate = chosen
            if event == 'candidate-chart':
                candidate = click['points'][0]['customdata'][0] if click and click.get('points') else None
            eligible = {r['id'] for r in candidates(team, type_name, generation, 'yes' in (legends or []), speed, focus, bool(safe))}
            if candidate in eligible:
                state['preview'], picker = candidate, candidate
                message = 'Preview only — apply the change to save it to your team.'
            elif candidate is None:
                state['preview'] = None
            else:
                return no_update, no_update, no_update
        else:
            eligible = {r['id'] for r in candidates(team, type_name, generation, 'yes' in (legends or []), speed, focus, bool(safe))}
            if state['preview'] not in eligible:
                if state['preview']:
                    message = 'Preview cleared because the candidate is outside the current filters.'
                state['preview'], picker = None, None
        return state, picker, message

    @app.callback(Output('team-slots', 'children'), Output('team-map', 'figure'), Output('team-summary', 'children'),
                  Output('team-count', 'children'), Output('candidate-chart', 'figure'), Output('candidate-count', 'children'),
                  Output('candidate-picker', 'options'), Output('preview-details', 'children'), Output('apply', 'disabled'),
                  Output('apply', 'children'), Output('preview-map', 'figure'), Output('preview-wrap', 'className'),
                  Output('proposed-section', 'className'), Output('comparison-note', 'children'),
                  Input('state', 'data'), Input('filter-type', 'value'), Input('filter-generation', 'value'),
                  Input('include-legendary', 'value'), Input('min-speed', 'value'), Input('focus', 'value'), Input('safe-only', 'value'))
    def render(raw, type_name, generation, legends, speed, focus, safe):
        state = clean_state(raw)
        team, slot, candidate = state['team'], state['slot'], state['preview']
        rows = candidates(team, type_name, generation, 'yes' in (legends or []), speed, focus, bool(safe))
        if candidate not in {r['id'] for r in rows}:
            candidate = None
        details, disabled, label = preview_details(team, slot, candidate)
        proposed = propose(team, slot, candidate) if candidate and not disabled else team
        marked = None if disabled else slot
        note = ('Select a candidate below to preview the team.' if disabled else
                f'Slot {slot+1} ★ · {BY_ID[candidate]["Name"]} · Outlined cells show changed matchups.')
        return (team_cards(team, slot), heatmap(team, focus, marked, proposed),
                summary_table(team, None if disabled else proposed), f'{sum(x is not None for x in team)} / 6 members',
                scatter(rows, focus, candidate), f'{len(rows)} candidate' + ('' if len(rows) == 1 else 's'),
                [{'label': r['Name'] + ' · ' + ' / '.join(r['types']), 'value': r['id']} for r in sorted(rows, key=lambda r: r['Name'])],
                details, disabled, label, heatmap(proposed, focus, marked, team),
                'collapsed-map' if disabled else 'expanded-map', 'inactive' if disabled else 'active', note)
