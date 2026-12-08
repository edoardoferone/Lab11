from collections import deque
import networkx as nx
from database.dao import DAO


class Model:
    def __init__(self):
        self.G = nx.Graph()

    def build_graph(self, year: int):
        """
        Costruisce il grafo (self.G) delle stazioni considerando solo le tratte
        con campo `anno` <= year passato come argomento.
        Quindi il grafo avrà solo i nodi che appartengono almeno ad una tratta, non tutti quelli disponibili.
        :param year: anno limite fino al quale selezionare le tratte da includere.
        """
        self.G.clear()

        stazioni = DAO.get_all_stazioni()
        if stazioni is None:
            return

        id_map = {s.id: s for s in stazioni}

        tratte = DAO.get_tratte_by_year(year)
        if tratte is None:
            return

        for id1, id2 in tratte:
            u = id_map.get(id1)
            v = id_map.get(id2)
            if u is not None and v is not None and u != v:
                self.G.add_edge(u, v)

    def get_nodes(self):
        """
        Restituisce la lista delle stazioni presenti nel grafo.
        :return: lista delle stazioni presenti nel grafo.
        """
        return list(self.G.nodes)

    def get_num_neighbors(self, node):
        """
        Restituisce il grado (numero di vicini diretti) del nodo stazione.
        :param node: una stazione (cioè un nodo del grafo)
        :return: numero di vicini diretti del nodo indicato
        """
        return self.G.degree[node]

    def get_num_connected_components(self):
        """
        Restituisce il numero di componenti connesse del grafo.
        :return: numero di componenti connesse
        """
        return nx.number_connected_components(self.G)

    def get_reachable(self, start):
        """
        Deve eseguire almeno 2 delle 3 tecniche indicate nella traccia:
        * Metodi NetworkX: `dfs_tree()`, `bfs_tree()`
        * Algoritmo ricorsivo DFS
        * Algoritmo iterativo
        per ottenere l'elenco di stazioni raggiungibili da `start` e deve restituire uno degli elenchi calcolati.
        :param start: nodo di partenza, da non considerare nell'elenco da restituire.
        """
        a = self.get_reachable_bfs_tree(start)
        b = self.get_reachable_iterative(start)
        c = self.get_reachable_recursive(start)

        return a

    def get_reachable_bfs_tree(self, start):
        tree = nx.bfs_tree(self.G, start)
        nodi = list(tree.nodes)
        nodi.remove(start)
        return nodi

    def get_reachable_iterative(self, start):
        visitati = []
        da_visitare = deque([start])

        while da_visitare:
            nodo = da_visitare.popleft()
            for vicino in self.G.neighbors(nodo):
                if vicino != start and vicino not in visitati:
                    visitati.append(vicino)
                    da_visitare.append(vicino)

        return visitati

    def get_reachable_recursive(self, start):
        visitati = []
        self._dfs_recursive(start, start, visitati)
        return visitati

    def _dfs_recursive(self, current, start, visitati):
        for vicino in self.G.neighbors(current):
            if vicino != start and vicino not in visitati:
                visitati.append(vicino)
                self._dfs_recursive(vicino, start, visitati)