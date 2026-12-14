import json
import sys


def summary(path):
    with open(path, "r", encoding='utf-8') as match :
        data = json.load(match)

    print(f'{" vs ".join(data['info']['teams'])} | {data['info']['venue']} | {data['info']['dates'][0]}' )
    print("*"*50)

        
    runs_by_batter = {}
    bowlers_runs = {}
    bowlers_wickets = {}
    bowlers_combined_performance = {}

    for index , inning in enumerate(data['innings']):
        if inning.get('super_over'):
            continue

        total = 0
        wickets = 0

        runs_by_batter[index] = {}
        bowlers_runs[index]= {}
        bowlers_wickets[index]= {}
        bowlers_combined_performance[index] = {}

        for over in inning['overs']:
            for ball in over['deliveries']:

                total += ball['runs']['total']

                bowlers_name = ball['bowler']
                extras = ball.get('extras', {})
                byes = extras.get('byes', 0)
                legbyes = extras.get('legbyes', 0)
                penalty = extras.get('penalty', 0)
                bowler_runs_this_ball = ball['runs']['total'] - byes - legbyes - penalty
                bowlers_runs[index][bowlers_name] = bowlers_runs[index].get(bowlers_name,0) + bowler_runs_this_ball
                if ball.get('wickets'):
                    for wicket in ball.get('wickets'):
                        if wicket['kind'] in ['caught','bowled','lbw','stumped','hit wicket','caught and bowled']:
                            bowlers_wickets[index][bowlers_name] = bowlers_wickets[index].get(bowlers_name,0) + 1


                batter_name = ball['batter']
                runs_by_batter[index][batter_name]= runs_by_batter[index].get(batter_name,0)+ ball['runs']['batter']
                if ball.get('wickets'):
                    for wicket in ball.get('wickets'):
                        if wicket['kind']!='retired hurt':
                            wickets += 1
        for bowler in bowlers_runs[index]:
            bowlers_combined_performance[index][bowler] = (bowlers_wickets[index].get(bowler,0), - bowlers_runs[index].get(bowler))
        
        print(f'{inning['team']} {total}/{wickets} ')

 
        max_runs_by = max(runs_by_batter[index], key=runs_by_batter[index].get)
        max_wickets_by = max(bowlers_wickets[index],key=bowlers_wickets[index].get,default=None)
        min_run_given_by = min(bowlers_runs[index],key=bowlers_runs[index].get)
        best_bowler = max(bowlers_combined_performance[index],key=bowlers_combined_performance[index].get)
        print(f'most runs in {inning['team']} by {max_runs_by} , {runs_by_batter[index][max_runs_by]}')
        if max_wickets_by:
            print(f'most wickets against {inning['team']} by {max_wickets_by} , {bowlers_wickets[index][max_wickets_by]}')
        else:
            print('No wickets were taken in this inning')
        print(f'min runs given against {inning['team']} by {min_run_given_by} , {bowlers_runs[index][min_run_given_by]}')
        print("*"*50)
        wicket,runs = bowlers_combined_performance[index][best_bowler]
        print(f'best bowler against {inning['team']} is {best_bowler} , {wicket}/{-runs}')




    print("results : " , data['info']['outcome'])

    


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





