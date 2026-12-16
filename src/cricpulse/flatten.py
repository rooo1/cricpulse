import json
import sys
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_IPL = BASE_DIR / 'data' / 'raw' / 'ipl'


def deliveries(path):
    with open(path,'r',encoding='utf-8') as match:
        data = json.load(match)

    deliveries_list = []

    for inning_index, inning in enumerate(data['innings'],start=1):
        for over in inning['overs']:
            for ball_index, ball in enumerate(over['deliveries'],start=1):
                temp_dict = {}
                temp_dict['match_id'] = Path(path).stem
                temp_dict['innings'] = inning_index
                temp_dict['batting_team'] = inning['team']
                temp_dict['bowling_team'] = data['info']['teams'][1] if inning['team'] == data['info']['teams'][0] else data['info']['teams'][0]
                temp_dict['is_super_over'] = inning.get('super_over',False)
                temp_dict['over'] = over['over'] + 1
                temp_dict['ball_in_over'] = ball_index
                temp_dict['legal_ball'] = int(ball['actual_delivery'][-1])
                temp_dict['batter'] = ball['batter']
                temp_dict['bowler'] = ball['bowler']
                temp_dict['non_striker'] = ball['non_striker']
                temp_dict['runs_batter'] = ball['runs']['batter']
                temp_dict['runs_total'] = ball['runs']['total']
                temp_dict['runs_extras'] = ball['runs']['extras']
                temp_dict['wides'] = ball.get('extras',{}).get('wides',0) 
                temp_dict['noballs'] = ball.get('extras',{}).get('noballs',0)
                temp_dict['byes'] = ball.get('extras',{}).get('byes',0)
                temp_dict['legbyes'] = ball.get('extras',{}).get('legbyes',0)
                temp_dict['penalty'] = ball.get('extras',{}).get('penalty',0)
                temp_dict['is_wicket'] = 'wickets' in ball and ball['wickets'][0]['kind']!= 'retired hurt'
                temp_dict['wicket_kind'] = ball.get('wickets',[{}])[0].get('kind',None)
                temp_dict['player_out'] = ball.get('wickets',[{}])[0].get('player_out',None)

                deliveries_list.append(temp_dict)

    return deliveries_list


def deliveries_parquet(folder_path):
    deliveries_list = []
    for file in sorted(Path(folder_path).glob('*.json')):
        deliveries_list.extend(deliveries(file))
    df = pd.DataFrame(deliveries_list)
    output_path = Path(BASE_DIR/'data/silver')
    output_path.mkdir(parents=True,exist_ok=True)
    df.to_parquet(output_path/'deliveries.parquet',index=False)


if __name__ == "__main__":
    # for row in deliveries(sys.argv[1])[:4]:
    #     print(row)
    deliveries_parquet(DATA_IPL)