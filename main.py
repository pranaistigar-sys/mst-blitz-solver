# Minimum spanning tree total weight, exact for weights below 2**62.
#
# Kruskal with the sort doing the heavy lifting in C: each edge is packed
# into one int, (weight << shift) | index, where shift is just wide enough
# to hold an edge index. Sorting those ints sorts by weight, the endpoints
# stay in two flat lists indexed by the low bits, and the union-find scan
# stops as soon as n - 1 edges are taken (dense graphs connect long before
# the heaviest edges are ever looked at). Loops need no special case: both
# ends find the same root, so they are never taken.
from os import environ, listdir


def main():
    input_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(entry for entry in listdir(input_dir) if entry.endswith(".in"))

    with open(input_dir + "/" + name, "rb") as handle:
        data = handle.read()

    # The first line alone decides two trivial shapes: one vertex is
    # connected with total 0, and fewer than n - 1 edges can never
    # connect n vertices.
    head = data.partition(b"\n")[0].split()
    n = int(head[0])
    m = int(head[1])

    if n == 1:
        answer = 0
    elif m < n - 1:
        answer = -1
    else:
        numbers = list(map(int, data.split()))
        us = numbers[2::3]
        vs = numbers[3::3]
        shift = (m - 1).bit_length()
        mask = (1 << shift) - 1
        edges = [(w << shift) | i for i, w in enumerate(numbers[4::3])]
        edges.sort()

        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        for edge in edges:
            index = edge & mask
            # Find both roots with path halving, inlined: a helper call
            # per edge would cost more than the find itself.
            root_u = us[index]
            while parent[root_u] != root_u:
                parent[root_u] = parent[parent[root_u]]
                root_u = parent[root_u]
            root_v = vs[index]
            while parent[root_v] != root_v:
                parent[root_v] = parent[parent[root_v]]
                root_v = parent[root_v]
            if root_u != root_v:
                if size[root_u] < size[root_v]:
                    root_u, root_v = root_v, root_u
                parent[root_v] = root_u
                size[root_u] += size[root_v]
                total += edge >> shift
                taken += 1
                if taken == need:
                    break
        answer = total if taken == need else -1

    with open(output_dir + "/" + name[:-3] + ".out", "w") as handle:
        handle.write(str(answer) + "\n")


main()
