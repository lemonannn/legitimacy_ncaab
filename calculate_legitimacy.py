import cbbpy as cbb
import kenpompy as kenpom
import pandas as pd

def calc_legitimacy_year(year):
    return year

def calculate_legitimacy(start_year, end_year):
    
    legitimacy = pd.Dataframe()
    
    for year in range(start_year, end_year+1):
        legitimacy_year = calc_legitimacy_year(year)
        legitimacy = pd.concat(legitimacy, legitimacy_year)
    
    return legitimacy
        