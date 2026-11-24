# Практическая работа № 8

### 1. Поиск и сортировка файлов

**Вопрос:** Реализуйте рекурсивный поиск файлов, фильтрацию по шаблону имени и минимальному размеру. Отсортируйте результат по имени, затем по относительному пути.

**Ответ:**

```python
import csv
import fnmatch
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from zipfile import ZipFile, ZIP_DEFLATED, BadZipFile

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "workspace"
DATA = WORK / "data"
OUTBOX = WORK / "outbox"
INBOX = WORK / "inbox"


def scan_files(folder: Path, pattern: str = "*", min_size: int = 0) -> list[dict]:
    """Рекурсивный поиск с фильтрами имени и размера, затем сортировка."""
    result = []
    for file in folder.rglob("*"):
        if not file.is_file():
            continue
        info = file.stat()
        if not fnmatch.fnmatch(file.name, pattern):
            continue
        if info.st_size < min_size:
            continue
        result.append({
            "name": file.name,
            "relative_path": str(file.relative_to(folder)),
            "size_bytes": info.st_size,
            "modified": datetime.fromtimestamp(info.st_mtime).isoformat(timespec="seconds"),
        })
    result.sort(key=lambda item: (item["name"], item["relative_path"]))
    return result
```

### 2. Вычисление SHA-256

**Вопрос:** Вычислите SHA-256 бинарного файла, читая его последовательно блоками по 4096 байт.

**Ответ:**

```python
def sha256_file(path: Path) -> str:
    """Получить SHA-256 бинарного файла по блокам по 4096 байт."""
    hasher = hashlib.sha256()
    with path.open("rb") as file:
        while True:
            chunk = file.read(4096)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()
```

### 3. Создание ZIP-пакета

**Вопрос:** Создайте ZIP с manifest.json и файлом files/<имя_файла>. Укажите отправителя, адресата, имя, размер, время создания и SHA-256.

**Ответ:**

```python
def create_package(source: Path, sender: str, recipient: str, outbox: Path = OUTBOX) -> Path:
    """Создать ZIP с manifest.json и files/<имя_файла>."""
    source = Path(source)
    if not source.is_file():
        raise FileNotFoundError(source)
    if not sender.isidentifier() or not recipient.isidentifier():
        raise ValueError("Используйте имя из букв, цифр и _; первый символ — не цифра")
    outbox.mkdir(parents=True, exist_ok=True)
    manifest = {
        "version": 1,
        "sender": sender,
        "recipient": recipient,
        "filename": source.name,
        "size_bytes": source.stat().st_size,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sha256": sha256_file(source),
    }
    package = outbox / f"{sender}__{recipient}__{source.stem}.zip"
    if package.exists():
        raise FileExistsError("Пакет с таким именем существует: " + str(package))
    with ZipFile(package, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        archive.write(source, arcname="files/" + source.name)
    return package
```

### 4. Безопасный приём файла

**Вопрос:** До сохранения проверьте имя файла, адресата, размер и SHA-256. При ошибке отклоните пакет; существующие файлы не перезаписывайте.

**Ответ:**

```python
def receive_package(package: Path, inbox: Path = INBOX, recipient: Optional[str] = None) -> Path:
    """Проверить пакет до записи; существующий файл не перезаписывать."""
    inbox.mkdir(parents=True, exist_ok=True)
    try:
        with ZipFile(package, "r") as archive:
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
            if not isinstance(manifest, dict) or manifest.get("version") != 1:
                raise ValueError("Неверный манифест или неподдерживаемая версия")
            name = manifest["filename"]
            if (not isinstance(name, str) or not name or name in (".", "..")
                    or Path(name).name != name
                    or any(char in name for char in '<>:"/\\|?*')
                    or any(ord(char) < 32 for char in name)
                    or name.endswith((".", " "))):
                raise ValueError("Небезопасное имя файла в манифесте")
            # Запрещаем специальные имена устройств Windows, включая CON.txt.
            reserved = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"}
            reserved.update("COM" + str(number) for number in range(1, 10))
            reserved.update("LPT" + str(number) for number in range(1, 10))
            if name.split(".")[0].upper() in reserved:
                raise ValueError("Имя файла зарезервировано системой")
            for field in ("sender", "recipient"):
                if not isinstance(manifest[field], str) or not manifest[field].isidentifier():
                    raise ValueError("Некорректное имя команды")
            if recipient is not None and manifest["recipient"] != recipient:
                raise ValueError("Пакет предназначен другой команде")
            if type(manifest["size_bytes"]) is not int or manifest["size_bytes"] < 0:
                raise ValueError("Некорректный размер в манифесте")
            expected_hash = manifest["sha256"]
            if (not isinstance(expected_hash, str) or len(expected_hash) != 64
                    or any(char not in "0123456789abcdef" for char in expected_hash)):
                raise ValueError("Некорректная контрольная сумма в манифесте")
            if archive.namelist().count("manifest.json") != 1 or archive.namelist().count("files/" + name) != 1:
                raise ValueError("Отсутствующие или повторяющиеся записи ZIP")
            content = archive.read("files/" + name)
            if len(content) != manifest["size_bytes"]:
                raise ValueError("Размер файла не совпадает с манифестом")
            if hashlib.sha256(content).hexdigest() != expected_hash:
                raise ValueError("SHA-256 не совпадает: файл повреждён или изменён")
    except (BadZipFile, KeyError, TypeError, UnicodeError, json.JSONDecodeError, RuntimeError) as error:
        raise ValueError("Некорректный ZIP-пакет или манифест") from error
    destination = inbox / name
    with destination.open("xb") as file:
        file.write(content)
    return destination
```

