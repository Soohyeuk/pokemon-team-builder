"""Run the offline dashboard: python app.py (http://127.0.0.1:8051)."""
import argparse
from dash import Dash
from team_builder.data_loader import ROOT
from team_builder.layout import layout
from team_builder.callbacks import register

app = Dash(__name__, assets_folder=str(ROOT / 'assets'), title='Pokémon Team Builder', suppress_callback_exceptions=True)
app.layout = layout
register(app)
server = app.server

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8051)
    args = parser.parse_args()
    app.run(host='127.0.0.1', port=args.port, debug=False)
