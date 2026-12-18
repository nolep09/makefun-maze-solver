"""Fastest maze shortest-path solver (Python 3.13, stdlib only).

Reads the single file in /input, which holds one or more grid mazes
separated by exactly one empty line, and writes one answer per maze to
/output/<id>.out: the number of moves in a shortest S->E path, or -1.

Method: bidirectional BFS on a wall-padded byte grid. Padding removes
every edge check from the inner loop (neighbours are always +-1 and
+-(width+2)), frontiers are plain lists expanded level by level, and
the smaller frontier is always expanded next, so the search meets in
the middle after touching roughly half the cells a one-way BFS would.
"""

import os


def solve(maze: bytes) -> int:
    rows = maze.split(b"\n")
    width = len(rows[0])
    stride = width + 2
    wall_row = b"#" * stride
    grid = b"".join(
        [wall_row] + [b"#" + row + b"#" for row in rows] + [wall_row]
    )
    start = grid.index(83)  # 'S'
    goal = grid.index(69)  # 'E'
    if abs(start - goal) == 1 or abs(start - goal) == stride:
        return 1

    size = len(grid)
    # Plain lists beat array('i') here: indexing returns a Python int
    # either way, and list stores skip the C conversion on every access.
    dist_a = [-1] * size
    dist_b = [-1] * size
    dist_a[start] = 0
    dist_b[goal] = 0
    front_a = [start]
    front_b = [goal]
    depth_a = 0
    depth_b = 0
    best = -1

    while front_a and front_b:
        # Expand the smaller frontier one whole level.
        if len(front_a) <= len(front_b):
            depth_a += 1
            nxt = []
            append = nxt.append
            for pos in front_a:
                for nb in (pos - 1, pos + 1, pos - stride, pos + stride):
                    if grid[nb] != 35 and dist_a[nb] < 0:  # not '#'
                        dist_a[nb] = depth_a
                        other = dist_b[nb]
                        if other >= 0:
                            total = depth_a + other
                            if best < 0 or total < best:
                                best = total
                        append(nb)
            front_a = nxt
        else:
            depth_b += 1
            nxt = []
            append = nxt.append
            for pos in front_b:
                for nb in (pos - 1, pos + 1, pos - stride, pos + stride):
                    if grid[nb] != 35 and dist_b[nb] < 0:
                        dist_b[nb] = depth_b
                        other = dist_a[nb]
                        if other >= 0:
                            total = depth_b + other
                            if best < 0 or total < best:
                                best = total
                        append(nb)
            front_b = nxt
        # Once the two search depths can no longer beat the best meeting
        # point found, that meeting point is a shortest path.
        if best >= 0 and depth_a + depth_b >= best:
            return best
    return best


def main() -> None:
    names = os.listdir("/input")
    name = names[0]
    with open(os.path.join("/input", name), "rb") as fh:
        data = fh.read().strip(b"\n")
    answers = [str(solve(maze)) for maze in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
