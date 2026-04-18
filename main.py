import os
import pandas as pd
from src.data_loader import load_data
from src.network_builder import build_network
from src.influence_metrics import calculate_hgsm
from src.visualization import plot_network
import networkx as nx
import matplotlib.pyplot as plt
from src.SIR import SIR_evaluation, validate_disruption_with_plot
import random
random.seed(11)
import numpy as np
np.random.seed(11)

def main():
    data_path = 'data/NDRANGHETAMAFIA_2M.csv'
    results_dir = 'results'
    os.makedirs(results_dir, exist_ok=True)
    num_nodes_for_validation_sir = 7
    
    print("1. Loading data \n")
    data_df, nodes_df = load_data(data_path)
    print(f"Loaded {len(nodes_df)} individuals.")
    
    print("2. Building Weighted Network \n")
    G = build_network(data_df, nodes_df)
    print(f"Network built with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges.")
    
    print("3. Calculating Influence Scores (Unweighted) \n")
    unweighted_results = calculate_hgsm(G, weighted=False)

    hgsm_VALS = {k:v["HGSM"] for k, v in unweighted_results.items()}
    hgsm_max = max(list(hgsm_VALS.values()))
    norm_HGSM = {}
    for key, val in hgsm_VALS.items():
        norm_HGSM[key] = val/hgsm_max
    plot_path = os.path.join(results_dir, 'hgsm_unweighted.png')
    layout = nx.kamada_kawai_layout(G)
    plt.figure(figsize=(7,7))
    plt.title("Interactions with influence score sized nodes")
    nx.draw_networkx(G, layout, node_color='blue', alpha=0.8, with_labels = False, node_size=[100*norm_HGSM[node] for node in G.nodes()])
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(plot_path)
    plt.close()

    output_path_sir = os.path.join(results_dir, 'SIR_hgsm_unweighted.png')
    output_path_sir_name = "SIR infected with seed nodes taken from high ranked centrality and HGSM"
    SIR_evaluation(G, num_nodes_for_validation_sir, False, output_path_sir, output_path_sir_name)

    print("4. Calculating Influence Scores (Weighted Refinement) \n")
    weighted_results = calculate_hgsm(G, weighted=True)

    hgsm_VALS = {k:v["HGSM"] for k, v in weighted_results.items()}
    hgsm_max = max(list(hgsm_VALS.values()))
    norm_HGSM = {}
    for key, val in hgsm_VALS.items():
        norm_HGSM[key] = val/hgsm_max
    plot_path = os.path.join(results_dir, 'hgsm_weighted.png')
    layout = nx.kamada_kawai_layout(G)
    plt.figure(figsize=(7,7))
    plt.title("Interactions with influence score sized nodes")
    nx.draw_networkx(G, layout, node_color='blue', alpha=0.8, with_labels = False, node_size=[100*norm_HGSM[node] for node in G.nodes()])
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(plot_path)
    plt.close()

    output_path_sir = os.path.join(results_dir, 'SIR_hgsm_weighted.png')
    output_path_sir_name = "SIR infected with seed nodes taken from high ranked centrality and HGSM (weighted)"
    SIR_evaluation(G, num_nodes_for_validation_sir, True, output_path_sir, output_path_sir_name)
    
    output_path = os.path.join(results_dir, 'fragmentation_network.png')
    validate_disruption_with_plot(G, output_path=output_path, k=10, weighted=True)


    final_data = []
    for node_id in G.nodes():
        node_info = G.nodes[node_id]
        uw = unweighted_results[node_id]
        w = weighted_results[node_id]
        
        final_data.append({
            'ID': node_id,
            'Name': node_info.get('name'),
            'Surname': node_info.get('surname'),
            'Family_Size': node_info.get('family_size'),
            'Deg_W (Meetings)': node_info.get('deg_w', 0),
            'iSI_Unweighted': uw['iSI'],
            'iGI_Unweighted': uw['iGI'],
            'HGSM_Unweighted': uw['HGSM'],
            'iSI_Weighted': w['iSI'],
            'iGI_Weighted': w['iGI'],
            'HGSM_Weighted': w['HGSM']
        })
        
    df_results = pd.DataFrame(final_data)
    df_results = df_results.sort_values(by='HGSM_Weighted', ascending=False)
    
    csv_output = os.path.join(results_dir, 'influence_ranking.csv')
    df_results.to_csv(csv_output, index=False)
    print(f"\nInfluence rankings saved to {csv_output}")
    
    print("5. Generating Visualizations \n")
    plot_path = os.path.join(results_dir, 'network.png')
    plot_network(G, plot_path)
    print(f"Network plot saved to {plot_path}")
    
    print("Top 10 Influential Members (Weighted) \n")
    print(df_results[['Name', 'Deg_W (Meetings)', 'HGSM_Unweighted', 'HGSM_Weighted']].head(10))

if __name__ == "__main__":
    main()
