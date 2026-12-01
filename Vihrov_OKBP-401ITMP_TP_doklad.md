# Практическое занятие № 2

### 1.1–1.9. Проверка нарушений PEP 8

**Вопрос:** Какие фрагменты вызывают ошибки E211, E225, E231, E251, E302, E701, E702, E711 и E712? Проверьте их через `pycodestyle`.

**Ответ:**

```python
import tempfile
from pathlib import Path

import pycodestyle

examples = {
    "E211": "print ('hello')\n",
    "E225": "x=1\n",
    "E231": "x = (1,2)\n",
    "E251": "print('x', end = '')\n",
    "E302": "x = 0\n\ndef f():\n    return x\n",
    "E701": "if True: print('x')\n",
    "E702": "x = 1; y = 2\n",
    "E711": "if value == None:\n    pass\n",
    "E712": "if value == True:\n    pass\n",
}

with tempfile.TemporaryDirectory() as temporary:
    for code, example in examples.items():
        path = Path(temporary) / f"{code}.py"
        path.write_text(example, encoding="utf-8")
        checker = pycodestyle.StyleGuide(select=[code], quiet=True)
        report = checker.check_files([str(path)])
        assert report.counters.get(code, 0) >= 1, code
        print(f"{code}: {example.rstrip()!r}")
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

import warnings

# 2.1. Запускаем исходную запись отдельно: некоторые версии предупреждают о пробеле.
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    assert eval("[0xfor _ in 'abc']") == [15]
print("2.1:", [0xF or _ in 'abc'], [str(w.message) for w in caught])

# 2.2
print("2.2:", keyword_only(name="да", count=2))
try:
    keyword_only("да")
except TypeError as error:
    print(error)
else:
    raise AssertionError("Позиционный аргумент принят")

# 2.3
a = 1
b = 1
c = 300000
d = 300000
print("2.3:", a is b, c is d)
a, b = 'py', 'py'
c = ''.join(['p', 'y'])
print("2.3:", a is b, a == c, a is c)

# 2.4
for i in range(3):
    assert 'mcwuoocdwhe'[i::3] == ['much', 'code', 'wow'][i]
print("2.4:", ['mcwuoocdwhe'[i::3] for i in range(3)])

# 2.5
lst = ['a', 'b', 'c']
lst += 'd'
print("2.5:", lst)
for operation in ("lst + 'd'", "lst += 42"):
    try:
        exec(operation)
    except TypeError as error:
        print(type(error).__name__, error)
```

```text
2.1: [15] ['invalid hexadecimal literal']
2.2: дада
keyword_only() takes 0 positional arguments but 1 was given
2.3: True True
2.3: True True False
2.4: ['much', 'code', 'wow']
2.5: ['a', 'b', 'c', 'd']
TypeError can only concatenate list (not "str") to list
TypeError 'int' object is not iterable
```

### 3.1–3.9. Однострочники

**Вопрос:** Реализуйте девять однострочников: преобразование строк в числа, подсчёт различных элементов, разворот, поиск индексов, сумму по чётным индексам, самую длинную строку, проверку числа Харшад, генерацию строки ограниченной длины и RLE. Когда уместна краткая запись?

**Ответ:**

Короткая запись уместна для простого среза, агрегирования и фильтрации. Если нужно объяснить обработку серий или проверить несколько граничных случаев, обычный цикл читается проще. В задаче 3.1 выбран `float`, чтобы поддержать целые и дробные значения.

```python
from itertools import groupby
import random
import string

def numbers(s): return list(map(float, s))
def distinct(s): return len(set(s))
def reverse(s): return s[::-1]
def indices(s, x): return [i for i, value in enumerate(s) if value == x]
def sum_even_indices(s): return sum(s[::2])
def longest(s): return max(s, key=len, default=None)
def is_harshad(n): return n > 0 and n % sum(map(int, str(n))) == 0
def random_string(limit, rng=random): return "".join(rng.choices(string.ascii_letters, k=rng.randint(0, limit)))
def rle_encode(s): return [(value, sum(1 for _ in run)) for value, run in groupby(s)]

import random

from inspect import getsource

for fn in (numbers, distinct, reverse, indices, sum_even_indices, longest,
           is_harshad, random_string, rle_encode):
    print(getsource(fn).strip())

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
print(rle_encode('ABBCCCDEF'))
print("150 наборов проверены")
```

```text
def numbers(s): return list(map(float, s))
def distinct(s): return len(set(s))
def reverse(s): return s[::-1]
def indices(s, x): return [i for i, value in enumerate(s) if value == x]
def sum_even_indices(s): return sum(s[::2])
def longest(s): return max(s, key=len, default=None)
def is_harshad(n): return n > 0 and n % sum(map(int, str(n))) == 0
def random_string(limit, rng=random): return "".join(rng.choices(string.ascii_letters, k=rng.randint(0, limit)))
def rle_encode(s): return [(value, sum(1 for _ in run)) for value, run in groupby(s)]
[('A', 1), ('B', 2), ('C', 3), ('D', 1), ('E', 1), ('F', 1)]
150 наборов проверены
```

