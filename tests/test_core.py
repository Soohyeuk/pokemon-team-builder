import unittest
from team_builder.data_loader import ROWS, BY_ID, BY_NAME, TYPES, MATRIX, EXAMPLE_TEAM
from team_builder.matchups import multiplier, summarize, compare
from team_builder.team_state import normalize, propose, candidates
from team_builder.charts import heatmap, scatter
from team_builder.callbacks import preview_details


def pokemon(name):
    return BY_ID[BY_NAME[name]]


class MatchupTests(unittest.TestCase):
    def test_data_integrity(self):
        self.assertEqual(len(ROWS), 800)
        self.assertEqual(len(set(r['id'] for r in ROWS)), 800)
        self.assertEqual(len(TYPES), 18)
        for attack in TYPES:
            self.assertEqual(set(MATRIX[attack]), set(TYPES))
            self.assertTrue(set(MATRIX[attack].values()) <= {0, .5, 1, 2})

    def test_known_matchups(self):
        cases = [('Charizard', 'Rock', 4), ('Charizard', 'Ground', 0),
                 ('Gyarados', 'Electric', 4), ('Swampert', 'Grass', 4),
                 ('Swampert', 'Electric', 0), ('Venusaur', 'Grass', .25),
                 ('Pikachu', 'Ground', 2), ('Clefairy', 'Dragon', 0),
                 ('Magnemite', 'Poison', 0), ('Sableye', 'Fairy', 2)]
        for name, attack, expected in cases:
            with self.subTest(name=name, attack=attack):
                self.assertEqual(multiplier(pokemon(name), attack), expected)

    def test_disjoint_counts_and_empty(self):
        for counts in summarize(EXAMPLE_TEAM).values():
            self.assertEqual(sum(counts.values()), 5)
        self.assertEqual(summarize(EXAMPLE_TEAM)['Rock']['weak'], 3)
        self.assertTrue(all(sum(c.values()) == 0 for c in summarize([None]*6).values()))

    def test_preview_is_pure_and_deltas_match(self):
        current = list(EXAMPLE_TEAM)
        proposed = propose(current, 1, BY_NAME['Swampert'])
        self.assertEqual(current, EXAMPLE_TEAM)
        self.assertEqual(sum(x is not None for x in proposed), 5)
        self.assertEqual(compare(current, proposed)['Rock']['weak'], -1)
        self.assertEqual(compare(current, proposed)['Rock']['resist'], 1)
        for t, delta in compare(current, proposed).items():
            for key in delta:
                self.assertEqual(summarize(current)[t][key]+delta[key], summarize(proposed)[t][key])

    def test_slot_constraints(self):
        for slot, candidate in [(6, BY_NAME['Swampert']), (-1, BY_NAME['Swampert']), (5, BY_NAME['Charizard']), (5, 'missing')]:
            with self.assertRaises(ValueError):
                propose(EXAMPLE_TEAM, slot, candidate)
        full = propose(EXAMPLE_TEAM, 5, BY_NAME['Swampert'])
        self.assertEqual(len(full), 6)
        self.assertEqual(full[:5], EXAMPLE_TEAM[:5])

    def test_normalize_corrupt_browser_state(self):
        self.assertEqual(normalize(['bad', BY_NAME['Pikachu'], BY_NAME['Pikachu'], {}]), [None, BY_NAME['Pikachu'], None, None, None, None])
        self.assertEqual(normalize(None), EXAMPLE_TEAM)

    def test_candidate_filters(self):
        rows = candidates(EXAMPLE_TEAM, 'Flying', 1, False, 70, 'Rock', True)
        for row in rows:
            self.assertIn('Flying', row['types'])
            self.assertFalse(row['Legendary'])
            self.assertGreaterEqual(row['Speed'], 70)
            self.assertLess(multiplier(row, 'Rock'), 1)
            self.assertNotIn(row['id'], EXAMPLE_TEAM)
        self.assertEqual(candidates(EXAMPLE_TEAM, speed=999), [])
        self.assertIn(BY_NAME['Charizard'], [r['id'] for r in candidates([None]*6, 'Flying')])

    def test_chart_serialization_and_preview(self):
        for fig in [heatmap(EXAMPLE_TEAM, 'Rock'), heatmap([None]*6), scatter([], 'Rock'), scatter(ROWS, 'Rock')]:
            self.assertTrue(fig.to_json())
        details, disabled, label = preview_details(EXAMPLE_TEAM, 1, BY_NAME['Swampert'])
        self.assertFalse(disabled)
        self.assertEqual(label, 'Replace member')

    def test_http_endpoints(self):
        from app import app
        with app.server.test_client() as client:
            for route in ['/', '/_dash-layout', '/_dash-dependencies', '/assets/style.css']:
                with client.get(route) as response:
                    self.assertEqual(response.status_code, 200)

if __name__ == '__main__':
    unittest.main()
