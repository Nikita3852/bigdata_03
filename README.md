# Лабораторная работа 3. ELT-пайплайн

Студент: Билле Никита Андреевич, группа ПИм-251. Вариант 7.

Сценарий: прогнозирование спроса на электроэнергии, витрина к 06:00.  
Источник-аналог датасета: https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption  
Файлов данных в репозитории нет.

## Запуск

```text
pip install -r requirements.txt
jupyter notebook notebook.ipynb
python -m unittest tests/test_pipeline.py -v
```

Выбран вариант с ноутбуком, не docker-compose: один процесс считает тот же контракт, что ночной DAG. SQL модели лежит в `dbt/models/region_hour.sql`. Проверка повторного прогона описана в `ci/pipeline.yml`.

## Итог

Повтор прогона не увеличивает число строк. Отрицательная энергия уходит в DLQ.
