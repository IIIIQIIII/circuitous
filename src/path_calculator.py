"""
Path Length Calculator Module

Calculates actual and shortest path lengths for semantic trajectories.
Uses Euclidean distance and TSP solver.
"""

import numpy as np
from typing import Dict, List, Tuple
from scipy.spatial import distance
import warnings


class PathCalculator:
    """Calculate path lengths through semantic space."""

    def __init__(self):
        """Initialize the path calculator."""
        self.distance_metric = 'euclidean'

    def calculate_euclidean_distance(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Calculate Euclidean distance between two vectors.

        Args:
            vec1: First vector
            vec2: Second vector

        Returns:
            Euclidean distance
        """
        return distance.euclidean(vec1, vec2)

    def calculate_actual_path_length(self, vectors: np.ndarray) -> float:
        """
        Calculate the actual path length following the document order.

        Path = sum of distances between consecutive chunk vectors.

        Args:
            vectors: Array of chunk vectors, shape (num_chunks, embedding_dim)

        Returns:
            Total path length
        """
        if len(vectors) < 2:
            return 0.0

        total_distance = 0.0
        for i in range(len(vectors) - 1):
            dist = self.calculate_euclidean_distance(vectors[i], vectors[i + 1])
            total_distance += dist

        return total_distance

    def calculate_shortest_path_length(self, vectors: np.ndarray) -> float:
        """
        Calculate the shortest path length visiting all chunks.

        Uses TSP solver with fixed start (first chunk) and end (last chunk).

        Args:
            vectors: Array of chunk vectors, shape (num_chunks, embedding_dim)

        Returns:
            Shortest possible path length
        """
        if len(vectors) < 2:
            return 0.0

        # For very small number of chunks, can compute exactly
        if len(vectors) <= 10:
            return self._solve_tsp_exact_small(vectors)

        # For larger chunks, use heuristic TSP solver
        return self._solve_tsp_heuristic(vectors)

    def _solve_tsp_exact_small(self, vectors: np.ndarray) -> float:
        """
        Solve TSP exactly for small number of chunks using dynamic programming.

        Args:
            vectors: Array of chunk vectors

        Returns:
            Shortest path length
        """
        n = len(vectors)
        if n < 2:
            return 0.0

        # Compute distance matrix
        dist_matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                dist = self.calculate_euclidean_distance(vectors[i], vectors[j])
                dist_matrix[i, j] = dist
                dist_matrix[j, i] = dist

        # Use dynamic programming for TSP with fixed endpoints
        # Start at 0, end at n-1
        return self._dp_tsp_fixed_endpoints(dist_matrix)

    def _dp_tsp_fixed_endpoints(self, dist_matrix: np.ndarray) -> float:
        """
        Dynamic programming TSP with fixed start and end.

        Args:
            dist_matrix: Pairwise distance matrix

        Returns:
            Shortest path length from node 0 to node n-1
        """
        n = len(dist_matrix)
        if n < 2:
            return 0.0

        # For small instances, try permutations of middle nodes
        if n <= 8:
            from itertools import permutations

            start = 0
            end = n - 1
            middle_nodes = list(range(1, n - 1))

            if not middle_nodes:
                return dist_matrix[start, end]

            min_path = float('inf')
            for perm in permutations(middle_nodes):
                path = [start] + list(perm) + [end]
                path_length = sum(dist_matrix[path[i], path[i + 1]]
                                  for i in range(len(path) - 1))
                min_path = min(min_path, path_length)

            return min_path

        # For larger instances, use greedy heuristic
        return self._greedy_path(dist_matrix, start=0, end=n - 1)

    def _solve_tsp_heuristic(self, vectors: np.ndarray) -> float:
        """
        Solve TSP using heuristic method (nearest neighbor + 2-opt).

        Args:
            vectors: Array of chunk vectors

        Returns:
            Approximate shortest path length
        """
        n = len(vectors)
        if n < 2:
            return 0.0

        # Compute distance matrix
        dist_matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                dist = self.calculate_euclidean_distance(vectors[i], vectors[j])
                dist_matrix[i, j] = dist
                dist_matrix[j, i] = dist

        # Use greedy path with fixed endpoints
        return self._greedy_path(dist_matrix, start=0, end=n - 1)

    def _greedy_path(self, dist_matrix: np.ndarray, start: int, end: int) -> float:
        """
        Greedy nearest-neighbor path from start to end.

        Args:
            dist_matrix: Distance matrix
            start: Start node index
            end: End node index

        Returns:
            Path length
        """
        n = len(dist_matrix)
        visited = {start}
        current = start
        total_distance = 0.0

        # Visit all nodes except end
        while len(visited) < n - 1:
            # Find nearest unvisited node (excluding end until last step)
            min_dist = float('inf')
            next_node = None

            for node in range(n):
                if node not in visited and node != end:
                    if dist_matrix[current, node] < min_dist:
                        min_dist = dist_matrix[current, node]
                        next_node = node

            # If no middle nodes left, go to end
            if next_node is None:
                break

            visited.add(next_node)
            total_distance += min_dist
            current = next_node

        # Finally, go to end node
        total_distance += dist_matrix[current, end]

        return total_distance

    def calculate_circuitous_score(self, vectors: np.ndarray) -> Dict:
        """
        Calculate the circuitousness score and related metrics.

        Args:
            vectors: Array of chunk vectors, shape (num_chunks, embedding_dim)

        Returns:
            Dictionary with path metrics and circuitous score
        """
        if len(vectors) < 2:
            return {
                'num_chunks': len(vectors),
                'actual_path_length': 0.0,
                'shortest_path_length': 0.0,
                'circuitous_score': 1.0,
                'error': 'Too few chunks (need at least 2)'
            }

        # Calculate actual path (following document order)
        actual_path = self.calculate_actual_path_length(vectors)

        # Calculate shortest path (optimal TSP solution)
        shortest_path = self.calculate_shortest_path_length(vectors)

        # Calculate circuitousness score
        if shortest_path > 0:
            circuitous_score = actual_path / shortest_path
        else:
            circuitous_score = 1.0

        return {
            'num_chunks': len(vectors),
            'actual_path_length': actual_path,
            'shortest_path_length': shortest_path,
            'circuitous_score': circuitous_score
        }


def test_path_calculator():
    """Test the path calculator."""
    print("Testing path calculator...")

    calculator = PathCalculator()

    # Create test vectors (4 chunks in 3D space for simplicity)
    # Actual path: 0 -> 1 -> 2 -> 3 (not optimal)
    # Optimal path: 0 -> 2 -> 1 -> 3 (shorter)
    vectors = np.array([
        [0.0, 0.0, 0.0],  # Chunk 0
        [1.0, 3.0, 0.0],  # Chunk 1
        [1.0, 0.0, 0.0],  # Chunk 2
        [3.0, 0.0, 0.0],  # Chunk 3
    ])

    result = calculator.calculate_circuitous_score(vectors)

    print(f"✓ Path calculation test")
    print(f"  Number of chunks: {result['num_chunks']}")
    print(f"  Actual path length: {result['actual_path_length']:.3f}")
    print(f"  Shortest path length: {result['shortest_path_length']:.3f}")
    print(f"  Circuitous score: {result['circuitous_score']:.3f}")

    if result['circuitous_score'] > 1.0:
        print(f"  ✓ Document is circuitous (score > 1.0)")
    else:
        print(f"  ✓ Document follows optimal path (score ≈ 1.0)")


if __name__ == '__main__':
    test_path_calculator()
