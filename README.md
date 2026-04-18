# Covert-Network-Analysis
This project concerns finding influential members from a covert
network. NDRANGHETA MAFIA 2 Network is taken for this
purpose. This is a bipartite network between the individuals
belonging to the mafia and meetings, and there is an edge between
a mafia individual and a meeting if that individual has attended the
meeting. \
A new graph is constructed from this graph where the nodes are
the mafia individuals, an edge occurs between two nodes if those
two individuals have attended a meeting together, and the edge weight is the total number of meetings those two individuals have attended together. This network provides the information regarding interactions
between the mafia individuals and the frequency of these
interactions. \
The individuals of the network have human capital score,
which is the local influence of the node in the network which
can be calculated from local node centric metrics and social
capital score, which is the global influence of the node in the
network which can be calculated from global metrics[2]. 

## 1. Influence Scoring (unweighted)

### 1.1 Human Capital Score (Local Influence)

$$iSI(i) = e^{\frac{Ks(i) \times DC(i)}{N}}$$

Where:
* **$Ks(i)$**: The largest value $k$ of a $k$-core containing node $i$.
* **$DC(i)$**: The Degree Centrality of node $i$.
* **$N$**: Total number of nodes in the network.

### 1.2 Social Capital Score (Global Influence)

$$iGI(i) = \sum_{i \neq j} \frac{iSI(j)}{d_{ij}^p}$$

Where:
* **$d_{ij}$**: The length of the shortest path between nodes $i$ and $j$ (calculated via Dijkstra using `inverse_weight`).
* **$p$**: The gravity scaling factor, defined as $p = \lceil \log_2(\text{average } iSI) \rceil$.

### 1.3 Overall Influence Score (HGSM)

$$HGSM(i) = iSI(i) \times iGI(i)$$


## 2. Influence Scoring (weighted)

### 2.1 Human Capital Score (Local Influence)

$$iSI(i) = deg(w)_i \times e^{\frac{Ks(i) \times DC(i)}{N}}$$

Where:
* **$deg(w)_i$**: The sum of the edge weights of the edges incident at node $i$.
* **$Ks(i)$**: The largest value $k$ of a $k$-core containing node $i$.
* **$DC(i)$**: The Degree Centrality of node $i$.
* **$N$**: Total number of nodes in the network.

### 2.2 Social Capital Score (Global Influence)

$$iGI(i) = \sum_{j \neq i} \frac{iSI(j)}{\{path\_weight(i,j)\}^p}$$

Where:
* **$path\_weight(i,j)$**: The shortest distance between nodes $i$ and $j$, calculated by taking the inverse of edge weights along the path and summing them.
* **$p$**: The gravity scaling factor (power factor), defined as $p = \lceil \log_2(\text{average } iSI) \rceil$.

### 2.3 Overall Influence Score (HGSM)

$$HGSM(i) = iSI(i) \times iGI(i)$$


## References

1. **Mukhtar, M., Abal Abas, Z., Baharuddin, A.S. et al.** *Integrating local and global information to identify influential nodes in complex networks.* Sci Rep 13, 11411 (2023).
2. **Cavallaro L, Ficara A, De Meo P, Fiumara G, Catanese S, Bagdasar O, et al.** *Disrupting resilient criminal networks through data analysis: The case of Sicilian Mafia.* PLoS ONE 15(8): e0236476.