### 4.1–4.3. Группы, свой print и TEA

**Вопрос:** Сгенерируйте названия групп ЦАП, реализуйте аналог `print()` и расшифруйте сообщение алгоритмом TEA.

**Ответ:**

Для 4.1 взяты диапазоны из файла групп этого репозитория. Пример в задании показывает формат названий на другом наборе групп (2021). TEA повторяет арифметику C с приведением результатов к 32 битам.

```python
import csv
import io
from pathlib import Path
import struct
import sys

DATA = Path('data')

def generate_groups():
    groups = {
        "ИВБО": [(24, 10, 12), (24, 20, 22)],
        "ИКБО": [(24, 10, 15), (24, 20, 24), (23, 30, 32),
                 (24, 40, 43), (24, 50, 51), (24, 60, 68), (24, 70, 71)],
        "ИМБО": [(24, 1, 2)],
        "ИНБО": [(24, 10, 12), (24, 20, 22), (24, 30, 31)],
        "УНБО": [(24, 4, 5), (24, 7, 7)],
    }
    return [f"{prefix}-{i:02d}-{year}" for prefix, ranges in groups.items()
            for year, first, last in ranges for i in range(first, last + 1)]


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
        v1 = (v1 - (((v0 << 4) + k2) ^ (v0 + total) ^ ((v0 >> 5) + k3))) & mask
        v0 = (v0 - (((v1 << 4) + k0) ^ (v1 + total) ^ ((v1 >> 5) + k1))) & mask
        total = (total - delta) & mask
    return v0, v1

with (DATA / "groups.csv").open(encoding="utf-8", newline="") as stream:
    expected_groups = [name for _, name in csv.reader(stream) if name != "Пересдача"]
groups = generate_groups()
assert groups == expected_groups
print("4.1:", len(groups), groups[:8])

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
words = [int(value, 16) for value in ciphertext.split()]
decoded = [tea_decrypt(words[i:i+2], [0, 4, 5, 1]) for i in range(0, len(words), 2)]
plaintext = b"".join(struct.pack("<II", *pair) for pair in decoded)
message = plaintext.decode("utf-32-le").rstrip("\0")
assert message == "Поздравляю! Вы нашли секретное сообщение"
print("4.3:", message)
```

```text
4.1: 50 ['ИВБО-10-24', 'ИВБО-11-24', 'ИВБО-12-24', 'ИВБО-20-24', 'ИВБО-21-24', 'ИВБО-22-24', 'ИКБО-10-24', 'ИКБО-11-24']
4.2: один | 2!
4.3: Поздравляю! Вы нашли секретное сообщение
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
        different += (a & 1) != (b & 1)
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
        encoded = (encoded << repeat) | (mask if (value >> i) & 1 else 0)
    return encoded


def decode_val(width, repeat, value):
    if width < 0 or repeat < 1 or not 0 <= value < (1 << (width * repeat)):
        raise ValueError("Недопустимая ширина, кратность или значение")
    decoded = 0
    mask = (1 << repeat) - 1
    for i in reversed(range(width)):
        group = (value >> (i * repeat)) & mask
        ones = group.bit_count()
        if 2 * ones == repeat:
            raise ValueError("В группе нет большинства")
        decoded = (decoded << 1) | (2 * ones > repeat)
    return decoded


# 5.3–5.5. Общая рекуррентная функция для расстояния и трассировки.
def _prefix_distances(a, b):
    @cache
    def distance(i, j):
        if i == 0 or j == 0:
            return max(i, j)
        if a[i - 1] == b[j - 1]:
            return distance(i - 1, j - 1)
        return 1 + min(distance(i - 1, j - 1), distance(i - 1, j), distance(i, j - 1))
    return distance


def lev_dist(a, b):
    return _prefix_distances(a, b)(len(a), len(b))


def _edit_script(a, b):
    distance = _prefix_distances(a, b)
    i, j = len(a), len(b)
    while i or j:
        if i and j and a[i - 1] == b[j - 1]:
            i, j = i - 1, j - 1
        elif i and j and distance(i, j) == 1 + distance(i - 1, j - 1):
            yield "замена", i - 1, j - 1
            i, j = i - 1, j - 1
        elif i and distance(i, j) == 1 + distance(i - 1, j):
            yield "удаление", i - 1, None
            i -= 1
        else:
            yield "вставка", i, j - 1
            j -= 1


def lev_dist_ops(a, b):
    return [name for name, _, _ in reversed(list(_edit_script(a, b)))]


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

import random

def edit_distance(a, b, transpose=False):
    previous = list(range(len(b) + 1))
    older = None
    for i, first in enumerate(a, 1):
        current = [i]
        for j, second in enumerate(b, 1):
            value = min(previous[j] + 1, current[-1] + 1,
                        previous[j - 1] + (first != second))
            if transpose and i >= 2 and j >= 2 and first == b[j - 2] and a[i - 2] == second:
                value = min(value, older[j - 2] + 1)
            current.append(value)
        older, previous = previous, current
    return previous[-1]


assert ham_dist_naive(0b10, 0b11) == ham_dist(0b10, 0b11) == 1
assert ham_dist(0b1100, 0b0011) == 4
assert encode_val(4, 3, 0b1011) == 0b111_000_111_111
assert decode_val(4, 3, 0b110_010_011_101) == 0b1011
assert ham_dist(encode_val(4, 3, 0b1001), encode_val(4, 3, 0b1000)) == 3
encoded = [815608, 2064837, 2093080, 2063879, 196608, 2067983, 10457031, 1830912, 2067455, 2093116, 1044928, 2064407, 6262776, 2027968, 4423680, 2068231, 2068474, 1999352, 1019903, 2093113, 2068439, 2064455, 1831360, 1936903, 2067967, 2068456]
print("5.2:", bytes(decode_val(8, 3, value) for value in encoded).decode("cp1251"))

assert lev_dist("столб", "слон") == 3
print("5.4:", lev_dist_ops("столб", "слон"))
print("5.5:\n" + "\n".join(lev_dist_gen("достаток", "остаточный")))
rng = random.Random(99)
for _ in range(300):
    a = rng.choices("абв", k=rng.randrange(12))
    b = rng.choices("абв", k=rng.randrange(12))
    commands = lev_dist_gen(a, b)
    values = {"x": a.copy(), "y": b}
    exec("\n".join(commands), {"__builtins__": {}}, values)
    assert values["x"] == b and len(commands) == edit_distance(a, b)
print("300 случайных пар проверены")
```

