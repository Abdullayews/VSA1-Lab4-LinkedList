LINEAR = 0
QUADRATIC = 1

EMPTY = 0      
ACTIVE = 1     
DELETED = 2    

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

class OpenAddressingHash:

    def __init__(self, mode: int, initial_size: int = 11):
        self._n = next_prime(initial_size)   
        self._mode = mode                   
        self._used = 0
        self._data = [""] * self._n          
        self._status = [EMPTY] * self._n    

    @staticmethod
    def poly_hash_code(key: str, a: int = 37) -> int:
        h = 0
        for ch in key:
            h = h * a + ord(ch)
        return h

    def home_index(self, key: str) -> int:
        return self.poly_hash_code(key, 37) % self._n

    def _probe_limit(self) -> int:
        return self._n // 2 if self._mode == QUADRATIC else self._n

    def insert(self, ip: str) -> bool:
        if self.load_factor() > 0.5:
            self._rehash(next_prime(2 * self._n))
        idx = self.home_index(ip)
        for i in range(1, self._probe_limit() + 1):
            if self._status[idx] in (EMPTY, DELETED):
                self._data[idx] = ip
                self._status[idx] = ACTIVE
                self._used += 1
                return True
            if self._status[idx] == ACTIVE and self._data[idx] == ip:
                return False  
            idx = self._next_index(idx, i)
        self._rehash(next_prime(2 * self._n))
        return self.insert(ip)

    def contains(self, ip: str, probes_out=None) -> bool:
        idx = self.home_index(ip)
        probes = 1
        for i in range(1, self._probe_limit() + 1):
            if self._status[idx] == EMPTY:
                break                          
            if self._status[idx] == ACTIVE and self._data[idx] == ip:
                break                        
            idx = self._next_index(idx, i)
            probes += 1
        if probes_out is not None:
            probes_out.append(probes)
        return self._status[idx] == ACTIVE and self._data[idx] == ip

    def remove(self, ip: str) -> bool:
        idx = self.home_index(ip)
        for i in range(1, self._probe_limit() + 1):
            if self._status[idx] == EMPTY:
                return False
            if self._status[idx] == ACTIVE and self._data[idx] == ip:
                self._status[idx] = DELETED
                self._data[idx] = ""
                self._used -= 1
                return True
            idx = self._next_index(idx, i)
        return False

    def load_factor(self) -> float:
        return self._used / self._n

    def table_size(self) -> int:
        return self._n

    def size(self) -> int:
        return self._used

    def deleted_count(self) -> int:
        return sum(1 for s in self._status if s == DELETED)

    def max_cluster(self) -> int:
        best = cur = 0
        for i in range(2 * self._n):
            if self._status[i % self._n] == ACTIVE:
                cur += 1
                if cur > best:
                    best = cur
                if best >= self._n:
                    break
            else:
                cur = 0
        return best

    def _next_index(self, idx: int, i: int) -> int:
        if self._mode == LINEAR:
            return (idx + 1) % self._n
        return (idx + 2 * i - 1) % self._n

    def _rehash(self, new_n: int):
        old_data, old_status = self._data, self._status
        self._n = new_n
        self._used = 0
        self._data = [""] * new_n
        self._status = [EMPTY] * new_n
        for datum, st in zip(old_data, old_status):
            if st == ACTIVE:
                self.insert(datum)

def random_ip(rng) -> str:
    from random import randint
    return "%d.%d.%d.%d" % (randint(0, 255), randint(0, 255),
                            randint(0, 255), randint(0, 255))

def main():
    import random
    print("=== Tapshiriq 2: Open Addressing (Firewall) ===")
    for mode, name in ((LINEAR, "LINEAR"), (QUADRATIC, "QUADRATIC")):
        fw = OpenAddressingHash(mode, 101)
        rng = random.Random(42)
        ips = []
        for i in range(40):
            ip = random_ip(rng)
            while ip in ips:
                ip = random_ip(rng)
            ips.append(ip)
            fw.insert(ip)
        print("%s: inserted 40, size=%d, tableSize=%d, loadFactor=%.6f"
              % (name, fw.size(), fw.table_size(), fw.load_factor()))

        probes = []
        ok = fw.contains(ips[7], probes)
        print("  contains(ips[7]) -> %s probes=%d" % (ok, probes[0]))

        fw.remove(ips[7])
        probes.clear()
        ok2 = fw.contains(ips[7], probes)
        print("  remove-dan sonra contains(ips[7]) -> %s (DELETED=%d xana, probes=%d)"
              % (ok2, fw.deleted_count(), probes[0]))

        fw.insert("10.0.0.99")
        probes.clear()
        ok3 = fw.contains("10.0.0.99", probes)
        print("  DELETED xanaya insert sonrasi contains('10.0.0.99') -> %s" % ok3)

        assert ok and not ok2 and ok3

    print("\nTest OK.")


if __name__ == "__main__":
    main()
