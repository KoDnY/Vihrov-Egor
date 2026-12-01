# Практическое занятие № 2

### 1.1–1.9. Проверка нарушений PEP 8

**Вопрос:** Какие фрагменты вызывают ошибки E211, E225, E231, E251, E302, E701, E702, E711 и E712? Проверьте их через `pycodestyle`.

**Ответ:**

```python
from pathlib import Path
import tempfile

import pycodestyle


def check_style_example(code, example):
    with tempfile.TemporaryDirectory() as temporary:
        path = Path(temporary) / f"{code}.py"
        path.write_text(example, encoding="utf-8")
        checker = pycodestyle.StyleGuide(select=[code], quiet=True)
        report = checker.check_files([str(path)])
        assert report.counters.get(code, 0) >= 1, code
        print(f"{code}: {example.rstrip()!r}")


check_style_example('E211', "print ('hello')\n")

check_style_example('E225', 'x=1\n')

check_style_example('E231', 'x = (1,2)\n')

check_style_example('E251', "print('x', end = '')\n")

check_style_example('E302', 'x = 0\n\ndef f():\n    return x\n')

check_style_example('E701', "if True: print('x')\n")

check_style_example('E702', 'x = 1; y = 2\n')

check_style_example('E711', 'if value == None:\n    pass\n')

check_style_example('E712', 'if value == True:\n    pass\n')
```

```text
E211: "print ('hello')"
E225: 'x=1'
E231: 'x = (1,2)'
E251: "print('x', end = '')"
E302: 'x = 0\n\ndef f():\n    return x'
E701: "if True: print('x')"
E702: 'x = 1; y = 2'
E711: 'if value == None:\n    pass'
E712: 'if value == True:\n    pass'
```

### 2.1–2.5. Особенности языка

**Вопрос:** Объясните `[0xfor _ in 'abc']`, реализуйте функцию только с именованными аргументами, объясните результаты `is` и операции со списком. Сократите выбор трёх строк до 19 символов.

**Ответ:**

2.1. `0xf` — шестнадцатеричное число 15. После него идёт оператор `or`. Список содержит одно выражение `0xf or _ in 'abc'`, и правая часть не вычисляется из-за короткого замыкания. 2.2. Звёздочка `*` делает последующие параметры исключительно именованными. 2.3. `is` сравнивает объекты, `==` — значения. CPython может использовать один объект для малых целых, интернированных строк и одинаковых литералов в одном блоке компиляции. Это не гарантия для произвольных равных значений. 2.4. Выражение `'mcwuoocdwhe'[i::3]` имеет 19 символов: срез берёт каждую третью букву. 2.5. `+=` у списка дописывает элементы итерируемого объекта. `+` требует другой список, а число не итерируется.

```python
def keyword_only(*, name, count=1):
    return name * count


# Исходная запись: [0xfor _ in 'abc']
# Пробелы показывают, как Python читает выражение.
result = [0xF or (_ in 'abc')]
print(result)

print(keyword_only(name="да", count=2))

try:
    keyword_only("да")
except TypeError as error:
    print(error)

a = 1
b = 1
c = 300000
d = 300000
print("2.3:", a is b, c is d)
a, b = 'py', 'py'
c = ''.join(['p', 'y'])
print("2.3:", a is b, a == c, a is c)

for i in range(3):
    assert 'mcwuoocdwhe'[i::3] == ['much', 'code', 'wow'][i]
print("2.4:", ['mcwuoocdwhe'[i::3] for i in range(3)])

lst = ['a', 'b', 'c']
lst += 'd'
print(lst)

try:
    print(lst + 'd')
except TypeError as error:
    print(error)

try:
    lst += 42
except TypeError as error:
    print(error)
```

```text
[15]
дада
keyword_only() takes 0 positional arguments but 1 was given
2.3: True True
2.3: True True False
2.4: ['much', 'code', 'wow']
['a', 'b', 'c', 'd']
can only concatenate list (not "str") to list
'int' object is not iterable
```

### 3.1–3.9. Однострочники

**Вопрос:** Реализуйте девять однострочников: преобразование строк в числа, подсчёт различных элементов, разворот, поиск индексов, сумму по чётным индексам, самую длинную строку, проверку числа Харшад, генерацию строки ограниченной длины и RLE. Когда уместна краткая запись?

**Ответ:**

Короткая запись уместна для простого среза, агрегирования и фильтрации. Если нужно объяснить обработку серий или проверить несколько граничных случаев, обычный цикл читается проще. В задаче 3.1 выбран `float`, чтобы поддержать целые и дробные значения.

