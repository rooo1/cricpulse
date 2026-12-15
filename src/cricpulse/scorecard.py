import json
import sys



def build_scorecard(path):
        with open(path, "r", encoding='utf-8') as match :
            data = json.load(match)

        scorecard = {}
        scorecard['info'] = {}

        scorecard['info']['teams'] = data['info']['teams']
        scorecard['info']['venue'] = data['info']['venue']
        scorecard['info']['date'] = data['info']['dates'][0]
        scorecard['info']['result'] = data['info']['outcome']

        scorecard['innings'] = []

        for inning in data['innings']:
            if inning.get('super_over'):
                continue

            inning_card = {
                'team' : inning['team']
            }
            total = 0 
            wickets = 0
            runs_by_batter= {}
            bowlers_runs = {}
            bowlers_wickets = {}
            bowlers_combined_performance = {}

            for over in inning['overs']:
                for ball in over['deliveries']:
                    total += ball['runs']['total']

                    if ball.get('wickets'):
                        for wicket in ball.get('wickets'):
                            if wicket['kind']!='retired hurt':
                                wickets += 1
                    batter_name = ball['batter']
                    runs_by_batter[batter_name]= runs_by_batter.get(batter_name,0)+ ball['runs']['batter']


                    bowlers_name = ball['bowler']
                    extras = ball.get('extras', {})
                    byes = extras.get('byes', 0)
                    legbyes = extras.get('legbyes', 0)
                    penalty = extras.get('penalty', 0)
                    bowler_runs_this_ball = ball['runs']['total'] - byes - legbyes - penalty
                    bowlers_runs[bowlers_name] = bowlers_runs.get(bowlers_name,0) + bowler_runs_this_ball
                    if ball.get('wickets'):
                        for wicket in ball.get('wickets'):
                            if wicket['kind'] in ['caught','bowled','lbw','stumped','hit wicket','caught and bowled']:
                                bowlers_wickets[bowlers_name] = bowlers_wickets.get(bowlers_name,0) + 1
            for bowler in bowlers_runs:
                bowlers_combined_performance[bowler] = (bowlers_wickets.get(bowler,0), - bowlers_runs.get(bowler))
            
            top_scorer = max(runs_by_batter,key=runs_by_batter.get)
            best_bowler = max(bowlers_combined_performance,key=bowlers_combined_performance.get)

            inning_card.update({
                'total' : total,
                'wickets' : wickets,
                'top_scorer' : {
                    'name' : top_scorer,
                    'runs' : runs_by_batter[top_scorer],
                },
                'best_bowler' : {
                    'name' : best_bowler,
                    'wickets' : bowlers_combined_performance[best_bowler][0],
                    'runs' : - bowlers_combined_performance[best_bowler][1],
                }
            })
                    
            scorecard['innings'].append(inning_card)

        return scorecard

def summary(path):
    # print(json.dumps(build_scorecard(path),indent=4))
    scorecard = build_scorecard(path)
    print(f"{' vs '.join(scorecard['info']['teams'])} | {scorecard['info']['venue']} | {scorecard['info']['date']}")
    print('-'*100)

    for inning in scorecard['innings']:
        print(inning['team'])
        print(f'Total : {inning['total']}/{inning['wickets']}')
        print(f'Best Batsman in {inning['team']} is {inning['top_scorer']['name']} scored {inning['top_scorer']['runs']}')
        print(f'Best Bowler against {inning['team']} is {inning['best_bowler']['name']} with score {inning['best_bowler']['wickets']}/{inning['best_bowler']['runs']}')
        print('-'*100)

    res = scorecard['info']['result']
    if 'winner' in res:
        for kind, number in res['by'].items():
            text = f'{res['winner']} won by {number} {kind}'
        if 'method' in res:
            text += f' by {res['method']}'
    elif 'eliminator' in res:
        text = f'Match tied, {res['eliminator']} won the super over'
    else:
        text = res['result'].capitalize()
        
    print(text)

if __name__ == "__main__":
    summary(sys.argv[1])




# wrote this at first then combined it
# with open("data/raw/ipl/335982.json", "r", encoding='utf-8') as match :
#     data = json.load(match)



# teams = []

# print(f'{" vs ".join(data['info']['teams'])} | {data['info']['venue']} | {data['info']['dates']}' )
    
# total = 0
# wickets = 0

# for inning in data['innings']:
#     if inning.get('super_over'):
#         continue
#     for over in inning['overs']:
#         for ball in over['deliveries']:
#             total += ball['runs']['total']
#             if ball.get('wickets'):
#                 for wicket in ball.get('wickets'):
#                     if wicket['kind']!='retired hurt':
#                         wickets += 1
#     print(f'{inning['team']} {total}/{wickets} ')
#     total = 0
#     wickets = 0

# print("results : " , data['info']['outcome'])





