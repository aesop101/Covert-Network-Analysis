import matplotlib.pyplot as plt
import networkx as nx
import os

def plot_network(G, output_path, title="Interaction Network"):
    plt.figure(figsize=(12, 12))
    plt.title(title)
    
    pos = nx.kamada_kawai_layout(G)
    node_sizes = [100 * G.nodes[node].get('family_size', 1) for node in G.nodes()]
    
    nx.draw_networkx_nodes(G, pos, node_size=node_sizes, node_color='blue', alpha=0.8)
    nx.draw_networkx_edges(G, pos, alpha=0.3, edge_color='gray')
    
    labels = {node: G.nodes[node]['name'] for node in G.nodes() if G.degree(node) > 10}
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=8)
    
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()
