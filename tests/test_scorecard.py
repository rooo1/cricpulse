import pytest
from cricpulse.scorecard import build_scorecard


def test_1stinnings_total():
    assert build_scorecard('data/raw/ipl/335982.json')['innings'][0]['total'] == 222

def test_best_bowler():
    best_bowler = build_scorecard('data/raw/ipl/335982.json')['innings'][1]['best_bowler']
    assert best_bowler['name'] == 'AB Agarkar'
    assert best_bowler['runs'] == 25
    assert best_bowler['wickets'] == 3

def test_if_super_over_excluded():
    assert len(build_scorecard('data/raw/ipl/1082625.json')['innings']) == 2

def test_zero_wickets():
    assert build_scorecard('data/raw/ipl/1082593.json')['innings'][1]['wickets'] == 0