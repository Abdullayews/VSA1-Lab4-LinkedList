from dataclasses import dataclass, field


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


@dataclass
class Book:
    isbn: str
    title: str
    author: str
    is_available: bool = True


class SeparateChainingHash:

    def __init__(self, initial_size: int = 11):
        self._n = next_prime(initial_size)
        self._p = next_prime(initial_size * 10 + 7)
        self._a = 37                                   # MAD sabiti a ∈ [1, p−1]
        self._b = 11                                   # MAD sabiti b ∈ [0, p−1]
        self._count = 0
        self._table = [[] for _ in range(self._n)]     # N zəncir (boş siyahılar)

    @staticmethod
    def poly_hash_code(key: str, a: int = 37) -> int:
        """Polinom həş kodu (Horner qaydası):
        k = s[0]*a^(n-1) + s[1]*a^(n-2) + ... + s[n-1]
        Python-da tam ədədlər lazım olduqda avtomatik böyüyür (daşma yoxdur),
        ona görə C++-dakı overflow problemi burada yaranmır.
        """
        h = 0
        for ch in key:
            h = h * a + ord(ch)
        return h

    def mad_index(self, k: int) -> int:
        """MAD sıxışdırma (Goodrich 10.2.2):
        h(k) = [(a·k + b) mod p] mod N
        """
        return ((self._a * k + self._b) % self._p) % self._n

    def div_index(self, k: int) -> int:
        """Sadə bölmə üsulu: h(k) = k mod N (müqayisə üçün)."""
        return k % self._n

    # ---------- əsas əməliyyatlar ----------
    def insert(self, book: Book) -> bool:
        """Kitabı kataloqa əlavə et. Dublikat → False. λ ≥ 1.0 → rehash."""
        k = self.poly_hash_code(book.isbn, 37)
        idx = self.mad_index(k)
        for existing in self._table[idx]:
            if existing.isbn == book.isbn:
                return False  # dublikat ISBN
        self._table[idx].append(book)
        self._count += 1
        if self.load_factor() >= 1.0:
            self._rehash(next_prime(2 * self._n))
        return True

    def remove(self, isbn: str) -> bool:
        """ISBN-ə görə silmə. λ < 0.25 → yarıya kiçilt (C-10.30)."""
        k = self.poly_hash_code(isbn, 37)
        idx = self.mad_index(k)
        chain = self._table[idx]
        for i, existing in enumerate(chain):
            if existing.isbn == isbn:
                chain.pop(i)
                self._count -= 1
                if self._n > 11 and self.load_factor() < 0.25:
                    self._rehash(max(11, next_prime(self._n // 2)))
                return True
        return False

    def find_by_isbn(self, isbn: str):
        """ISBN-ə görə axtarış → Book və ya None."""
        k = self.poly_hash_code(isbn, 37)
        idx = self.mad_index(k)
        for existing in self._table[idx]:
            if existing.isbn == isbn:
                return existing
        return None

    # ---------- statistika ----------
    def load_factor(self) -> float:
        return self._count / self._n if self._n else 0.0

    def table_size(self) -> int:
        return self._n

    def size(self) -> int:
        return self._count

    def chain_lengths(self):
        """Statistika üçün: hər xananın zəncir uzunluqları."""
        return [len(c) for c in self._table]

    # ---------- daxili ----------
    def _rehash(self, new_n: int):
        """Cədvəli new_n ölçüsünə köçür (bütün elementlər yenidən yerləşir)."""
        old_table = self._table
        self._n = new_n
        self._p = next_prime(new_n * 10 + 7)
        self._count = 0
        self._table = [[] for _ in range(new_n)]
        for chain in old_table:
            for book in chain:
                self.insert(book)


# ============================================================
# Test: kitabxana ssenarisi (C++ versiyası ilə eyni ssenari)
# ============================================================
def random_isbn(rng) -> str:
    """'978-xxx-xxxx-x' formatında ISBN (randint ilə)."""
    from random import randint
    digits = [str(randint(0, 9)) for _ in range(10)]
    return "978-" + "".join(digits[0:3]) + "-" + "".join(digits[3:7]) + "-" + digits[7]


def main():
    print("=== Tapshiriq 1: Separate Chaining + MAD (Kitabxana) ===")
    catalog = SeparateChainingHash(101)

    # 1) Polinom həş kodu yoxlaması (Horner, a=37)
    probe = "978-0262033848"
    print("poly_hash_code('%s', 37) = %d" % (probe, SeparateChainingHash.poly_hash_code(probe, 37)))

    # 2) 300 kitab əlavə et → λ ≥ 1.0 rehash tetiklenir
    import random
    rng = random.Random(42)
    isbns = []
    inserted = 0
    for i in range(300):
        isbn = random_isbn(rng)
        while isbn in isbns:            # unikallığı saxla
            isbn = random_isbn(rng)
        isbns.append(isbn)
        book = Book(isbn, "Testbook %d" % i, "Author %d" % (i % 12), True)
        if catalog.insert(book):
            inserted += 1
    print("inserted: %d, size: %d, tableSize (rehash sonrasi): %d, loadFactor: %.6f"
          % (inserted, catalog.size(), catalog.table_size(), catalog.load_factor()))

    # 3) Axtarış testi
    found = catalog.find_by_isbn(isbns[0])
    print("find_by_isbn(isbns[0]): %s" % ("TAPILDI (%s)" % found.title if found else "TAPILMADI"))
    assert found is not None

    # 4) Silmə + kiçiltmə (λ < 0.25) testi
    before_n = catalog.table_size()
    for isbn in isbns:
        catalog.remove(isbn)
    print("butun kitablar silindi; size: %d, tableSize: %d (kicilmeden evvel %d)"
          % (catalog.size(), catalog.table_size(), before_n))
    assert catalog.size() == 0

    # 5) Zəncir statistikası (qısa nümayiş)
    catalog2 = SeparateChainingHash(101)
    rng2 = random.Random(42)
    for i in range(50):
        catalog2.insert(Book(random_isbn(rng2), "B%d" % i, "A%d" % (i % 5), True))
    lens = catalog2.chain_lengths()
    print("50 kitab ucun: maks zəncir = %d, dolu xana = %d / %d"
          % (max(lens), sum(1 for l in lens if l > 0), catalog2.table_size()))

    print("\nTest OK.")


if __name__ == "__main__":
    main()