### 5. CSV-отчёт

**Вопрос:** Сохраните результаты поиска файлов в report.csv с помощью csv.DictWriter.

**Ответ:**

```python
def save_report(items: list[dict], path: Path) -> None:
    """Необязательное усложнение: сохранить отчёт CSV для второй команды."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["name", "relative_path", "size_bytes", "modified"]
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(items)
```

### 6. Обмен между компьютерами

**Вопрос:** Передайте файл партнёру, примите ответный пакет и проверьте целостность полученного файла.

**Ответ:** Моя команда — `team_A`, команда однокурсницы — `team_B`. Пакеты переданы через Telegram.

Исходящий пакет создан из учебного файла `notes.txt`:

```powershell
.\.venv\Scripts\python.exe file_exchange_starter.py pack --file notes.txt --sender team_A --recipient team_B
```

Пакет: `workspace/outbox/team_A__team_B__notes.zip`.

Однокурсница приняла его как `team_B`, затем создала ответ из `reply.txt` и передала `team_B__team_A__reply.zip`.

На моём компьютере выполнена команда:

```powershell
.\.venv\Scripts\python.exe file_exchange_starter.py receive --package workspace/transfer/team_B__team_A__reply.zip --recipient team_A
```

Результат:

```text
Принято: workspace/inbox/reply.txt
```

Проверка полученного файла:

```powershell
.\.venv\Scripts\python.exe -c "from pathlib import Path; from file_exchange_starter import sha256_file; print(sha256_file(Path('workspace/inbox/reply.txt')))"
```

| Файл | Размер, байт | SHA-256 |
|---|---:|---|
| Исходный notes.txt | 84 | `d2bc5eb722d041779bee8ea7f2e268af16fe51a89d89ef8f9946c03243d99777` |
| Принятый reply.txt | 100 | `409c55ddf3e9372c5836eef5631be464adf4db0a3ce519fb19e11d6d8395e85e` |

Содержимое принятого `reply.txt` совпадает с записью в ответном ZIP; его размер и SHA-256 совпадают с манифестом.

### 7. Проверка повреждённого пакета

**Вопрос:** Создайте повреждённую копию ZIP и убедитесь, что она отклоняется без сохранения файла.

**Ответ:** `tamper_demo.py` изменяет один байт содержимого, сохраняя исходный пакет и манифест.

```powershell
.\.venv\Scripts\python.exe tamper_demo.py workspace/outbox/team_A__team_B__notes.zip
.\.venv\Scripts\python.exe file_exchange_starter.py receive --package workspace/outbox/corrupted_team_A__team_B__notes.zip --recipient team_B
```

Результат проверки:

```text
ValueError: SHA-256 не совпадает: файл повреждён или изменён
```

Повреждённый файл не сохранён. Отказ также проверен отдельно во временном каталоге: после проверки он остался пустым.

### 8. Самопроверка

**Вопрос:** Запустите автоматические тесты и зафиксируйте результат.

**Ответ:**

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

```text
test_csv_unicode_round_trip_and_empty_report ... ok
test_existing_inbox_file_is_not_overwritten ... ok
test_existing_outbox_package_is_not_overwritten ... ok
test_hash_multiple_chunks_and_empty_file ... ok
test_invalid_manifest_and_zip ... ok
test_minimum_size_and_sort_ties ... ok
test_missing_entry_and_unsupported_version ... ok
test_round_trip_binary_unicode_and_manifest ... ok
test_unsafe_names ... ok
test_wrong_hash_with_correct_size ... ok
test_wrong_recipient ... ok
test_wrong_size ... ok
test_01_scan_pattern ... ok
test_02_sha256 ... ok
test_03_exchange ... ok
test_04_corrupted_file_is_rejected ... ok
test_05_csv_report ... ok

Ran 17 tests
OK
```

### 9. Вопрос для защиты

**Вопрос:** Чем бинарный файл отличается от текстового на уровне Python?

**Ответ:** В режиме rb читаются байты bytes. В текстовом режиме Python декодирует байты выбранной кодировкой и возвращает строки str.

### 10. Вопрос для защиты

**Вопрос:** Какие проблемы решает инструкция with?

**Ответ:** Она закрывает файл или архив при выходе из блока, в том числе при исключении.

### 11. Вопрос для защиты

**Вопрос:** Почему режим w опасен для существующего файла? Какой режим защищает от перезаписи?

**Ответ:** Режим w очищает существующий файл при открытии. Режим xb создаёт новый двоичный файл и выдаёт FileExistsError, если имя уже занято.

### 12. Вопрос для защиты

**Вопрос:** Чем отличается шаблон *.txt от реальной проверки формата?

**Ответ:** Шаблон проверяет только имя файла. Расширение .txt не гарантирует, что содержимое является текстом нужной кодировки.

### 13. Вопрос для защиты

**Вопрос:** Почему нельзя сразу сохранять содержимое полученного ZIP?

**Ответ:** Сначала нужно проверить безопасное имя, адресата, размер и SHA-256, чтобы не сохранить повреждённые данные или файл по опасному пути.

### 14. Вопрос для защиты

**Вопрос:** Подтверждает ли хеш личность отправителя?

**Ответ:** Нет. Хеш позволяет сравнить содержимое с контрольной суммой, но злоумышленник может заменить и файл, и хеш. Для подтверждения автора нужна цифровая подпись или другой механизм проверки подлинности.

### 15. Вопрос для защиты

**Вопрос:** Как работает последовательный обход?

**Ответ:** Path.rglob("*") перебирает объекты каталога и вложенных каталогов. is_file() оставляет файлы, fnmatch проверяет имя, st_size — размер; затем записи сортируются по имени и относительному пути.
