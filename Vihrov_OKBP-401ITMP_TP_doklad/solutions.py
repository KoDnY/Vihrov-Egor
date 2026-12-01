from collections import Counter, defaultdict
from functools import cache
from itertools import groupby
from pathlib import Path
import random
import re
import string
import sys

DATA = Path(__file__).with_name("data")

# 2.2
def keyword_only(*, name, count=1):
    return name * count


# 3.1–3.9
def numbers(s): return [float(value) for value in s]
def distinct(s): return len(set(s))
def reverse(s): return s[::-1]
def indices(s, x): return [i for i, value in enumerate(s) if value == x]
def sum_even_indices(s): return sum(s[::2])
def longest(s): return max(s, key=len, default=None)
def is_harshad(n): return n > 0 and n % sum(map(int, str(n))) == 0
def random_string(limit, rng=random): return "".join(rng.choices(string.ascii_letters, k=rng.randint(0, limit)))
def rle_encode(s): return [(value, len(list(run))) for value, run in groupby(s)]


# 4.1 – диапазоны групп по данным data/groups.csv.
def generate_groups():
    groups = {
        "ИВБО": [(24, 10, 12), (24, 20, 22)],
        "ИКБО": [(24, 10, 15), (24, 20, 24), (23, 30, 32),
                 (24, 40, 43), (24, 50, 51), (24, 60, 68), (24, 70, 71)],
        "ИМБО": [(24, 1, 2)],
        "ИНБО": [(24, 10, 12), (24, 20, 22), (24, 30, 31)],
        "УНБО": [(24, 4, 5), (24, 7, 7)],
    }
    names = []
    for prefix, ranges in groups.items():
        for year, first, last in ranges:
            for number in range(first, last + 1):
                names.append(f"{prefix}-{number:02d}-{year}")
    return names


def my_print(*values, sep=" ", end="\n", file=None, flush=False):
    sep = " " if sep is None else sep
    end = "\n" if end is None else end
    if not isinstance(sep, str) or not isinstance(end, str):
        raise TypeError("sep и end должны быть строками или None")
    stream = sys.stdout if file is None else file
    for i, value in enumerate(values):
        if i:
            stream.write(sep)
        stream.write(str(value))
    stream.write(end)
    if flush:
        stream.flush()


def tea_decrypt(v, k):
    v0, v1 = v
    k0, k1, k2, k3 = k
    total, delta, mask = 0xC6EF3720, 0x9E3779B9, 0xFFFFFFFF
    for _ in range(32):
        mix = ((v0 << 4) + k2) ^ (v0 + total) ^ ((v0 >> 5) + k3)
        v1 = (v1 - mix) & mask
        mix = ((v1 << 4) + k0) ^ (v1 + total) ^ ((v1 >> 5) + k1)
        v0 = (v0 - mix) & mask
        total = (total - delta) & mask
    return v0, v1


# 5.1–5.2
def ham_dist_naive(a, b):
    if a < 0 or b < 0:
        raise ValueError("Ожидаются неотрицательные числа")
    different = 0
    while a or b:
        bit_a = a & 1
        bit_b = b & 1
        if bit_a != bit_b:
            different += 1
        a >>= 1
        b >>= 1
    return different


def ham_dist(a, b): return (a ^ b).bit_count()


def encode_val(width, repeat, value):
    if width < 0 or repeat < 1 or not 0 <= value < (1 << width):
        raise ValueError("Недопустимая ширина, кратность или значение")
    encoded = 0
    mask = (1 << repeat) - 1
    for i in reversed(range(width)):
        bit = (value >> i) & 1
        group = mask if bit == 1 else 0
        encoded = (encoded << repeat) | group
    return encoded


def decode_val(width, repeat, value):
    if width < 0 or repeat < 1 or not 0 <= value < (1 << (width * repeat)):
        raise ValueError("Недопустимая ширина, кратность или значение")
    decoded = 0
    mask = (1 << repeat) - 1
    for i in reversed(range(width)):
        group = (value >> (i * repeat)) & mask
        ones = group.bit_count()
        zeros = repeat - ones
        if ones == zeros:
            raise ValueError("В группе нет большинства")
        bit = 1 if ones > zeros else 0
        decoded = (decoded << 1) | bit
    return decoded