```text
5.2: Very important information
5.4: ['замена', 'удаление', 'замена']
5.5:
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

DATA = Path('data')

LOOKALIKES = str.maketrans("aABcCeEHKkMmoOpPTxXyY", "аАВсСеЕНКкМмоОрРТхХуУ")


def edit_distance(a, b, transpose=False):
    previous = list(range(len(b) + 1))
    older = None
    for i, first in enumerate(a, 1):
        current = [i]
        for j, second in enumerate(b, 1):
            value = min(previous[j] + 1, current[-1] + 1,
                        previous[j - 1] + (first != second))
            if transpose and i >= 2 and j >= 2 and first == b[j - 2] and a[i - 2] == second:
                value = min(value, older[j - 2] + 1)
            current.append(value)
        older, previous = previous, current
    return previous[-1]


@cache
def word_data(path=DATA / "words.txt"):
    freqs, by_length = {}, defaultdict(list)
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
    normalized = (word.translate(LOOKALIKES) if improved else word).lower()
    if normalized in freqs:
        return normalized
    original = _noise_keys(normalized, 2)
    best = None
    for length in range(max(1, len(normalized) - 2), len(normalized) + 3):
        for candidate in by_length[length]:
            if not original.intersection(_noise_keys(candidate, 2)):
                continue
            distance = edit_distance(normalized, candidate, improved)
            if distance <= 2:
                score = (distance, -freqs[candidate], candidate)
                if best is None or score < best:
                    best = score
    return best[2] if best else word.lower()


def _noise_keys(word, depth):
    keys = level = {word}
    for _ in range(depth):
        level = {value[:i] + value[i + 1:] for value in level for i in range(len(value))}
        keys |= level
    return keys


def spell(text, improved=False):
    def replace(match):
        word = match[0]
        if not re.search("[А-Яа-яЁё]", word):
            return word
        fixed = correct_word(word, improved)
        return fixed.upper() if word.isupper() else fixed.capitalize() if word.istitle() else fixed
    return re.sub(r"[^\W\d_]+(?:-[^\W\d_]+)*", replace, text)

print(spell("помоему я напесал усё правильна"))
assert edit_distance("вс", "св", transpose=True) == 1
assert edit_distance("вс", "св") == 2
assert spell("привeт") != spell("привeт", improved=True) or "e" not in spell("привeт")
assert spell("привeт пирвет!", improved=True) == "привет привет!"
print(spell("привeт пирвет!", improved=True))
```

```text
по-моему я написал всё правильно
привет привет!
```

### 6.1–6.5. Генераторы текста

**Вопрос:** Извлеките таблицу из исходного ноутбука и сгенерируйте доклад. Постройте таблицу из произвольного текста, сгенерируйте ФИО, обучите модель Маркова и сравните её результаты с предварительной токенизацией BPE и без неё.

**Ответ:**

