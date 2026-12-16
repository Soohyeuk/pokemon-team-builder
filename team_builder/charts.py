"""Plotly views with explicit text labels and consistent comparison scales."""
import plotly.graph_objects as go
from .data_loader import BY_ID, TYPES
from .matchups import multiplier, summarize

CONFIG = {'displaylogo': False, 'responsive': True, 'modeBarButtonsToRemove': ['lasso2d', 'select2d']}
COLORS = {0: '#d8c7ed', .25: '#95d0ce', .5: '#c6e6e0', 1: '#edf0f4', 2: '#f4c68a', 4: '#e79777'}
LABELS = {0: '0×', .25: '¼×', .5: '½×', 1: '1×', 2: '2×', 4: '4×'}


def base(fig, height):
    fig.update_layout(height=height, font={'family': 'Arial, sans-serif', 'size': 13, 'color': '#42564a'},
                      paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      margin={'l': 30, 'r': 25, 't': 12, 'b': 40}, hoverlabel={'font_size': 14})
    return fig


def heatmap(team, focus='', preview_slot=None, comparison=None):
    members = [(i, BY_ID.get(entry)) for i, entry in enumerate(team)
               if entry is not None or i == preview_slot]
    if not members:
        fig = base(go.Figure(), 230)
        fig.add_annotation(text='Your team is empty. Choose a candidate to get started.', x=.5, y=.5, xref='paper', yref='paper', showarrow=False)
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)
        return fig
    levels = list(COLORS)
    scale = []
    for index, level in enumerate(levels):
        scale.extend([[index / 6, COLORS[level]], [(index + 1) / 6, COLORS[level]]])
    values = [[multiplier(r, t) if r else None for t in TYPES] for _, r in members]
    fig = go.Figure(go.Heatmap(
        x=TYPES, y=[f'{i + 1}. {r["Name"] if r else "Open slot"}' + (' ★' if i == preview_slot else '') for i, r in members],
        z=[[levels.index(v) if v is not None else None for v in row] for row in values], zmin=-.5, zmax=5.5,
        text=[[LABELS.get(v, "") for v in row] for row in values], texttemplate='%{text}', textfont={'size': 12, 'color': '#182925'},
        colorscale=scale, showscale=False, xgap=3, ygap=3,
        hovertemplate='%{y}<br>Incoming %{x}: %{text}<extra></extra>'))
    base(fig, 64 + 30 * len(members))
    fig.update_layout(margin={'l': 190, 'r': 8, 't': 57, 'b': 5})
    fig.update_xaxes(side='top', tickangle=-35, automargin=False, fixedrange=True, tickfont={'size': 12})
    fig.update_yaxes(autorange='reversed', fixedrange=True, automargin=False)
    if preview_slot is not None and comparison is not None:
        # Use displayed row position even when earlier team slots are empty.
        y = next(j for j, (i, _) in enumerate(members) if i == preview_slot)
        other = BY_ID.get(comparison[preview_slot])
        for x, attack in enumerate(TYPES):
            previous = multiplier(other, attack) if other else None
            if values[y][x] != previous:
                fig.add_shape(type='rect', x0=x-.47, x1=x+.47, y0=y-.45, y1=y+.45,
                              line=dict(color='#223e30', width=1.7), layer='above')
    if focus:
        index = TYPES.index(focus)
        fig.add_vrect(x0=index-.48, x1=index+.48, line_width=2, line_color='#306248', fillcolor='rgba(0,0,0,0)')
    return fig


def scatter(rows, focus='', selected=None):
    fig = go.Figure()
    if focus:
        groups = [('Immune · 0×', '#76549b', 'diamond', lambda v: v == 0),
                  ('Resists · <1×', '#197b79', 'square', lambda v: 0 < v < 1),
                  ('Neutral · 1×', '#64748b', 'circle', lambda v: v == 1),
                  ('Weak · >1×', '#bb5933', 'x', lambda v: v > 1)]
    else:
        groups = [('Candidates', '#43845a', 'circle', lambda v: True)]
    for name, color, symbol, accepts in groups:
        subset = [r for r in rows if accepts(multiplier(r, focus) if focus else 1)]
        fig.add_trace(go.Scatter(x=[r['Speed'] for r in subset], y=[r['bulk'] for r in subset], mode='markers', name=name,
            customdata=[[r['id'], r['Name'], ' / '.join(r['types']), r['HP'], r['Defense'], r['Sp. Def'], LABELS[multiplier(r, focus)] if focus else '—'] for r in subset],
            marker={'size': [15 if r['id'] == selected else 9 for r in subset], 'symbol': symbol, 'color': color, 'opacity': .8,
                    'line': {'width': [3 if r['id'] == selected else .6 for r in subset], 'color': '#182925'}},
            hovertemplate='<b>%{customdata[1]}</b><br>%{customdata[2]}<br>Speed %{x} · Defense sum %{y}<br>HP %{customdata[3]} · Def %{customdata[4]} · Sp. Def %{customdata[5]}<br>Focused matchup %{customdata[6]}<extra></extra>'))
    base(fig, 370)
    fig.update_layout(margin={'l': 62, 'r': 20, 't': 12, 'b': 65}, clickmode='event', legend={'orientation': 'h', 'y': -.22}, uirevision='candidate-scales')
    fig.update_xaxes(title='Base Speed', range=[0, 190], gridcolor='#edf0eb', zeroline=False)
    fig.update_yaxes(title='Defense + Sp. Defense', range=[0, 480], gridcolor='#edf0eb', zeroline=False)
    if not rows:
        fig.add_annotation(text='No candidates match these filters.', x=.5, y=.5, xref='paper', yref='paper', showarrow=False)
    return fig
