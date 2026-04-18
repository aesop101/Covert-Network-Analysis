import networkx as nx
from src.influence_metrics import calculate_hgsm
import ndlib.models.ModelConfig as mc
import ndlib.models.epidemics as si
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx

def get_topk(dict_of_values, k):
  top_k_nodes = sorted(dict_of_values.items(), key=lambda x: x[1], reverse=True)[:k]
  nodes = []
  for node, val in top_k_nodes:
    nodes.append(node)
  return nodes

def get_seed_setd(G, k=10, weighted=False):

    degree_centrality = nx.degree_centrality(G)
    betweenness_centrality = nx.betweenness_centrality(G)
    closeness_centrality = nx.closeness_centrality(G)

    top10_dc = get_topk(degree_centrality, k)
    top10_bc = get_topk(betweenness_centrality, k)
    top10_cc = get_topk(closeness_centrality, k)
    unweighted_results = calculate_hgsm(G, weighted)
    unweighted_results = {k:v["HGSM"] for k, v in unweighted_results.items()}
    top10_hgsm = get_topk(unweighted_results, k)
    seed_sets = [top10_dc, top10_bc, top10_cc, top10_hgsm]
    return seed_sets

def SIR(graph, beta, gamma, seed_set):
    model = si.SIRModel(graph)
    config = mc.Configuration()

    config.add_model_parameter('beta', beta)
    config.add_model_parameter('gamma', gamma)
    config.add_model_initial_configuration("Infected", seed_set)

    model.set_initial_status(config)
    return model

def get_edge_attributes(G):
    edges = G.edges(data=True)
    return dict( ((x[0], x[1]), x[2]['weight']) for x in edges)

def get_contact(G):
  nodes = list(G.nodes)
  edge_weight_dict = get_edge_attributes(G)
  X = {}
  for node in nodes:
    edges = list(nx.edges(G, [node]))
    val = 0
    for edge in edges:
      if edge[0] < edge[1]:
        val += edge_weight_dict[(edge[0], edge[1])]
      else:
        val += edge_weight_dict[(edge[1], edge[0])]
    X[node] = val
  max_beta = max(list(X.values()))
  for k, v in X.items():
    X[k] = v/max_beta
  sir_beta = np.mean(list(X.values()))
  return sir_beta


def SIR_evaluation(G, k, weighted, output_path, output_name):
    sir_num_steps = 50
    sir_gamma = 0.1
    sir_beta = get_contact(G)
    seed_sets = get_seed_setd(G, k, weighted)

    plots = []
    for seed_set in seed_sets:
        sir_model = SIR(G, sir_beta, sir_gamma, seed_set)
        sir_iterations = sir_model.iteration_bunch(bunch_size=sir_num_steps)
        temp = []
        for x in sir_iterations:
            temp.append(x['node_count'][1]+x['node_count'][2])
        plots.append(temp)


    i = 0
    labels = ["DC", "BC", "CC", "HGSM"]
    for y in plots:
        x = np.arange(1, len(y)+1)
        plt.plot(x, y, label=labels[i])
        i += 1
    plt.title(output_name)
    plt.xlabel("iterations")
    plt.ylabel("infected")
    plt.axis('off')
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()


def validate_disruption_with_plot(G, output_path, k=30, weighted=True, title="Network Resilience"):

    dc = nx.degree_centrality(G)
    bc = nx.betweenness_centrality(G)
    cc = nx.closeness_centrality(G)
    
    hgsm_raw = calculate_hgsm(G, weighted)
    hgsm_scores = {node: v["HGSM"] for node, v in hgsm_raw.items()}
    
    strategies = {
        "Degree Centrality": dc,
        "Betweenness": bc,
        "Closeness": cc,
        "HGSM (Our Model)": hgsm_scores
    }
    
    plt.figure(figsize=(12, 7))
    for label, scores in strategies.items():
        temp_G = G.copy()
        removal_order = get_topk(scores, k)
        
        initial_gc_size = len(max(nx.connected_components(temp_G), key=len))
        gc_fractions = []
        
        for i in range(len(removal_order)):
            node = removal_order[i]
            if node in temp_G:
                temp_G.remove_node(node)
            
            components = list(nx.connected_components(temp_G))
            if components:
                current_gc = len(max(components, key=len))
            else:
                current_gc = 0
            
            gc_fractions.append(current_gc / initial_gc_size)
            
        plt.plot(range(1, len(gc_fractions) + 1), gc_fractions, label=label, marker='o', markersize=4)

    plt.axhline(y=0.5, color='gray', linestyle='--', label='50% Connectivity')
    plt.title(title, fontsize=14)
    plt.xlabel("Number of Top-Ranked Nodes Removed (Targeted Arrests)", fontsize=12)
    plt.ylabel("Fraction of Original Giant Component Size", fontsize=12)
    plt.legend()
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()