В 6.2 фрагменты попадают в столбцы по относительной позиции внутри предложения. Метод подходит для произвольной темы, но не гарантирует грамматического согласования при смешивании. В 6.5 один токен BPE может включать несколько букв. При одинаковом порядке модель на токенах учитывает более длинный контекст в символах. BPE обратим: склейка токенов восстанавливает исходный текст.

```python
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
import json
import random
import re

DATA = Path('data')

def speech(columns, paragraphs=3, sentences=3, rng=random):
    if paragraphs < 1 or sentences < 1 or any(not column for column in columns):
        raise ValueError("Нужны фразы и положительные размеры текста")
    result = []
    for i in range(paragraphs):
        paragraph = []
        for j in range(sentences):
            intro = columns[0][0] if i == j == 0 else rng.choice(columns[0])
            paragraph.append(" ".join([intro] + [rng.choice(col) for col in columns[1:]]))
        result.append(" ".join(paragraph))
    return "\n\n".join(result)


def text_table(text, slots=5):
    """Делит предложения на равные по роли позиции, сохраняя порядок слов."""
    if slots < 1:
        raise ValueError("Число столбцов должно быть положительным")
    columns = [[] for _ in range(slots)]
    for sentence in re.split(r"(?<=[.!?…])\s+|\n+", text.strip()):
        words = sentence.split()
        if len(words) >= slots:
            for i, column in enumerate(columns):
                column.append(" ".join(words[i * len(words) // slots:(i + 1) * len(words) // slots]))
    if not columns[0]:
        raise ValueError("Ни одно предложение не содержит достаточно слов")
    return columns


def random_name(rng=random):
    given = rng.choice(("Данил", "Роман", "Лев", "Ильдар", "Николай", "Назар", "Степан", "Леонид"))
    initial = rng.choice("АБВГДЕЗИКЛМНОПРСТЮ")
    stem = rng.choice(("Бело", "Круто", "Лесо", "Миро", "Рудо", "Светло")) + rng.choice(("гор", "брод", "вед", "дар", "град"))
    surname = (stem + rng.choice(("ов", "ин", "ский", "евич"))).capitalize()
    return f"{given} {initial}. {surname}"


def train_markov(sequence, order):
    if not 1 <= order < len(sequence):
        raise ValueError("Префикс должен быть короче обучающей последовательности")
    model = defaultdict(Counter)
    for i in range(order, len(sequence)):
        model[sequence[i - order:i]][sequence[i]] += 1
    return {prefix: dict(counts) for prefix, counts in model.items()}


def generate_markov_tokens(model, length, rng=random, start=None):
    if length <= 0:
        return []
    keys = tuple(model)
    prefix = rng.choice(keys) if start is None else start
    result = list(prefix)
    while len(result) < length:
        if prefix not in model:
            prefix = rng.choice(keys)
            result.extend(prefix)
            continue
        choices = model[prefix]
        token = rng.choices(list(choices), weights=list(choices.values()))[0]
        result.append(token)
        prefix = prefix[1:] + (token if isinstance(prefix, str) else (token,))
    return result[:length]


def generate_markov(model, length, rng=random, start=None):
    return "".join(generate_markov_tokens(model, length, rng, start))


def _merge_pair(tokens, pair):
    result, i = [], 0
    while i < len(tokens):
        if i + 1 < len(tokens) and (tokens[i], tokens[i + 1]) == pair:
            result.append(tokens[i] + tokens[i + 1])
            i += 2
        else:
            result.append(tokens[i])
            i += 1
    return result


def train_bpe(text, iterations=50):
    tokens, merges = list(text), []
    for _ in range(iterations):
        counts = Counter(zip(tokens, tokens[1:]))
        if not counts:
            break
        pair, count = counts.most_common(1)[0]
        if count < 2:
            break
        merges.append(pair)
        tokens = _merge_pair(tokens, pair)
    return merges


def encode_bpe(text, merges):
    tokens = list(text)
    for pair in merges:
        tokens = _merge_pair(tokens, pair)
    return tuple(tokens)

class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = []
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == 'td':
            self.cell = []
    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)
    def handle_endtag(self, tag):
        if tag == 'td' and self.cell is not None:
            self.values.append(''.join(self.cell).strip())
            self.cell = None

original = json.loads(Path("pract2_original.ipynb").read_text(encoding="utf-8"))
table = next("".join(cell["source"]) for cell in original["cells"] if "<table>" in "".join(cell["source"]))
parser = TableParser()
parser.feed(table)
assert len(parser.values) == 40
columns = [parser.values[i::5] for i in range(5)]
print("6.1:\n" + speech(columns, rng=random.Random(3)))

training = (DATA / "pushkin.txt").read_text(encoding="cp1251")
sample = ("Сегодня студенты изучают устройство поискового алгоритма. "
          "Завтра преподаватель покажет пример работы поиска. "
          "Потом группа проверит результаты новой модели.")
automatic = text_table(sample)
print("\n6.2:", speech(automatic, 1, 2, rng=random.Random(2)))
rng = random.Random(9)
print("\n6.3:", *(random_name(rng) for _ in range(5)), sep="\n")
example = train_markov("На дворе трава, на траве дрова", 2)
assert example["ра"] == {"в": 2}
for order in (2, 5, 10):
    generated = generate_markov(train_markov(training, order), 180, random.Random(10))
    assert len(generated) == 180
    print(f"\n6.4, порядок {order}:\n{generated}")

corpus = training[:24000]
merges = train_bpe(corpus, 65)
tokens = encode_bpe(corpus, merges)
assert "".join(tokens) == corpus and len(tokens) < len(corpus)
plain = generate_markov(train_markov(corpus, 3), 250, random.Random(11))
bpe = "".join(generate_markov_tokens(train_markov(tokens, 3), 250, random.Random(11)))[:250]
print(f"\n6.5. Символов: {len(corpus)}, токенов BPE: {len(tokens)}")
print("Посимвольно:\n", plain, "\nBPE:\n", bpe)
```

