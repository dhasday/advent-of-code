import heapq

class AStarSearch(object):

    class AStarNode(object):
        def __init__(self, value, previous_node, g_score, h_score):
            self.value = value
            self.previous_node = previous_node

            self.g_score = g_score
            self.h_score = h_score
            self.f_score = g_score + h_score

        def build_path(self):
            path = list()

            cur_node = self
            while cur_node is not None:
                value = cur_node.value
                path.insert(0, value)
                cur_node = cur_node.previous_node

            return path

        def __lt__(self, other):
            if self.f_score == other.f_score:
                return self.h_score < other.h_score
            return self.f_score < other.f_score


    def __init__(self, heuristic_cost_estimate, find_adjacent_nodes):
        """
        :param heuristic_cost_estimate: A function that takes 2 nodes and calculates the expected
                                        cost to get from the first to the second
        :param find_adjacent_nodes: A function that takes 1 node and returns pairs of all nodes
                                    that are directly accessible from that node and their distance
                                    ( node, distance )
        """
        self.heuristic_cost_estimate = heuristic_cost_estimate
        self.find_adjacent_nodes = find_adjacent_nodes

    def find_shortest_path(self, start, end):
        """
        Returns the shortest path from start to end using A* Search Algorithm

        :param start: The initial node
        :param end: The target node
        :return: The shortest path from start to end
        """
        open_heap = []
        best_g_scores = {start: 0}

        start_node = self.AStarNode(start, None, 0, self.heuristic_cost_estimate(start, end))
        heapq.heappush(open_heap, start_node)

        while open_heap:
            current_node = heapq.heappop(open_heap)

            if current_node.value == end:
                return current_node.build_path()

            # Skip stale heap entries if a shorter path to this state was already popped
            if current_node.g_score > best_g_scores.get(current_node.value, float('inf')):
                continue

            for (adjacent_value, adjacent_distance) in self.find_adjacent_nodes(current_node.value):
                possible_g_score = current_node.g_score + adjacent_distance

                if possible_g_score < best_g_scores.get(adjacent_value, float('inf')):
                    best_g_scores[adjacent_value] = possible_g_score
                    adjacent_node = self.AStarNode(
                        adjacent_value,
                        current_node,
                        possible_g_score,
                        self.heuristic_cost_estimate(adjacent_value, end)
                    )
                    heapq.heappush(open_heap, adjacent_node)

        # We've explored everything and there's no path from start to end
        return None

    def _get_node_with_lowest_f_score(self, open_set):
        lowest_node = None

        for node in open_set.values():
            if lowest_node is None or node.f_score < lowest_node.f_score:
                lowest_node = node

        return lowest_node
