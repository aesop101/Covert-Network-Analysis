import networkx as nx
import math
import numpy as np

def calculate_isi(G, weighted=False):

    N = G.number_of_nodes()
    core_nums = nx.core_number(G)
    
    dc = nx.degree_centrality(G)
    
    isi_scores = {}
    for node in G.nodes():
        ks_i = core_nums[node]
        dc_i = dc[node]
        
        power_factor = (ks_i * dc_i) / N
        res = math.exp(power_factor)
        
        if weighted:
            deg_w = G.nodes[node].get('deg_w', 1.0)
            isi_scores[node] = deg_w * res
        else:
            isi_scores[node] = res
            
    return isi_scores

def calculate_igi(G, isi_scores, weighted=False):

    avg_isi = sum(isi_scores.values()) / len(isi_scores) if isi_scores else 1.0
    p = math.ceil(math.log2(avg_isi))
    if p < 1: p = 1 
    
    igi_scores = {}
    nodes = list(G.nodes())
    
    if weighted:
        path_lengths = dict(nx.all_pairs_dijkstra_path_length(G, weight='inverse_weight'))
    else:
        path_lengths = dict(nx.all_pairs_shortest_path_length(G))
        
    for i in nodes:
        sum_impact = 0.0
        for j in nodes:
            if i == j:
                continue
            d_ij = path_lengths.get(i, {}).get(j, float('inf'))
            
            if d_ij != float('inf') and d_ij != 0:
                sum_impact += isi_scores[j] / (d_ij ** p)
                
        igi_scores[i] = sum_impact
        
    return igi_scores

def calculate_hgsm(G, weighted=False):
    isi_scores = calculate_isi(G, weighted=weighted)
    igi_scores = calculate_igi(G, isi_scores, weighted=weighted)
    
    hgsm_scores = {}
    for node in G.nodes():
        hgsm_scores[int(node)] = {
            'iSI': isi_scores[node],
            'iGI': igi_scores[node],
            'HGSM': isi_scores[node] * igi_scores[node]
        }
        
    return hgsm_scores