```text
6.1:
Коллеги, прагматичный подход к цифровым платформам несёт в себе риски несанкционированной кастомизации внезапных открытий. В то же время, парадигма цифровой экономики обостряет проблему универсальной коммодитизации опасных экспериментов. Тем не менее, экспоненциальный рост Big Data обостряет проблему нормативного регулирования волатильных активов.

Тем не менее, диджитализация бизнес-процессов повышает вероятность дальнейшего углубления непроверенных гипотез. Однако, парадигма цифровой экономики заставляет искать варианты дальнейшего углубления государственно-частных партнёрств. С другой стороны, ускорение блокчейн-транзакций повышает вероятность нормативного регулирования внезапных открытий.

Однако, программа прорывных исследований выдвигает новые требования дальнейшего углубления волатильных активов. С другой стороны, прагматичный подход к цифровым платформам заставляет искать варианты нормативного регулирования государственно-частных партнёрств. Вместе с тем, ускорение блокчейн-транзакций не оставляет шанса для нормативного регулирования опасных экспериментов.

6.2: Сегодня студенты изучают устройство работы поиска. Сегодня группа проверит пример работы поиска.

6.3:
Леонид Н. Лесобродин
Данил М. Рудодаров
Назар Ю. Рудогоревич
Лев Р. Светлодарин
Лев И. Белогорин

6.4, порядок 2:
х…
Могдала сумать в сление ней сно страх догоров еще; но ный Какой.
Мне в ворам взо мы,
Тепечувши и суга сворна бывась неваста, купопарико
Подана!),
Гернег дой,
Упадет минят заблен

6.4, порядок 5:
Честно у входит
Пришли мне друзья;
Что он равнодушные мужья,
Самолюбивой искусства,
Поймешь ты ль этой супругом.
II
Как простоту,
И всё вокруг во тьме ночи мной;
Его щедротою,
Меня

6.4, порядок 10:
 висит
И тщетный дразнит аппетит,
Меж тем как мы, враги Гимена,
В домашней жизни зрим один
Ряд утомительных картин,
Роман во вкусе Лафонтена…
Мой бедный Ленский, жмуря левый глаз,


6.5. Символов: 24000, токенов BPE: 16646
Посимвольно:
  вбежит:
Дерега мило,
Как за моей ветеряю вели.
Погильга нень молча грозор,
С когом пора! дерзостерпит их менавица?
Выпьется лицейские кора!
Где но спит,
То, надетей
Сложит.
Уж песницы ветрилась наш певать,
Что на я сердечный
И бы тужилась тишинаюсь  
BPE:
 ремучи –
В избранному творчевы
Не изменила радости моей,
Выпьем за царскую казнен.
Прощальной руку братский их приветствуя бичам,
Здесь вижу двух озер лазурных дней!
Тебя, сказа
Сердечные письмо любви не стою!
Над славы юные забавы,
Мой друг, как зве
```

### 7.1–7.5. Движок текстовой игры

**Вопрос:** Реализуйте терминальный движок для двух форматов игровых миров, экспорт в Graphviz и HTML с графикой, а также поиск комнат, из которых недостижим финиш.

**Ответ:**

Терминальный запуск: `python game_engine.py data/game.md play` или `python game_engine.py data/game.txt play`. В HTML-формате движок поддерживает отдельные строки `![подпись](изображение.png)`. Тупики вычисляются обратным обходом от финиша, поэтому проверка находит и циклы без выхода.

