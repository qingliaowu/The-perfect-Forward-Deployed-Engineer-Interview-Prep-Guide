# Python Data Structures and Algorithms

Use the [W3Schools DSA with Python tutorial](https://www.w3schools.com/python/python_dsa.asp) as the reading sequence, then use this track to convert each concept into interview-ready code and Customer-Facing AI Engineering judgment.

The goal is not to memorize implementations. You should be able to select a suitable structure, explain its complexity, write a clear solution in Python 3, test edge cases, and connect the algorithm to a real customer or AI system.

## Run the Practice Suite

```bash
python3 python_dsa_drills.py
python3 -m unittest discover -s tests -p 'test_python_dsa_drills.py' -v
```

Study each implementation in `python_dsa_drills.py`, hide it, rewrite it from memory, and then extend its tests in `tests/test_python_dsa_drills.py`.

## Topic Map

| Topic | Core idea | Customer-Facing AI example |
| --- | --- | --- |
| Lists and arrays | Ordered, indexed data | Model outputs, event batches, retrieved chunks |
| Stack | Last in, first out | Undo history, nested tool calls, expression parsing |
| Queue | First in, first out | Ticket intake, evaluation jobs, model request buffering |
| Linked list | Nodes connected by references | Stream or workflow history; mostly an interview concept in Python |
| Hash table | Expected constant-time lookup | Customer configuration, feature flags, event aggregation |
| Tree | Hierarchical relationships | Product taxonomy, organization hierarchy, document sections |
| Binary tree | At most two children | Decision flows and recursive traversal practice |
| Binary search tree | Ordered binary tree | Ordered lookup and range queries |
| AVL tree | Self-balancing BST | Why balanced indexes protect predictable lookup time |
| Graph | Nodes and relationships | Identity permissions, data lineage, agent tool dependencies |
| Linear search | Scan every item | Small or unsorted result sets |
| Binary search | Halve a sorted search space | Threshold lookup, version/timestamp search |
| Elementary sorts | Learn invariants and trade-offs | Explain why production Python normally uses `sorted()` |
| Merge/quick/radix/counting sort | Different time/space constraints | Ranking, batching, bounded integer scores |

## Complexity You Must Explain

| Operation | Typical time | Important caveat |
| --- | --- | --- |
| List index | `O(1)` | Insert/delete near the front is `O(n)` |
| Stack push/pop at end | `O(1)` amortized | Use a list; do not pop from index 0 |
| Queue append/popleft | `O(1)` | Use `collections.deque` |
| Dict/set lookup | `O(1)` expected | Hash collisions can degrade performance |
| Balanced BST lookup | `O(log n)` | An unbalanced BST can become `O(n)` |
| Graph BFS/DFS | `O(V + E)` | Memory depends on graph shape |
| Linear search | `O(n)` | Works without sorted input |
| Binary search | `O(log n)` | Requires sorted, indexable input |
| Python `sorted()` | `O(n log n)` worst case | Stable and preferred in production |

Always state what `n`, `V`, and `E` represent. Complexity without defined inputs is incomplete communication.

## Seven-Day DSA Sprint

### Day 1: Python Collections and Hashing

- Review lists, tuples, sets, and dictionaries.
- Implement event counting and deduplication.
- Solve two-sum, valid anagram, and group-by-key.
- Explain why a dictionary is usually better than a custom hash table in production Python.

### Day 2: Stacks, Queues, and Linked Lists

- Implement stack and queue operations.
- Reverse a linked list and detect a cycle.
- Solve valid parentheses and moving-window request processing.
- Discuss backpressure and retries in a model request queue.

### Day 3: Search and Sort

- Implement linear and binary search.
- Trace each sorting algorithm on paper.
- Compare stable sorting, in-place sorting, and extra memory.
- Use `sorted(items, key=...)` for a realistic ticket-ranking task.

### Day 4: Trees

- Implement preorder, inorder, and postorder traversal.
- Build and query a binary search tree.
- Explain how a sorted insertion sequence can break an ordinary BST.
- Trace AVL rotations and connect balanced trees to database indexes.

### Day 5: Graphs

- Implement BFS and DFS.
- Find the shortest path in an unweighted graph.
- Implement topological ordering and detect a dependency cycle.
- Model users, groups, and documents as a permission graph.

### Day 6: Interview Patterns

- Hash map counting.
- Two pointers and sliding window.
- Heap-based top-k.
- BFS/DFS.
- Intervals.
- Binary search on an answer.
- Topological sort.

Complete four medium problems. For each one, say the brute-force approach, improve it, define complexity, and test empty, singleton, duplicate, and malformed inputs.

### Day 7: Customer-Facing Mock

Use this prompt:

```text
A customer sends thousands of support events. Return the highest-priority cases,
preserve tenant permissions, process dependencies in a valid order, and explain
how the design changes at 100 times the traffic.
```

Spend 45 minutes coding and 15 minutes explaining:

- assumptions and clarifying questions
- chosen data structures
- time and space complexity
- production observability
- customer data and permission risks
- how you would test and roll out the solution

## Interview Method

For every coding problem:

1. Restate the goal and confirm input/output examples.
2. Ask about input size, duplicates, ordering, invalid data, and memory limits.
3. Describe a correct baseline before optimizing.
4. Name the data structure and why it fits.
5. Write small, readable functions with meaningful names.
6. Test normal and edge cases aloud.
7. State time and space complexity.
8. Connect the solution to production concerns only after correctness is clear.

## Role-Relevant Practice Problems

### Retrieval and Ranking

- Return the top `k` documents by relevance score.
- Deduplicate chunks while preserving the highest score.
- Merge overlapping citation spans.
- Find the first score below a confidence threshold in sorted results.

### Agents and Workflows

- Order tools from their dependencies.
- Detect a cycle in an agent workflow.
- Use a queue for tasks and a set for idempotency keys.
- Use a stack to validate nested tool-call traces.

### Enterprise Data and Permissions

- Traverse a user-group-document permission graph.
- Find all resources reachable by a role.
- Detect an unexpected cross-tenant edge.
- Explain why traversal must enforce authorization at every step.

### Customer Operations

- Rank tickets by severity, account impact, and age.
- Compute the busiest rolling time window.
- Group incidents by normalized signature.
- Find the shortest escalation path between two support teams.

## Readiness Bar

You are ready when you can:

- implement the listed structures and algorithms without copying
- choose Python built-ins when they are the engineering choice
- explain average and worst-case complexity
- recognize BFS, DFS, heap, hash map, interval, and binary-search patterns
- write tests before an interviewer asks for them
- translate an algorithm into a customer-facing AI use case
- distinguish interview implementations from production architecture
