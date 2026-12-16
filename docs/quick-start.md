---
layout: default
title: Быстрый старт
---

## 1. Получите приложение

Установите Python 3.11 или новее и Git. Скачайте проект командой:

```sh
git clone https://github.com/Valdemar25/project.git
cd project
```

Если Git уже установлен, но проект скачан с сайта в ZIP-архиве, распакуйте архив и откройте терминал в его корневой папке (где находится файл requirements.txt).

## 2. Установите зависимости и запустите TaskList

**Linux и macOS**

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=src python -m flask --app tasklist run --host 127.0.0.1 --port 5000
```

Если в Alpine уже установлены пакеты python3 и py3-flask, виртуальное окружение не обязательно. Из папки проекта можно сразу выполнить:

```sh
PYTHONPATH=src python3 -m flask --app tasklist run --host 127.0.0.1 --port 5000
```

**Windows (PowerShell)**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m flask --app tasklist run --host 127.0.0.1 --port 5000
```

Оставьте терминал с запущенным процессом открытым. Перейдите в браузере по адресу [http://127.0.0.1:5000/](http://127.0.0.1:5000/).

## 3. Создайте первую задачу

1. В поле «Название задачи» напишите «Подготовить отчёт».
2. Нажмите «Добавить». Задача появится в разделе «Мои задачи».
3. Нажмите «Выполнить» — статус изменится на «Выполнена».
4. При желании нажмите «Вернуть в активные» или «Редактировать».

Чтобы остановить TaskList, нажмите Ctrl+C в терминале. При следующем запуске ваш список сохранится, если используется та же папка проекта.

Далее: [руководство пользователя](user-guide.html) · [частые вопросы](faq.html) · [на главную](index.html).