```python
from collections import defaultdict, deque
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
import argparse
import json
import re
import shutil


@dataclass
class Room:
    title: str
    description: list = field(default_factory=list)
    actions: list = field(default_factory=list)
    images: list = field(default_factory=list)


def parse_world(text, markdown=True):
    header = r"##\s+\[([^\]]+)\]\(#([^)]+)\)" if markdown else r"(Комната\s+#(\d+))"
    action = r"\*\s+(.+?)\s+\[([^\]]*)\]\(#([^)]+)\)"
    image = r"!\[([^\]]*)\]\(([^)]+)\)"
    rooms, room = {}, None
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        match = re.fullmatch(header, line)
        if match:
            title, label = match.groups()
            if label in rooms:
                raise ValueError(f"Повтор комнаты: {label}")
            room = rooms[label] = Room(title)
            continue
        if room is None:
            raise ValueError("Текст до первой комнаты")
        if match := re.fullmatch(image, line):
            room.images.append(match.groups())
        elif markdown and (match := re.fullmatch(action, line)):
            room.actions.append(match.groups())
        elif not markdown and (match := re.fullmatch(r"(Проход[^.]*\.)\s*(.*?)(?:\s*\(#([^)]+)\))?", line)):
            label, message, target = match.groups()
            room.actions.append((label, message, target or "end"))
        else:
            room.description.append(line)
    if not rooms:
        raise ValueError("В мире нет комнат")
    for room in rooms.values():
        for _, _, target in room.actions:
            if target not in rooms and target != "end":
                raise ValueError(f"Неизвестный переход: {target}")
    return rooms


def load_world(path):
    path = Path(path)
    return parse_world(path.read_text(encoding="utf-8-sig"), path.suffix.lower() == ".md")


def play(rooms, read=input, write=print):
    current = next(iter(rooms))
    while current != "end":
        room = rooms[current]
        write(f"\n{room.title}\n\n" + "\n".join(room.description))
        if not room.actions:
            write("Дальше пройти нельзя.")
            return
        for i, (label, _, _) in enumerate(room.actions, 1):
            write(f"{i}. {label}")
        try:
            choice = read("> ").strip()
        except (EOFError, KeyboardInterrupt):
            return
        if choice.lower() in {"q", "выход"}:
            return
        try:
            index = int(choice) - 1
        except ValueError:
            index = -1
        if not 0 <= index < len(room.actions):
            write("Введите номер действия.")
            continue
        _, message, current = room.actions[index]
        if message:
            write(message)


def to_dot(rooms):
    q = lambda value: json.dumps(value, ensure_ascii=False)
    lines = ["digraph World {", '  "end" [label="Финиш", shape=doublecircle];']
    for label, room in rooms.items():
        lines.append(f"  {q(label)} [label={q(room.title)}];")
        for action, _, target in room.actions:
            lines.append(f"  {q(label)} -> {q(target)} [label={q(action)}];")
    return "\n".join(lines + ["}"])


def dead_ends(rooms):
    reverse = defaultdict(list)
    for label, room in rooms.items():
        for _, _, target in room.actions:
            reverse[target].append(label)
    winning, queue = {"end"}, deque(["end"])
    while queue:
        for previous in reverse[queue.popleft()]:
            if previous not in winning:
                winning.add(previous)
                queue.append(previous)
    return [label for label in rooms if label not in winning]


def export_web(rooms, source_dir, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    source_dir = Path(source_dir).resolve()
    filenames = {label: f"room-{i}.html" for i, label in enumerate(rooms, 1)}
    filenames["end"] = "end.html"

    def save(filename, title, body):
        html = ("<!doctype html><html lang='ru'><meta charset='utf-8'>"
                "<meta name='viewport' content='width=device-width, initial-scale=1'>"
                f"<title>{escape(title)}</title>"
                "<style>body{max-width:42rem;margin:10vh auto;padding:1rem;font:1.15rem/1.6 system-ui;"
                "background:#faf8f2;color:#25332a}img{max-width:100%}a{color:#246448}small{display:block;color:#46564b}</style>"
                f"<main><h1>{escape(title)}</h1>{body}</main></html>")
        (output / filename).write_text(html, encoding="utf-8")

    save("index.html", "Лабиринт", f'<a href="{filenames[next(iter(rooms))]}">Начать игру</a>')
    save("end.html", "Игра завершена", '<a href="index.html">Начать заново</a>')
    for label, room in rooms.items():
        html = "".join(f"<p>{escape(line)}</p>" for line in room.description)
        for i, (alt, path) in enumerate(room.images):
            image = (source_dir / path).resolve()
            if not image.is_relative_to(source_dir) or not image.is_file():
                raise ValueError(f"Изображение недоступно: {path}")
            if image.suffix.lower() not in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}:
                raise ValueError(f"Неподдерживаемый тип графики: {path}")
            target = f"{filenames[label]}-{i}{image.suffix.lower()}"
            shutil.copyfile(image, output / target)
            html += f'<img src="{target}" alt="{escape(alt)}">'
        html += "<ol>"
        for i, (action, message, target) in enumerate(room.actions):
            transition = f"{filenames[label]}-action-{i}.html"
            html += f'<li><a href="{transition}">{escape(action)}</a></li>'
            save(transition, action, f'<p>{escape(message)}</p><a href="{filenames[target]}">Продолжить</a>')
        save(filenames[label], room.title, html + "</ol>")
    return output / "index.html"


def main():
    parser = argparse.ArgumentParser(description="Движок текстовой игры")
    parser.add_argument("format_file", type=Path)
    parser.add_argument("command", choices=["play", "dot", "web", "check"])
    parser.add_argument("--output", type=Path, default=Path("web_game"))
    args = parser.parse_args()
    rooms = load_world(args.format_file)
    if args.command == "play":
        play(rooms)
    elif args.command == "dot":
        print(to_dot(rooms))
    elif args.command == "web":
        print(export_web(rooms, args.format_file.parent, args.output))
    else:
        print("Тупики:", ", ".join(dead_ends(rooms)) or "нет")



from pathlib import Path

DATA = Path('data')

md = load_world(DATA / "game.md")
txt = load_world(DATA / "game.txt")
assert len(md) == len(txt) == 16
assert md["15"].actions[0][2] == txt["15"].actions[0][2] == "end"
assert txt["1"].actions[0][2] == "2"
choices = iter(("1", "1", "1", "1", "2", "1", "1"))
transcript = []
play(md, read=lambda _: next(choices), write=transcript.append)
assert transcript[-1] == "Вы выбрались!"
print(*transcript[-4:], sep="\n")
graph = to_dot(md)
Path("labyrinth.dot").write_text(graph, encoding="utf-8")
start_page = export_web(md, DATA, Path("web_game"))
assert start_page.is_file() and (start_page.parent / "end.html").is_file()
assert dead_ends(md) == dead_ends(txt) == []
cycle = parse_world("## [A](#1)\n* Туда [текст](#2)\n## [B](#2)\n* Назад [текст](#1)")
assert dead_ends(cycle) == ["1", "2"]
print("HTML:", start_page, "| Тупиков в исходных мирах нет")
```

