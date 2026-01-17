## **Использование**
python archiver.py --mode <режим> --source <путь\_исходника> --target <путь\_цели> [опции]

## **Аргументы командной строки (CLI)**

|**Аргумент**|**Описание**|**Возможные значения**|**Обязателен?**|
| :- | :- | :- | :- |
|**--mode**|Определяет основное действие утилиты.|compress, decompress|**Да**|
|**--source**|Путь к исходному файлу или директории, который необходимо обработать.|Любой валидный путь|**Да**|
|**--target**|Целевая **директория**, в которую будет сохранен результат операции.|Любой валидный путь|**Да**|
|**--algorithm**|Алгоритм сжатия. **Требуется только для режима compress**.|zst, bz2|Только для compress|
|**--benchmark**|Флаг (без значения), включает замер времени выполнения операции.||Нет|
## **Примеры запуска**
### **1. Архивация директории с Zstandard (Zst)**
python archiver.py --mode compress --source MyProject --target archives --algorithm zst --benchmark

### **2. Распаковка архива Tar + Bzip2**
python archiver.py --mode decompress --source backup/data.tar.bz2 --target extracted

### **3. Сжатие одного файла с Bzip2**
python archiver.py --mode compress --source log.txt --target output --algorithm bz2

### **4. Декомпрессия одиночного файла Zstandard**
python archiver.py --mode decompress --source settings.json.zst --target config

### **5. Запуск в интерактивном режиме**
python archiver.py
