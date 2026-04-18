import pandas as pd
import re
from collections import defaultdict
import os

def get_surname(name):
    if not isinstance(name, str):
        return "Unknown"
    
    parts = name.split()
    if len(parts) == 1:
        name = f'X_{parts[0]} ' + name
    
    parts = name.split()
    if len(parts) > 1 and parts[1].upper() == parts[1]:
        name = ' '.join(parts[:2])
    else:
        name = parts[0]
        
    clean_name = re.sub(r'[^\w\s]', '', name)
    return clean_name

def load_data(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found at {file_path}")
        
    data = pd.read_csv(file_path)
    
    name_column = 'Unnamed: 0'
    if name_column not in data.columns:
        name_column = data.columns[0]
        
    data['surnames'] = data[name_column].apply(get_surname)
    
    family_sizes = data.groupby('surnames').size()
    size_dict = family_sizes.to_dict()
    
    nodes_df = pd.DataFrame({
        'id': data.index,
        'name': data[name_column], 
        'surname': data['surnames']
    })
    nodes_df['family_size'] = nodes_df['surname'].map(size_dict)
    
    return data, nodes_df
