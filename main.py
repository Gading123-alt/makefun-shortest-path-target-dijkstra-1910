import os
from heapq import heappop, heappush

in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
name = sorted(os.listdir(in_dir))[0]
with open(os.path.join(in_dir, name), "rb") as f:
    nums = list(map(int, f.read().split()))

n, m, q = nums[0], nums[1], nums[2]
adj = [[] for _ in range(n)]
end = 3 + 3 * m
for u, v, w in zip(nums[3:end:3], nums[4:end:3], nums[5:end:3]):
    if u != v:
        adj[u].append((v, w))
i = end

# Group unique queries by source; repeated pairs are answered once.
by_source = {}
order = []
for _ in range(q):
    s = nums[i]
    t = nums[i + 1]
    i += 2
    order.append((s, t))
    targets = by_source.get(s)
    if targets is None:
        by_source[s] = {t}
    else:
        targets.add(t)

INF = 1 << 62
answers = {}
push = heappush
pop = heappop
# Few sources: a fresh distance list beats tracking touched nodes.
# Many sources on a big graph: reuse one list and reset only touched nodes.
fresh = len(by_source) * n < 4000000
dist = [INF] * n

for s, targets in by_source.items():
    if s in targets:
        answers[(s, s)] = 0
        targets.discard(s)
        if not targets:
            continue
    remaining = len(targets)
    if fresh:
        dist = [INF] * n
        touched = None
    else:
        touched = [s]
    dist[s] = 0
    heap = [(0, s)]
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        if u in targets:
            answers[(s, u)] = d
            remaining -= 1
            if remaining == 0:
                break
        if touched is None:
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
        else:
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
    if touched is not None:
        for v in touched:
            dist[v] = INF
    for t in targets:
        if (s, t) not in answers:
            answers[(s, t)] = -1

os.makedirs(out_dir, exist_ok=True)
out_name = name.rsplit(".", 1)[0] + ".out" if "." in name else name + ".out"
path = os.path.join(out_dir, out_name)
with open(path, "w", encoding="utf-8") as f:
    f.write("\n".join(str(answers[pair]) for pair in order))
    f.write("\n")
os.chmod(path, 0o644)