```python
from itertools import groupby
import random
import string


def numbers(s): return [float(value) for value in s]

result = numbers(["2", "3.5", "-1"])
assert result == [2.0, 3.5, -1.0]
print("Результат:", repr(result))

def distinct(s): return len(set(s))

result = distinct([4, 4, 7, 4, 8])
assert result == 3
print("Результат:", repr(result))

def reverse(s): return s[::-1]

result = reverse([3, 8, 2])
assert result == [2, 8, 3]
print("Результат:", repr(result))

def indices(s, x): return [i for i, value in enumerate(s) if value == x]

result = indices([5, 8, 5], 5)
assert result == [0, 2]
print("Результат:", repr(result))

def sum_even_indices(s): return sum(s[::2])

result = sum_even_indices([10, 7, 20, 8, 30])
assert result == 60
print("Результат:", repr(result))

def longest(s): return max(s, key=len, default=None)

result = longest(["а", "дом", "мир"])
assert result == "дом"
print("Результат:", repr(result))

def is_harshad(n): return n > 0 and n % sum(map(int, str(n))) == 0

result = is_harshad(18)
assert result
print("Результат:", repr(result))

def random_string(limit, rng=random): return "".join(rng.choices(string.ascii_letters, k=rng.randint(0, limit)))

result = random_string(8, random.Random(42))
assert len(result) <= 8 and all(ch in string.ascii_letters for ch in result)
print("Результат:", repr(result))

def rle_encode(s): return [(value, len(list(run))) for value, run in groupby(s)]

result = rle_encode("ABBCCCDEF")
assert result == [('A', 1), ('B', 2), ('C', 3), ('D', 1), ('E', 1), ('F', 1)]
print("Результат:", repr(result))


def rle_loop(s):
    result = []
    for value in s:
        if result and result[-1][0] == value:
            result[-1] = (value, result[-1][1] + 1)
        else:
            result.append((value, 1))
    return result

rng = random.Random(42)
for _ in range(150):
    values = [rng.randrange(10) for _ in range(rng.randrange(20))]
    strings = [str(n) * n for n in values]
    text = ''.join(rng.choices('ABC', k=len(values)))
    target = rng.randrange(10)
    assert numbers(list(map(str, values))) == [float(n) for n in values]
    assert distinct(values) == len(dict.fromkeys(values))
    assert reverse(values) == list(reversed(values))
    assert indices(values, target) == [i for i in range(len(values)) if values[i] == target]
    assert sum_even_indices(values) == sum(values[i] for i in range(0, len(values), 2))
    assert longest(strings) == (sorted(strings, key=len, reverse=True)[0] if strings else None)
    n = rng.randint(1, 100000)
    rest, digit_sum = n, 0
    while rest:
        rest, digit = divmod(rest, 10)
        digit_sum += digit
    assert is_harshad(n) == (n % digit_sum == 0)
    generated = random_string(len(values), rng)
    assert len(generated) <= len(values) and all(ch in string.ascii_letters for ch in generated)
    assert rle_encode(text) == rle_loop(text)
assert not is_harshad(0)
print("150 наборов проверены")
```

```text
Результат: [2.0, 3.5, -1.0]
Результат: 3
Результат: [2, 8, 3]
Результат: [0, 2]
Результат: 60
Результат: 'дом'
Результат: True
Результат: 'b'
Результат: [('A', 1), ('B', 2), ('C', 3), ('D', 1), ('E', 1), ('F', 1)]
150 наборов проверены
```

### 4.1–4.3. Группы, свой print и TEA

**Вопрос:** Сгенерируйте названия групп ЦАП, реализуйте аналог `print()` и расшифруйте сообщение алгоритмом TEA.

**Ответ:**

Для 4.1 взяты диапазоны из файла групп этого репозитория. Пример в задании показывает формат названий на другом наборе групп (2021). TEA повторяет арифметику C с приведением результатов к 32 битам.

