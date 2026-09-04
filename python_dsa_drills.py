"""Runnable Python 3 DSA drills for Customer-Facing AI Engineer interviews.

The implementations are intentionally explicit for study. In production, prefer
Python's built-in containers and ``sorted`` unless requirements justify otherwise.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
import heapq
from typing import Generic, Iterable, Iterator, Optional, TypeVar


T = TypeVar("T")


class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self) -> T:
        if not self._items:
            raise IndexError("peek at empty stack")
        return self._items[-1]

    def __len__(self) -> int:
        return len(self._items)


class Queue(Generic[T]):
    def __init__(self) -> None:
        self._items: deque[T] = deque()

    def enqueue(self, item: T) -> None:
        self._items.append(item)

    def dequeue(self) -> T:
        if not self._items:
            raise IndexError("dequeue from empty queue")
        return self._items.popleft()

    def __len__(self) -> int:
        return len(self._items)


@dataclass
class LinkedListNode(Generic[T]):
    value: T
    next: Optional[LinkedListNode[T]] = None


class LinkedList(Generic[T]):
    def __init__(self, values: Iterable[T] = ()) -> None:
        self.head: Optional[LinkedListNode[T]] = None
        for value in values:
            self.append(value)

    def prepend(self, value: T) -> None:
        self.head = LinkedListNode(value, self.head)

    def append(self, value: T) -> None:
        node = LinkedListNode(value)
        if self.head is None:
            self.head = node
            return

        current = self.head
        while current.next is not None:
            current = current.next
        current.next = node

    def delete(self, value: T) -> bool:
        previous: Optional[LinkedListNode[T]] = None
        current = self.head

        while current is not None:
            if current.value == value:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next
                return True
            previous, current = current, current.next
        return False

    def reverse(self) -> None:
        previous: Optional[LinkedListNode[T]] = None
        current = self.head

        while current is not None:
            next_node = current.next
            current.next = previous
            previous, current = current, next_node
        self.head = previous

    def __iter__(self) -> Iterator[T]:
        current = self.head
        while current is not None:
            yield current.value
            current = current.next


class HashTable(Generic[T]):
    """Small separate-chaining hash table for learning collision handling."""

    def __init__(self, bucket_count: int = 8) -> None:
        if bucket_count <= 0:
            raise ValueError("bucket_count must be positive")
        self._buckets: list[list[tuple[str, T]]] = [
            [] for _ in range(bucket_count)
        ]

    def _bucket(self, key: str) -> list[tuple[str, T]]:
        return self._buckets[hash(key) % len(self._buckets)]

    def set(self, key: str, value: T) -> None:
        bucket = self._bucket(key)
        for index, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[index] = (key, value)
                return
        bucket.append((key, value))

    def get(self, key: str) -> T:
        for existing_key, value in self._bucket(key):
            if existing_key == key:
                return value
        raise KeyError(key)

    def delete(self, key: str) -> bool:
        bucket = self._bucket(key)
        for index, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                del bucket[index]
                return True
        return False


@dataclass
class TreeNode(Generic[T]):
    value: T
    children: list[TreeNode[T]] = field(default_factory=list)


def level_order(root: Optional[TreeNode[T]]) -> list[T]:
    """Traverse a general hierarchy one level at a time."""
    if root is None:
        return []
    queue = deque([root])
    order: list[T] = []
    while queue:
        node = queue.popleft()
        order.append(node.value)
        queue.extend(node.children)
    return order


@dataclass
class BinaryTreeNode(Generic[T]):
    value: T
    left: Optional[BinaryTreeNode[T]] = None
    right: Optional[BinaryTreeNode[T]] = None


def preorder(root: Optional[BinaryTreeNode[T]]) -> list[T]:
    if root is None:
        return []
    return [root.value, *preorder(root.left), *preorder(root.right)]


def inorder(root: Optional[BinaryTreeNode[T]]) -> list[T]:
    if root is None:
        return []
    return [*inorder(root.left), root.value, *inorder(root.right)]


def postorder(root: Optional[BinaryTreeNode[T]]) -> list[T]:
    if root is None:
        return []
    return [*postorder(root.left), *postorder(root.right), root.value]


class BinarySearchTree:
    def __init__(self) -> None:
        self.root: Optional[BinaryTreeNode[int]] = None

    def insert(self, value: int) -> None:
        if self.root is None:
            self.root = BinaryTreeNode(value)
            return

        current = self.root
        while True:
            if value == current.value:
                return
            if value < current.value:
                if current.left is None:
                    current.left = BinaryTreeNode(value)
                    return
                current = current.left
            else:
                if current.right is None:
                    current.right = BinaryTreeNode(value)
                    return
                current = current.right

    def contains(self, value: int) -> bool:
        current = self.root
        while current is not None:
            if value == current.value:
                return True
            current = current.left if value < current.value else current.right
        return False


@dataclass
class AVLNode:
    value: int
    left: Optional[AVLNode] = None
    right: Optional[AVLNode] = None
    height: int = 1


class AVLTree:
    def __init__(self) -> None:
        self.root: Optional[AVLNode] = None

    @staticmethod
    def _height(node: Optional[AVLNode]) -> int:
        return node.height if node is not None else 0

    @classmethod
    def _update_height(cls, node: AVLNode) -> None:
        node.height = 1 + max(cls._height(node.left), cls._height(node.right))

    @classmethod
    def _rotate_right(cls, root: AVLNode) -> AVLNode:
        new_root = root.left
        if new_root is None:
            return root
        transferred = new_root.right
        new_root.right = root
        root.left = transferred
        cls._update_height(root)
        cls._update_height(new_root)
        return new_root

    @classmethod
    def _rotate_left(cls, root: AVLNode) -> AVLNode:
        new_root = root.right
        if new_root is None:
            return root
        transferred = new_root.left
        new_root.left = root
        root.right = transferred
        cls._update_height(root)
        cls._update_height(new_root)
        return new_root

    @classmethod
    def _insert(cls, node: Optional[AVLNode], value: int) -> AVLNode:
        if node is None:
            return AVLNode(value)
        if value < node.value:
            node.left = cls._insert(node.left, value)
        elif value > node.value:
            node.right = cls._insert(node.right, value)
        else:
            return node

        cls._update_height(node)
        balance = cls._height(node.left) - cls._height(node.right)

        if balance > 1 and node.left is not None:
            if value > node.left.value:
                node.left = cls._rotate_left(node.left)
            return cls._rotate_right(node)
        if balance < -1 and node.right is not None:
            if value < node.right.value:
                node.right = cls._rotate_right(node.right)
            return cls._rotate_left(node)
        return node

    def insert(self, value: int) -> None:
        self.root = self._insert(self.root, value)

    def contains(self, value: int) -> bool:
        current = self.root
        while current is not None:
            if value == current.value:
                return True
            current = current.left if value < current.value else current.right
        return False


class Graph:
    def __init__(self) -> None:
        self._neighbors: dict[str, set[str]] = {}

    def add_edge(self, source: str, target: str, *, directed: bool = False) -> None:
        self._neighbors.setdefault(source, set()).add(target)
        self._neighbors.setdefault(target, set())
        if not directed:
            self._neighbors[target].add(source)

    def bfs(self, start: str) -> list[str]:
        if start not in self._neighbors:
            return []
        queue = deque([start])
        visited = {start}
        order: list[str] = []

        while queue:
            node = queue.popleft()
            order.append(node)
            for neighbor in sorted(self._neighbors[node]):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return order

    def dfs(self, start: str) -> list[str]:
        if start not in self._neighbors:
            return []
        stack = [start]
        visited: set[str] = set()
        order: list[str] = []

        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            order.append(node)
            stack.extend(sorted(self._neighbors[node], reverse=True))
        return order

    def shortest_path(self, start: str, target: str) -> list[str]:
        if start not in self._neighbors or target not in self._neighbors:
            return []
        queue = deque([(start, [start])])
        visited = {start}

        while queue:
            node, path = queue.popleft()
            if node == target:
                return path
            for neighbor in sorted(self._neighbors[node]):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, [*path, neighbor]))
        return []


def linear_search(values: list[int], target: int) -> int:
    for index, value in enumerate(values):
        if value == target:
            return index
    return -1


def binary_search(values: list[int], target: int) -> int:
    low, high = 0, len(values) - 1
    while low <= high:
        middle = (low + high) // 2
        if values[middle] == target:
            return middle
        if values[middle] < target:
            low = middle + 1
        else:
            high = middle - 1
    return -1


def bubble_sort(values: list[int]) -> list[int]:
    result = values.copy()
    for end in range(len(result) - 1, 0, -1):
        swapped = False
        for index in range(end):
            if result[index] > result[index + 1]:
                result[index], result[index + 1] = result[index + 1], result[index]
                swapped = True
        if not swapped:
            break
    return result


def selection_sort(values: list[int]) -> list[int]:
    result = values.copy()
    for start in range(len(result)):
        smallest = min(range(start, len(result)), key=result.__getitem__)
        result[start], result[smallest] = result[smallest], result[start]
    return result


def insertion_sort(values: list[int]) -> list[int]:
    result = values.copy()
    for index in range(1, len(result)):
        value = result[index]
        position = index - 1
        while position >= 0 and result[position] > value:
            result[position + 1] = result[position]
            position -= 1
        result[position + 1] = value
    return result


def quick_sort(values: list[int]) -> list[int]:
    if len(values) <= 1:
        return values.copy()
    pivot = values[len(values) // 2]
    lower = [value for value in values if value < pivot]
    equal = [value for value in values if value == pivot]
    higher = [value for value in values if value > pivot]
    return [*quick_sort(lower), *equal, *quick_sort(higher)]


def counting_sort(values: list[int]) -> list[int]:
    if not values:
        return []
    minimum, maximum = min(values), max(values)
    counts = [0] * (maximum - minimum + 1)
    for value in values:
        counts[value - minimum] += 1
    return [
        value
        for offset, count in enumerate(counts)
        for value in [offset + minimum] * count
    ]


def radix_sort(values: list[int]) -> list[int]:
    if any(value < 0 for value in values):
        raise ValueError("radix_sort accepts only non-negative integers")
    result = values.copy()
    exponent = 1
    maximum = max(result, default=0)

    while maximum // exponent > 0:
        buckets: list[list[int]] = [[] for _ in range(10)]
        for value in result:
            buckets[(value // exponent) % 10].append(value)
        result = [value for bucket in buckets for value in bucket]
        exponent *= 10
    return result


def merge_sort(values: list[int]) -> list[int]:
    if len(values) <= 1:
        return values.copy()
    middle = len(values) // 2
    left = merge_sort(values[:middle])
    right = merge_sort(values[middle:])
    merged: list[int] = []
    left_index = right_index = 0

    while left_index < len(left) and right_index < len(right):
        if left[left_index] <= right[right_index]:
            merged.append(left[left_index])
            left_index += 1
        else:
            merged.append(right[right_index])
            right_index += 1
    return [*merged, *left[left_index:], *right[right_index:]]


def top_k_retrieval(results: Iterable[tuple[str, float]], k: int) -> list[tuple[str, float]]:
    """Return the k highest-scoring (document_id, score) pairs."""
    if k < 0:
        raise ValueError("k must be non-negative")
    return heapq.nlargest(k, results, key=lambda result: result[1])


def topological_order(dependencies: dict[str, set[str]]) -> list[str]:
    """Return dependency-first order or raise when a workflow has a cycle."""
    all_nodes = set(dependencies)
    for required_nodes in dependencies.values():
        all_nodes.update(required_nodes)

    remaining = {node: set(dependencies.get(node, set())) for node in all_nodes}
    ready = [node for node, required in remaining.items() if not required]
    heapq.heapify(ready)
    order: list[str] = []

    while ready:
        node = heapq.heappop(ready)
        order.append(node)
        for candidate in sorted(remaining):
            if node in remaining[candidate]:
                remaining[candidate].remove(node)
                if not remaining[candidate]:
                    heapq.heappush(ready, candidate)

    if len(order) != len(all_nodes):
        raise ValueError("workflow contains a dependency cycle")
    return order


def run_demo() -> None:
    values = [42, 7, 19, 7, 3, 88]
    sorting_algorithms = [
        bubble_sort,
        selection_sort,
        insertion_sort,
        quick_sort,
        counting_sort,
        radix_sort,
        merge_sort,
    ]
    for algorithm in sorting_algorithms:
        assert algorithm(values) == sorted(values)

    permissions = Graph()
    permissions.add_edge("engineer", "support-kb")
    permissions.add_edge("engineer", "incident-runbook")
    permissions.add_edge("support-kb", "billing-policy")

    ranked = top_k_retrieval(
        [("billing-policy", 0.82), ("api-auth", 0.91), ("old-faq", 0.44)],
        k=2,
    )
    workflow = topological_order(
        {
            "retrieve": {"authenticate"},
            "draft": {"retrieve"},
            "respond": {"draft", "policy_check"},
            "policy_check": {"authenticate"},
        }
    )

    print("sorted:", merge_sort(values))
    print("reachable permissions:", permissions.bfs("engineer"))
    print("top retrieval results:", ranked)
    print("valid workflow order:", workflow)
    print("All DSA demo checks passed.")


if __name__ == "__main__":
    run_demo()
