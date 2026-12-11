# Лабораторная работа 3. ELT-пайплайн

Студент: Билле Никита Андреевич, группа ПИм-251. Вариант 7.

Сценарий: прогнозирование спроса на электроэнергии, витрина к 06:00.
Источник-аналог датасета: https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption
Файлов данных в репозитории нет.

## Состав

- `pipeline.py` — контракт ночной загрузки: идемпотентный ключ, серебро, DLQ, золотая витрина;
- `notebook.ipynb` — прогон пайплайна: идемпотентность, битый батч, schema drift, витрина;
- `tests/test_pipeline.py` — unittest по тому же модулю `pipeline`, не по копии кода;
- `dbt/models/region_hour.sql` — SQL витрины района и часа;
- `.github/workflows/ci.yml` — тесты и yaml-проверка на каждый пуш.

## Запуск

```text
pip install -r requirements.txt
jupyter notebook notebook.ipynb
python -m unittest discover -s tests -v
```

CI: `.github/workflows/ci.yml` гоняет те же тесты и yaml-проверку на GitHub.

## Итог

Повтор прогона не увеличивает ни серебро, ни DLQ. Отрицательная энергия уходит в DLQ. Метрики прогона — в блоке `## METRICS ##` ноутбука.