```python
from pathlib import Path
import csv
import io
import struct
import sys

DATA = Path("data")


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


groups = generate_groups()
with (DATA / "groups.csv").open(encoding="utf-8", newline="") as file:
    expected_groups = []
    for _, name in csv.reader(file):
        if name != "Пересдача":
            expected_groups.append(name)

assert groups == expected_groups
print(len(groups), groups[:8])

sink = io.StringIO()
my_print("один", 2, sep=" | ", end="!", file=sink, flush=True)
assert sink.getvalue() == "один | 2!"
print("4.2:", sink.getvalue())

ciphertext = """E3238557 6204A1F8 E6537611 174E5747
5D954DA8 8C2DFE97 2911CB4C 2CB7C66B
E7F185A0 C7E3FA40 42419867 374044DF
2519F07D 5A0C24D4 F4A960C5 31159418
F2768EC7 AEAF14CF 071B2C95 C9F22699
FFB06F41 2AC90051 A53F035D 830601A7
EB475702 183BAA6F 12626744 9B75A72F
8DBFBFEC 73C1A46E FFB06F41 2AC90051
97C5E4E9 B1C26A21 DD4A3463 6B71162F
8C075668 7975D565 6D95A700 7272E637"""
key = [0, 4, 5, 1]
words = [int(word, 16) for word in ciphertext.split()]
plaintext = bytearray()

for i in range(0, len(words), 2):
    block = words[i:i + 2]
    first, second = tea_decrypt(block, key)
    plaintext.extend(struct.pack("<II", first, second))

message = plaintext.decode("utf-32-le").rstrip("\0")
assert message == "Поздравляю! Вы нашли секретное сообщение"
print(message)
```

```text
50 ['ИВБО-10-24', 'ИВБО-11-24', 'ИВБО-12-24', 'ИВБО-20-24', 'ИВБО-21-24', 'ИВБО-22-24', 'ИКБО-10-24', 'ИКБО-11-24']
4.2: один | 2!
Поздравляю! Вы нашли секретное сообщение
```

### 5.1–5.5. Расстояния и коррекция ошибок

**Вопрос:** Реализуйте расстояние Хэмминга, код с повторением и исправлением ошибок, расстояние Левенштейна, восстановление операций и генерацию минимального сценария изменений. Проверьте сценарий на случайных данных.

**Ответ:**

При трассировке идём с конца: изменение правой части списка не сдвигает индексы ещё не обработанной левой части. При равной стоимости допустимо несколько минимальных сценариев.

```python
from functools import cache
import random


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


assert ham_dist_naive(0b10, 0b11) == ham_dist(0b10, 0b11) == 1
assert ham_dist(0b1100, 0b0011) == 4
print(ham_dist(0b10, 0b11), ham_dist(0b1100, 0b0011))

assert encode_val(4, 3, 0b1011) == 0b111_000_111_111
assert decode_val(4, 3, 0b110_010_011_101) == 0b1011
assert ham_dist(encode_val(4, 3, 0b1001), encode_val(4, 3, 0b1000)) == 3
encoded = [
    815608, 2064837, 2093080, 2063879, 196608, 2067983,
    10457031, 1830912, 2067455, 2093116, 1044928, 2064407,
    6262776, 2027968, 4423680, 2068231, 2068474, 1999352,
    1019903, 2093113, 2068439, 2064455, 1831360, 1936903,
    2067967, 2068456,
]
decoded = []
for number in encoded:
    decoded.append(decode_val(8, 3, number))
message = bytes(decoded).decode("cp1251")
assert message == "Very important information"
print(message)

assert lev_dist("столб", "слон") == 3
print(lev_dist("столб", "слон"))

print("5.4:", lev_dist_ops("столб", "слон"))

for command in lev_dist_gen("достаток", "остаточный"):
    print(command)
rng = random.Random(99)
for _ in range(300):
    a = rng.choices("абв", k=rng.randrange(12))
    b = rng.choices("абв", k=rng.randrange(12))
    commands = lev_dist_gen(a, b)
    values = {"x": a.copy(), "y": b}
    exec("\n".join(commands), {"__builtins__": {}}, values)
    assert values["x"] == b
    assert len(commands) == edit_distance(a, b)
print("300 случайных пар проверены")
```

```text
1 4
Very important information
3
5.4: ['замена', 'удаление', 'замена']
x[7] = y[9]
x.insert(7, y[8])
x.insert(7, y[7])
x.insert(7, y[6])
del x[0]
300 случайных пар проверены
```

### 5.6–5.7. Проверка орфографии

**Вопрос:** Реализуйте исправление орфографии по словарю с частотами. Учтите похожие латинские буквы и перестановки соседних символов.

**Ответ:**

Кандидаты сравниваются сначала по расстоянию, затем по частоте. В расширенном варианте похожие латинские буквы приводятся к кириллице, а обмен соседних букв считается одной правкой.

```python
from collections import defaultdict
from functools import cache
from pathlib import Path
import re

DATA = Path("data")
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


print(spell("помоему я напесал усё правильна"))

assert edit_distance("вс", "св") == 2
assert edit_distance("вс", "св", transpose=True) == 1

result = spell("привeт пирвет!", improved=True)
assert result == "привет привет!"
print(result)
```

```text
по-моему я написал всё правильно
привет привет!
```
