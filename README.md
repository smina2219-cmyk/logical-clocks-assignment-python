# LAB 2 — Лабораторная работа №2 — логические и векторные часы

Проект реализует симуляцию трёх процессов `P1`, `P2` и `P3`, которые выполняют внутренние события и обмениваются сообщениями. Для каждого события сохраняются Lamport timestamp и vector clock.

## Возможности

- `LamportClock` с методами `increment()` и `update()`.
- `VectorClock` с покомпонентным обновлением и проверкой `happens_before`.
- Таблица событий и список пар причинно связанных событий.
- Версионируемое key-value хранилище.
- Детекция конкурентных обновлений ключа `x`.
- Стратегии разрешения конфликта LWW и Merge.
- Диаграмма времени для трёх процессов.

## Установка и запуск

```bash
python -m venv .venv
source .venv/bin/activate              # Windows: .venv\\Scripts\\activate
python -m pip install -r requirements.txt
python -m examples.run_assignment
```

Результаты сохраняются в `results/`: `events.csv`, `causal_pairs.csv`, `statistics.json`, `conflict_results.json` и `time_space_diagram.png`.

## Проверка

```bash
pytest -q
```

Сценарий конфликта начинается со значения `x = 0`. Процесс `P1` выполняет `x = x + 1`, а `P2` выполняет `x = x * 2`. Векторы `[1, 0, 0]` и `[0, 1, 0]` конкурентны. Для LWW в сценарии побеждает последнее физическое время, а Merge складывает значения и возвращает `1`.
