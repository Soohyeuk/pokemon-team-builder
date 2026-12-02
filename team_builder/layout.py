"""Page structure and reusable semantic HTML components."""
from dash import dcc, html
from .charts import CONFIG, COLORS, LABELS
from .data_loader import TYPES, EXAMPLE_TEAM


def field(label, control):
    return html.Div([html.Label(label, htmlFor=control.id), control], className='field')


def layout():
    return html.Main([
        dcc.Store(id='state', storage_type='local', data={'team': EXAMPLE_TEAM, 'slot': 5, 'preview': None}),
        html.Header([
            html.Div([html.Span('◉', className='brand-mark'), html.Span('POKÉMON EXPLORER', className='brand')]),
            html.Span('TEAM BUILDER / GEN 1–6 DATA', className='edition'),
        ]),
        html.Section([
            html.Div([html.P('INTERACTIVE TEAM EXPLORER', className='eyebrow'),
                      html.H1('Pokémon Team Builder'),
                      html.P('Explore shared weaknesses, compare candidates, and preview your next move.', className='lead')]),
            html.Div([html.Strong('800'), html.Span('entries to explore'), html.Small('18 attacking types · 6 team slots')], className='hero-stat'),
        ], className='hero'),
        html.Section([
            html.Div([html.Div([html.H2('Your team'), html.P('Select a slot to fill or replace. Changes stay in preview until you apply them.')]),
                      html.Div([html.Button('Load example', id='example'), html.Button('Clear team', id='clear-team', className='quiet')], className='actions')], className='section-head'),
            html.Div(id='team-slots', className='team-grid'),
            html.Div(id='message', role='status', **{'aria-live': 'polite'}, className='message'),
        ], className='team-section'),
        html.Section([
            html.Div([html.Div([html.P('READ THE TEAM', className='eyebrow'), html.H2('Defensive matchup map'),
                               html.P('Incoming attack types run across the columns. Click a cell to focus candidate exploration.')]),
                      html.Span(id='team-count', className='pill')], className='section-head'),
            html.Div([html.Span([html.I(style={'background': color}), LABELS[value] + (' immune' if value == 0 else '')]) for value, color in COLORS.items()], className='legend'),
            html.Div(dcc.Graph(id='team-map', config=CONFIG), className='map-scroll'),
            html.Div(id='team-summary', className='summary-scroll'),
            html.P('Summary counts are members, not damage multipliers. Resistance excludes immunity.', className='small-note'),
        ], className='panel map-panel'),
        html.Section([
            html.Div([html.P('FIND THE NEXT MEMBER', className='eyebrow'), html.H2('Explore candidates'),
                      html.P('Compare Speed with the sum of both defenses. This is a stat comparison, not a battle-performance score.')]),
            html.Div([
                field('Type (either)', dcc.Dropdown(id='filter-type', options=[{'label': t, 'value': t} for t in TYPES], placeholder='All types')),
                field('Generation', dcc.Dropdown(id='filter-generation', options=[{'label': f'Generation {g}', 'value': g} for g in range(1, 7)], placeholder='All generations')),
                field('Incoming attack focus', dcc.Dropdown(id='focus', options=[{'label': t, 'value': t} for t in TYPES], placeholder='Choose a type')),
                field('Minimum Speed', dcc.Input(id='min-speed', type='number', min=0, max=180, step=5, value=0, debounce=True)),
            ], className='filters'),
            html.Div([
                dcc.Checklist(id='include-legendary', options=[{'label': ' Include legendary entries', 'value': 'yes'}], value=['yes']),
                dcc.Checklist(id='safe-only', options=[{'label': ' Only resistance / immunity to focused type', 'value': 'yes'}], value=[]),
                html.Button('Reset filters', id='reset-filters', className='quiet'),
            ], className='filter-options'),
            html.Div([
                html.Div([
                    html.Div([html.Strong(id='candidate-count'), html.Span('Click a point to preview', className='small-note')], className='chart-heading'),
                    dcc.Graph(id='candidate-chart', config=CONFIG),
                    field('Find a candidate by name', dcc.Dropdown(id='candidate-picker', options=[], placeholder='Search the filtered candidates…')),
                    html.P('Already-selected team entries are excluded. Alternate forms are separate entries.', className='small-note'),
                ], className='panel candidate-panel'),
                html.Aside([
                    html.Div([html.P('TRY BEFORE YOU COMMIT', className='eyebrow'), html.H2('Candidate preview')]),
                    html.Div(id='preview-details'),
                    html.Div([html.Button('Apply change', id='apply', className='primary', disabled=True),
                              html.Button('Cancel preview', id='cancel')], className='actions preview-actions'),
                ], className='panel preview-panel'),
            ], className='explorer-grid'),
        ], className='explorer'),
        html.Section([
            html.Div([html.H2('Proposed team'), html.P('The starred row is the pending change. Your current team remains unchanged until you apply it.')]),
            html.Div(dcc.Graph(id='preview-map', config=CONFIG), className='map-scroll'),
        ], id='proposed-section', className='panel', style={'display': 'none'}),
        html.Details([
            html.Summary('How to read this tool · data and limitations'),
            html.Div([
                html.P('Start with the example team or clear all slots. Select a slot, then a point or name to preview. Compare the matchup changes before applying. Your team is saved in this browser.'),
                html.P('Matchups multiply the defending entry’s primary and secondary type factors. The modern type chart is applied consistently to all generations. Abilities, items, moves, weather, EVs, IVs, and battle rules are not modeled.'),
                html.P('Defense + Sp. Defense is a simple base-stat sum; it omits HP and is not a measure of effective durability. Alternate forms count separately. This is an exploratory visualization, not a competitive team validator.'),
                html.P(['Data: ', html.A('Alberto Barradas / Pokémon with stats', href='https://www.kaggle.com/datasets/abcsds/pokemon'),
                        ' (800 entries, generations 1–6). Type table: ', html.A('PokéAPI', href='https://github.com/PokeAPI/pokeapi/blob/master/data/v2/csv/type_efficacy.csv'), '. Bundled locally; no live API calls.']),
            ], className='guide-content'),
        ], className='guide'),
        html.Footer([html.Span('SOOHYEUK CHOI · INFORMATION VISUALIZATION'), html.Span('Linked matchup + stat views')]),
    ])
