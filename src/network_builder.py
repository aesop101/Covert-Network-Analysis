import networkx as nx
import pandas as pd
from itertools import combinations
from collections import defaultdict

def build_network(data_df, nodes_df):

    meeting_cols = [col for col in data_df.columns if col not in ['Unnamed: 0', 'surnames']]
    data_pivot = data_df[meeting_cols].T
    
    meetings_data = defaultdict(list)
    for meeting_id, row in data_pivot.iterrows():
        attended_nodes = row[row == 1].index.tolist()
        if len(attended_nodes) > 1:
            edges = list(combinations(attended_nodes, 2))
            meetings_data[meeting_id].extend(edges)
            
    all_edges = []
    for edges in meetings_data.values():
        all_edges.extend(edges)
        
    if not all_edges:
        raise ValueError("No interactions found between individuals.")
        
    edges_df = pd.DataFrame(all_edges, columns=['source', 'target'])
    weighted_edges = edges_df.groupby(['source', 'target']).size().reset_index()
    weighted_edges.rename(columns={0: 'weight'}, inplace=True)
    
    G = nx.Graph()
    
    for _, row in nodes_df.iterrows():
        G.add_node(
            int(row['id']), 
            name=row['name'], 
            surname=row['surname'], 
            family_size=row['family_size']
        )

    for _, row in weighted_edges.iterrows():
        src, tgt, w = int(row['source']), int(row['target']), int(row['weight'])
        G.add_edge(src, tgt, weight=w, inverse_weight=1.0/w)
        
    deg_w_series = data_df[meeting_cols].sum(axis=1)
    for node_id, deg in deg_w_series.items():
        if node_id in G:
            G.nodes[node_id]['deg_w'] = float(deg)
            
    return G