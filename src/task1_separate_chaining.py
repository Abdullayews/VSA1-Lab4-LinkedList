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
        self._a = 37                                  
        self._b = 11                                   
        self._count = 0
        self._table = [[] for _ in range(self._n)]     

    @staticmethod
    def poly_hash_code(key: str, a: int = 37) -> int:
        h = 0
        for ch in key:
            h = h * a + ord(ch)
        return h

    def mad_index(self, k: int) -> int:
        return ((self._a * k + self._b) % self._p) % self._n

    def div_index(self, k: int) -> int:
        return k % self._n

    def insert(self, book: Book) -> bool:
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
        k = self.poly_hash_code(isbn, 37)
        idx = self.mad_index(k)
        for existing in self._table[idx]:
            if existing.isbn == isbn:
                return existing
        return None

    def load_factor(self) -> float:
        return self._count / self._n if self._n else 0.0

    def table_size(self) -> int:
        return self._n

    def size(self) -> int:
        return self._count

    def chain_lengths(self):
        return [len(c) for c in self._table]

    def _rehash(self, new_n: int):
        old_table = self._table
        self._n = new_n
        self._p = next_prime(new_n * 10 + 7)
        self._count = 0
        self._table = [[] for _ in range(new_n)]
        for chain in old_table:
            for book in chain:
                self.insert(book)

def random_isbn(rng) -> str:
    from random import randint
    digits = [str(randint(0, 9)) for _ in range(10)]
    return "978-" + "".join(digits[0:3]) + "-" + "".join(digits[3:7]) + "-" + digits[7]

def main():
    print("=== Tapshiriq 1: Separate Chaining + MAD (Kitabxana) ===")
    catalog = SeparateChainingHash(101)

    probe = "978-0262033848"
    print("poly_hash_code('%s', 37) = %d" % (probe, SeparateChainingHash.poly_hash_code(probe, 37)))

    import random
    rng = random.Random(42)
    isbns = []
    inserted = 0
    for i in range(300):
        isbn = random_isbn(rng)
        while isbn in isbns:           
            isbn = random_isbn(rng)
        isbns.append(isbn)
        book = Book(isbn, "Testbook %d" % i, "Author %d" % (i % 12), True)
        if catalog.insert(book):
            inserted += 1
    print("inserted: %d, size: %d, tableSize (rehash sonrasi): %d, loadFactor: %.6f"
          % (inserted, catalog.size(), catalog.table_size(), catalog.load_factor()))

    found = catalog.find_by_isbn(isbns[0])
    print("find_by_isbn(isbns[0]): %s" % ("TAPILDI (%s)" % found.title if found else "TAPILMADI"))
    assert found is not None

    before_n = catalog.table_size()
    for isbn in isbns:
        catalog.remove(isbn)
    print("butun kitablar silindi; size: %d, tableSize: %d (kicilmeden evvel %d)"
          % (catalog.size(), catalog.table_size(), before_n))
    assert catalog.size() == 0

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