# 5.3–5.5. Общая рекуррентная функция для расстояния и трассировки.
def _prefix_distances(a, b):
    @cache
    def distance(i, j):
        if i == 0 or j == 0:
            return max(i, j)
        if a[i - 1] == b[j - 1]:
            return distance(i - 1, j - 1)
        replace = distance(i - 1, j - 1)
        delete = distance(i - 1, j)
        insert = distance(i, j - 1)
        return 1 + min(replace, delete, insert)
    return distance


def lev_dist(a, b):
    return _prefix_distances(a, b)(len(a), len(b))


def _edit_script(a, b):
    distance = _prefix_distances(a, b)
    i, j = len(a), len(b)
    operations = []
    while i or j:
        if i and j and a[i - 1] == b[j - 1]:
            i, j = i - 1, j - 1
        elif i and j and distance(i, j) == 1 + distance(i - 1, j - 1):
            operations.append(("замена", i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i and distance(i, j) == 1 + distance(i - 1, j):
            operations.append(("удаление", i - 1, None))
            i -= 1
        else:
            operations.append(("вставка", i, j - 1))
            j -= 1
    return operations


def lev_dist_ops(a, b):
    return [name for name, _, _ in reversed(_edit_script(a, b))]


def lev_dist_gen(a, b):
    commands = []
    for name, i, j in _edit_script(a, b):
        if name == "замена":
            commands.append(f"x[{i}] = y[{j}]")
        elif name == "удаление":
            commands.append(f"del x[{i}]")
        else:
            commands.append(f"x.insert({i}, y[{j}])")
    return commands


# 5.6–5.7. Две соседние переставленные буквы стоят одну операцию.
LOOKALIKES = str.maketrans("aABcCeEHKkMmoOpPTxXyY", "аАВсСеЕНКкМмоОрРТхХуУ")


def edit_distance(a, b, transpose=False):
    rows = len(a) + 1
    cols = len(b) + 1
    table = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        table[i][0] = i
    for j in range(cols):
        table[0][j] = j

    for i in range(1, rows):
        for j in range(1, cols):
            change = 0 if a[i - 1] == b[j - 1] else 1
            replace = table[i - 1][j - 1] + change
            delete = table[i - 1][j] + 1
            insert = table[i][j - 1] + 1
            table[i][j] = min(replace, delete, insert)
            if transpose and i >= 2 and j >= 2:
                if a[i - 2] == b[j - 1] and a[i - 1] == b[j - 2]:
                    swap = table[i - 2][j - 2] + 1
                    table[i][j] = min(table[i][j], swap)
    return table[-1][-1]


@cache
def word_data(path=DATA / "words.txt"):
    freqs = {}
    by_length = defaultdict(list)
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            word, count = line.rsplit(maxsplit=1)
            word = word.lower()
            freqs[word] = int(count)
    for word in freqs:
        by_length[len(word)].append(word)
    return freqs, by_length


@cache
def correct_word(word, improved=False):
    freqs, by_length = word_data()
    normalized = word
    if improved:
        normalized = normalized.translate(LOOKALIKES)
    normalized = normalized.lower()
    if normalized in freqs:
        return normalized

    # Сначала ближе, затем чаще. При равенстве — по алфавиту.
    best = (3, 0, word.lower())
    for length in range(max(1, len(normalized) - 2), len(normalized) + 3):
        for candidate in by_length[length]:
            distance = edit_distance(normalized, candidate, improved)
            if distance <= 2:
                score = (distance, -freqs[candidate], candidate)
                best = min(best, score)
    return best[2]


def spell(text, improved=False):
    def replace(match):
        word = match[0]
        if not re.search("[А-Яа-яЁё]", word):
            return word
        fixed = correct_word(word, improved)
        if word.isupper():
            return fixed.upper()
        if word.istitle():
            return fixed.capitalize()
        return fixed
    return re.sub(r"[^\W\d_]+(?:-[^\W\d_]+)*", replace, text)