```text
1. Проход на север.
2. Проход на юг.
3. Проход на запад.
Вы выбрались!
HTML: web_game\index.html | Тупиков в исходных мирах нет
```

### 8.1–8.3. Утилиты командной строки

**Вопрос:** Реализуйте аналоги `ls` и дерева каталогов в формате Graphviz. Добавьте замену парных кавычек в Markdown с защитой кода и чтением из стандартного ввода.

**Ответ:**

Примеры запуска: `python cli_tools.py ls -la data`, `python cli_tools.py tree data`, `python cli_tools.py quotes data/game.md`. Команда `quotes` без имени файла читает стандартный ввод, преобразованный текст печатается в стандартный вывод. Поддерживаются блоки с обратными апострофами, тильдами и отступом, а также встроенный код.

```python
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import stat
import sys


def human_size(size):
    for unit in ("Б", "КиБ", "МиБ", "ГиБ"):
        if size < 1024 or unit == "ГиБ":
            return f"{size:g} {unit}"
        size = round(size / 1024, 1)


def list_paths(args, paths=None):
    paths = args.paths if paths is None else paths
    failed = False
    for path in paths:
        try:
            expand = path.is_dir() and not args.directory
            entries = [(item.name, item) for item in path.iterdir()] if expand else [(str(path), path)]
            if expand and not (args.all or args.almost_all):
                entries = [(name, item) for name, item in entries if not name.startswith(".")]
            if expand and args.all:
                entries += [(".", path), ("..", path / "..")]
            def key(entry):
                name, item = entry
                info = item.lstat()
                return (-info.st_mtime if args.time else -info.st_size if args.size else 0,
                        name.casefold())
            entries.sort(key=key, reverse=args.reverse)
            if args.recursive or len(paths) > 1:
                print(f"{path}:")
            for name, item in entries:
                info = item.lstat()
                if args.classify:
                    name += "@" if item.is_symlink() else "/" if item.is_dir() else "*" if info.st_mode & stat.S_IXUSR else ""
                if args.long:
                    size = human_size(info.st_size) if args.human_readable else str(info.st_size)
                    date = datetime.fromtimestamp(info.st_mtime).strftime("%Y-%m-%d %H:%M")
                    print(f"{stat.filemode(info.st_mode)} {size:>12} {date} {name}")
                else:
                    print(name)
            if expand and args.recursive:
                children = [item for name, item in entries if name not in (".", "..")
                            and item.is_dir() and not item.is_symlink()]
                if children:
                    print()
                    failed |= list_paths(args, children)
        except OSError as error:
            print(f"ls: {error}", file=sys.stderr)
            failed = True
    return failed


def directory_dot(root):
    root = Path(root)
    if not root.exists():
        raise FileNotFoundError(root)
    lines = ["digraph Files {"]
    pending, next_id = [(root, 0, None)], 1
    while pending:
        path, node, parent = pending.pop()
        label = json.dumps(path.name or str(path), ensure_ascii=False)
        lines.append(f"  n{node} [label={label}];")
        if parent is not None:
            lines.append(f"  n{parent} -> n{node};")
        if not path.is_symlink() and path.is_dir():
            children = sorted(path.iterdir(), key=lambda p: p.name.casefold(), reverse=True)
            for child in children:
                pending.append((child, next_id, node))
                next_id += 1
    return "\n".join(lines + ["}"])


def smart_quotes(text):
    """Защищает fenced, отступный и inline-код, сохраняет непарные кавычки."""
    fence = None
    parts, prose = [], []

    def flush():
        if not prose:
            return
        chunk = "".join(prose)
        prose.clear()
        literals = list(re.finditer(r"(?<!\x60)(\x60+)(?!\x60)[\s\S]*?(?<!\x60)\1(?!\x60)", chunk))
        chars = list(chunk)
        opening, span = None, 0
        for i, char in enumerate(chars):
            while span < len(literals) and literals[span].end() <= i:
                span += 1
            if span < len(literals) and literals[span].start() <= i:
                continue
            if char != '"':
                continue
            backslashes, j = 0, i - 1
            while j >= 0 and chars[j] == "\\":
                backslashes += 1
                j -= 1
            if backslashes % 2:
                continue
            if opening is None:
                opening = i
            else:
                chars[opening], chars[i] = "«", "»"
                opening = None
        parts.append("".join(chars))

    for line in text.splitlines(keepends=True):
        marker = re.match(r"^ {0,3}(\x60{3,}|~{3,})([^\r\n]*)", line)
        if fence:
            parts.append(line)
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
        elif marker:
            flush()
            fence = marker[1]
            parts.append(line)
        elif line.startswith(("    ", "\t")):
            flush()
            parts.append(line)
        else:
            prose.append(line)
    flush()
    return "".join(parts)


def main():
    parser = argparse.ArgumentParser(description="Утилиты практического занятия №2")
    sub = parser.add_subparsers(dest="command", required=True)
    ls = sub.add_parser("ls", add_help=False)
    ls.add_argument("--help", action="help", help="показать справку")
    ls.add_argument("paths", type=Path, nargs="*", default=[Path(".")])
    for key, name, help_text in [
        ("a", "all", "показать все, включая . и .."),
        ("A", "almost-all", "показать скрытые, исключая . и .."),
        ("l", "long", "длинный формат"), ("h", "human-readable", "читаемые размеры"),
        ("R", "recursive", "рекурсивный обход"), ("t", "time", "сортировка по времени"),
        ("S", "size", "сортировка по размеру"), ("r", "reverse", "обратный порядок"),
        ("d", "directory", "показать сам каталог"), ("F", "classify", "суффиксы типов"),
    ]:
        ls.add_argument("-" + key, "--" + name, action="store_true", help=help_text)
    tree = sub.add_parser("tree")
    tree.add_argument("path", type=Path, nargs="?", default=Path("."))
    quotes = sub.add_parser("quotes")
    quotes.add_argument("files", nargs="*", type=Path)
    args = parser.parse_args()
    if args.command == "ls":
        raise SystemExit(int(list_paths(args)))
    if args.command == "tree":
        print(directory_dot(args.path))
    elif not args.files:
        sys.stdout.write(smart_quotes(sys.stdin.read()))
    else:
        for path in args.files:
            with path.open(encoding="utf-8", newline="") as stream:
                text = stream.read()
            sys.stdout.write(smart_quotes(text))



import subprocess

folder = Path("data")
tree = directory_dot(folder)
assert '"game.md"' in tree
Path("files.dot").write_text(tree, encoding="utf-8")
print("\n".join(tree.splitlines()[:8]))

tick = chr(96)
sample = f'Обычные "кавычки" и {tick}"код"{tick}.\n{tick*3}python\nprint("код")\n{tick*3}\nНепарная "'
result = smart_quotes(sample)
assert result == sample.replace('"кавычки"', '«кавычки»')
print(result)

run = subprocess.run([sys.executable, "-X", "utf8", "cli_tools.py", "ls", "-lh", "data"],
                     text=True, encoding="utf-8", capture_output=True, check=True)
assert "words.txt" in run.stdout
print(run.stdout)
```

````text
digraph Files {
  n0 [label="data"];
  n5 [label="game.md"];
  n0 -> n5;
  n4 [label="game.txt"];
  n0 -> n4;
  n3 [label="groups.csv"];
  n0 -> n3;
Обычные «кавычки» и `"код"`.
```python
print("код")
```
Непарная "
-rw-rw-rw-      2.6 КиБ 2026-12-01 14:30 game.md
-rw-rw-rw-        7 КиБ 2026-12-01 14:30 game.txt
-rw-rw-rw-       1014 Б 2026-12-01 14:32 groups.csv
-rw-rw-rw-    335.4 КиБ 2026-12-01 14:30 pushkin.txt
-rw-rw-rw-    943.4 КиБ 2026-12-01 14:30 words.txt
````
