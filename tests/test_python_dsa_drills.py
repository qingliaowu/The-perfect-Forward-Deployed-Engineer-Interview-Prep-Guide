import unittest

from python_dsa_drills import (
    AVLTree,
    BinarySearchTree,
    BinaryTreeNode,
    Graph,
    HashTable,
    LinkedList,
    Queue,
    Stack,
    TreeNode,
    binary_search,
    bubble_sort,
    counting_sort,
    inorder,
    insertion_sort,
    level_order,
    linear_search,
    merge_sort,
    postorder,
    preorder,
    quick_sort,
    radix_sort,
    selection_sort,
    top_k_retrieval,
    topological_order,
)


class CollectionTests(unittest.TestCase):
    def test_stack_is_last_in_first_out(self) -> None:
        stack = Stack[str]()
        stack.push("retrieve")
        stack.push("draft")
        self.assertEqual(stack.peek(), "draft")
        self.assertEqual(stack.pop(), "draft")
        self.assertEqual(stack.pop(), "retrieve")
        with self.assertRaises(IndexError):
            stack.pop()

    def test_queue_is_first_in_first_out(self) -> None:
        queue = Queue[str]()
        queue.enqueue("ticket-1")
        queue.enqueue("ticket-2")
        self.assertEqual(queue.dequeue(), "ticket-1")
        self.assertEqual(queue.dequeue(), "ticket-2")

    def test_linked_list_update_and_reverse(self) -> None:
        linked = LinkedList(["a", "b", "c"])
        linked.prepend("start")
        self.assertTrue(linked.delete("b"))
        self.assertFalse(linked.delete("missing"))
        linked.reverse()
        self.assertEqual(list(linked), ["c", "a", "start"])

    def test_hash_table_create_update_delete(self) -> None:
        table = HashTable[int](bucket_count=1)
        table.set("customer-a", 10)
        table.set("customer-b", 20)
        table.set("customer-a", 30)
        self.assertEqual(table.get("customer-a"), 30)
        self.assertTrue(table.delete("customer-b"))
        with self.assertRaises(KeyError):
            table.get("customer-b")


class TreeAndGraphTests(unittest.TestCase):
    def test_general_tree_level_order(self) -> None:
        root = TreeNode(
            "company",
            [
                TreeNode("engineering", [TreeNode("platform")]),
                TreeNode("customer-success"),
            ],
        )
        self.assertEqual(
            level_order(root),
            ["company", "engineering", "customer-success", "platform"],
        )

    def test_binary_tree_traversals(self) -> None:
        root = BinaryTreeNode(
            4,
            left=BinaryTreeNode(2, BinaryTreeNode(1), BinaryTreeNode(3)),
            right=BinaryTreeNode(6),
        )
        self.assertEqual(preorder(root), [4, 2, 1, 3, 6])
        self.assertEqual(inorder(root), [1, 2, 3, 4, 6])
        self.assertEqual(postorder(root), [1, 3, 2, 6, 4])

    def test_binary_search_tree(self) -> None:
        tree = BinarySearchTree()
        for value in [8, 3, 10, 1, 6, 14]:
            tree.insert(value)
        self.assertTrue(tree.contains(6))
        self.assertFalse(tree.contains(9))
        self.assertEqual(inorder(tree.root), [1, 3, 6, 8, 10, 14])

    def test_avl_tree_balances_sorted_input(self) -> None:
        tree = AVLTree()
        for value in [10, 20, 30, 40, 50, 25]:
            tree.insert(value)
        self.assertIsNotNone(tree.root)
        self.assertEqual(tree.root.value, 30)
        self.assertTrue(tree.contains(25))
        self.assertLessEqual(abs(tree._height(tree.root.left) - tree._height(tree.root.right)), 1)

    def test_graph_traversal_and_shortest_path(self) -> None:
        graph = Graph()
        graph.add_edge("user", "group-a")
        graph.add_edge("group-a", "doc-1")
        graph.add_edge("user", "group-b")
        graph.add_edge("group-b", "doc-2")
        self.assertEqual(graph.bfs("user"), ["user", "group-a", "group-b", "doc-1", "doc-2"])
        self.assertEqual(graph.dfs("user"), ["user", "group-a", "doc-1", "group-b", "doc-2"])
        self.assertEqual(graph.shortest_path("user", "doc-2"), ["user", "group-b", "doc-2"])
        self.assertEqual(graph.bfs("missing"), [])


class AlgorithmTests(unittest.TestCase):
    def test_search(self) -> None:
        values = [2, 4, 6, 8, 10]
        self.assertEqual(linear_search(values, 6), 2)
        self.assertEqual(binary_search(values, 10), 4)
        self.assertEqual(binary_search(values, 7), -1)

    def test_all_sorting_algorithms(self) -> None:
        cases = [[], [1], [3, 1, 2], [5, 5, 1, 0], [9, 3, 7, 2, 8]]
        algorithms = [
            bubble_sort,
            selection_sort,
            insertion_sort,
            quick_sort,
            counting_sort,
            radix_sort,
            merge_sort,
        ]
        for values in cases:
            for algorithm in algorithms:
                with self.subTest(values=values, algorithm=algorithm.__name__):
                    self.assertEqual(algorithm(values), sorted(values))

    def test_negative_sorting_values(self) -> None:
        values = [3, -4, 0, -1]
        self.assertEqual(counting_sort(values), [-4, -1, 0, 3])
        with self.assertRaises(ValueError):
            radix_sort(values)

    def test_top_k_retrieval(self) -> None:
        results = [("a", 0.2), ("b", 0.9), ("c", 0.7)]
        self.assertEqual(top_k_retrieval(results, 2), [("b", 0.9), ("c", 0.7)])
        self.assertEqual(top_k_retrieval(results, 0), [])

    def test_topological_order_and_cycle_detection(self) -> None:
        dependencies = {
            "retrieve": {"authenticate"},
            "answer": {"retrieve", "policy"},
            "policy": {"authenticate"},
        }
        order = topological_order(dependencies)
        positions = {node: index for index, node in enumerate(order)}
        for node, required_nodes in dependencies.items():
            for required in required_nodes:
                self.assertLess(positions[required], positions[node])

        with self.assertRaises(ValueError):
            topological_order({"a": {"b"}, "b": {"a"}})


if __name__ == "__main__":
    unittest.main()
