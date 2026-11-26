from random import Random, randint

N = 10007                 
MAD_A, MAD_B = 3, 5       

LINEAR, QUADRATIC = 0, 1
EMPTY, ACTIVE, DELETED = 0, 1, 2

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True

def next_prime(n: int) -> int:
    while not is_prime(n):
        n += 1
    return n

P = next_prime(N * 10 + 7) 

def poly_hash(key: str, a: int) -> int:
    h = 0
    for ch in key:
        h = h * a + ord(ch)
    return h

def mad_index(k: int) -> int:
    return ((MAD_A * k + MAD_B) % P) % N

def div_index(k: int) -> int:
    return k % N

def generate_isbns(n: int, seed: int):
    rng = Random(seed)
    seen, out = [], []       
    while len(out) < n:
        d = [str(randint(0, 9)) for _ in range(8)]
        s = "978-" + "".join(d[0:3]) + "-" + "".join(d[3:8]) + "-" + str(randint(0, 9))
        if s not in seen:
            seen.append(s)
            out.append(s)
    return out

def collisions_for(keys, a: int, use_mad: bool) -> int:
    buckets = [0] * N
    for key in keys:
        h = poly_hash(key, a)
        idx = mad_index(h) if use_mad else div_index(h)
        buckets[idx] += 1
    return sum(c - 1 for c in buckets if c > 1)

def separate_chaining_stats(keys):
    table = [[] for _ in range(N)]
    for key in keys:
        table[mad_index(poly_hash(key, 37))].append(key)
    max_chain = max((len(c) for c in table), default=0)
    collisions = sum(len(c) - 1 for c in table if len(c) > 1)
    avg = len(keys) / N
    return avg, max_chain, collisions

def build_open_addressing(keys, mode, lambda_target):
    target = int(lambda_target * N)
    probe_limit = N // 2 if mode == QUADRATIC else N
    data = [""] * N
    status = [EMPTY] * N
    probe_sum, probe_cnt = 0, 0
    for i in range(target):
        idx = mad_index(poly_hash(keys[i], 37))
        probes = 1
        placed = False
        for step in range(1, probe_limit + 1):
            if status[idx] in (EMPTY, DELETED):
                data[idx] = keys[i]
                status[idx] = ACTIVE
                probe_sum += probes
                probe_cnt += 1
                placed = True
                break
            idx = (idx + 1) % N if mode == LINEAR else (idx + 2 * step - 1) % N
            probes += 1
        if not placed:
            pass  
    max_cluster = 0
    cur = 0
    for i in range(2 * N):
        if status[i % N] == ACTIVE:
            cur += 1
            max_cluster = max(max_cluster, cur)
            if max_cluster >= N:
                break
        else:
            cur = 0
    avg = probe_sum / probe_cnt if probe_cnt else 0.0
    return avg, max_cluster, data, status

def search_avg_probes(keys, mode, lambda_target) -> float:
    _, _, data, status = build_open_addressing(keys, mode, lambda_target)
    target = int(lambda_target * N)
    rng = Random(4242)
    probe_sum = 0
    for _ in range(1000):
        key = keys[rng.randrange(target)]
        idx = mad_index(poly_hash(key, 37))
        probes = 1
        limit = N // 2 if mode == QUADRATIC else N
        for step in range(1, limit + 1):
            if status[idx] == EMPTY:
                break                      
            if status[idx] == ACTIVE and data[idx] == key:
                break                       
            idx = (idx + 1) % N if mode == LINEAR else (idx + 2 * step - 1) % N
            probes += 1
        probe_sum += probes
    return probe_sum / 1000.0

def search_avg_probes_sc(keys, lambda_target) -> float:
    table = [[] for _ in range(N)]
    target = int(lambda_target * N)
    for i in range(target):
        table[mad_index(poly_hash(keys[i], 37))].append(keys[i])
    rng = Random(4242)
    probe_sum = 0
    for _ in range(1000):
        key = keys[rng.randrange(target)]
        idx = mad_index(poly_hash(key, 37))
        comparisons = 0
        for entry in table[idx]:
            comparisons += 1
            if entry == key:
                break
        probe_sum += 1 + comparisons   
    return probe_sum / 1000.0

def main():
    keys_all = generate_isbns(10000, 42)
    keys = keys_all[:5000]
    print("unikal acar sayi: %d (seed=42; ilk 5000 analizde)" % len(keys_all))

    print("\n[A] Polinom sabiti kolliziya analizi (5000 acar, N=%d)" % N)
    for a in (1, 37):
        c_div = collisions_for(keys, a, use_mad=False)
        c_mad = collisions_for(keys, a, use_mad=True)
        print("  a=%d: sade bolme kolliziyasi = %d, MAD kolliziyasi = %d" % (a, c_div, c_mad))

    avg, mx, coll = separate_chaining_stats(keys)
    print("\n[B] Separate Chaining (5000 acar, lambda=0.50): orta zəncir=%.5f, "
          "maks zəncir=%d, kolliziya=%d" % (avg, mx, coll))

    print("\n[C] Orta axtarış probe sayı (MAD, N=%d)" % N)
    print("lambda | SeparateChaining | LinearProbing | QuadraticProbing | "
          "Lin.maksKlaster | Quad.maksKlaster")
    for lam in (0.25, 0.50, 0.75, 0.90):
        lin_avg, lin_mc, _, _ = build_open_addressing(keys_all, LINEAR, lam)
        quad_avg, quad_mc, _, _ = build_open_addressing(keys_all, QUADRATIC, lam)
        print("%.2f | %.3f | %.3f | %.3f | %d | %d"
              % (lam,
                 search_avg_probes_sc(keys_all, lam),
                 search_avg_probes(keys_all, LINEAR, lam),
                 search_avg_probes(keys_all, QUADRATIC, lam),
                 lin_mc, quad_mc))

    print("\n[D] Insert-time probe ortalamaları (lambda=0.90):")
    lin_avg, lin_mc, _, _ = build_open_addressing(keys_all, LINEAR, 0.90)
    quad_avg, quad_mc, _, _ = build_open_addressing(keys_all, QUADRATIC, 0.90)
    print("  Linear: avgProbes=%.5f, maxCluster=%d" % (lin_avg, lin_mc))
    print("  Quadratic: avgProbes=%.5f, maxCluster=%d" % (quad_avg, quad_mc))


if __name__ == "__main__":
    main()
