import numpy as np
import pandas as pd

def calc_legitimacy(row):
    r = row['KADJ EM RANK']
    s = row['score_diff']
    h = row['home']
    
    points = 0
    if r <= 5:
        if s > 0 and not h:
            points = 3
        elif s > 0 or (s >= -5 and not h):
            points = 2
        elif (s >= -5 and h) or (s >= -10 and not h):
            points = 1
    elif r <= 10:
        if s > 0 and not h:
            points = 2
        elif s > 0 or (s >= -5 and not h):
            points = 1
    elif r <= 15:
        if s > 0 and not h:
            points = 1
            
    return points

def calc_team_legitimacy(games, teams, kenpom, team_name):
    
    teamid_to_name = teams.set_index('TeamID')['TeamName']
    
    team_id = teams[teams['TeamName'] == team_name]['TeamID'].iloc[0]

    print(team_id)

    team_games = games[(games['WTeamID'] == team_id) | (games['LTeamID'] == team_id)] 

    # Step 2: Determine the "other team" and score difference
    team_games = team_games.copy()

    # Winner column logic
    team_games['other_team'] = np.where(
        team_games['WTeamID'] == team_id,
        team_games['LTeamID'],
        team_games['WTeamID']
    )
    team_games['other_team_name'] = team_games['other_team'].map(teamid_to_name)

    # Score difference from Duke's perspective
    team_games['score_diff'] = np.where(
        team_games['WTeamID'] == team_id,
        team_games['WScore'] - team_games['LScore'],
        team_games['LScore'] - team_games['WScore']
    )

    # Home/Away/Neutral determination
    team_games['home'] = np.where(
        team_games['WTeamID'] == team_id,
        team_games['WLoc'] == 'H',
        team_games['WLoc'] == 'A'
    )
    team_games['neutral'] = team_games['WLoc'] == 'N'

    # Step 3: Merge KenPom ranks
    kenpom_subset = kenpom[['TEAM', 'KADJ EM RANK']]
    team_games = team_games.merge(
        kenpom_subset,
        left_on='other_team_name',
        right_on='TEAM',
        how='left'
    )

    # Step 4: Only consider opponents with a rank (<=15)
    team_games_top = team_games[team_games['KADJ EM RANK'] <= 15].copy()

    team_games_top['legitimacy_points'] = team_games_top.apply(calc_legitimacy, axis=1)

    # Step 6: Summary
    legitimacy = team_games_top['legitimacy_points'].sum()
    legitimacy_opps = len(team_games_top)
    
    return legitimacy, legitimacy_opps