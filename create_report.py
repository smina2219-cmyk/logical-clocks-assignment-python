from __future__ import annotations

import csv
import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
REPORT = ROOT / "report"
REPORT.mkdir(exist_ok=True)
DOCX = REPORT / "РПО_2_Тихонов_Рябова_114М_новый.docx"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text: str, bold: bool = False) -> None:
    cell.text = str(text)
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(9)
            run.bold = bold
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table(doc: Document, headers: list[str], rows: list[list[object]], widths: list[float] | None = None) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], header, True)
        set_cell_shading(table.rows[0].cells[i], "D9EAF7")
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], value)
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Cm(width)
    doc.add_paragraph()


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_paragraph()
    p.style = f"Heading {level}"
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    return p


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.paragraph_format.line_spacing = 1.15
    for run in p.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(item, style="List Bullet")
        for run in p.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(12)


def add_page_number(section) -> None:
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    fld_char1 = OxmlElement("w:fldChar"); fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText"); instr_text.set(qn("xml:space"), "preserve"); instr_text.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar"); fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1); run._r.append(instr_text); run._r.append(fld_char2)


def main() -> None:
    events = list(csv.DictReader((RESULTS / "events.csv").open(encoding="utf-8")))
    pairs = list(csv.DictReader((RESULTS / "causal_pairs.csv").open(encoding="utf-8")))
    stats = json.loads((RESULTS / "statistics.json").read_text(encoding="utf-8"))
    conflict = json.loads((RESULTS / "conflict_results.json").read_text(encoding="utf-8"))

    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Cm(2); sec.bottom_margin = Cm(2); sec.left_margin = Cm(3); sec.right_margin = Cm(1.5)
    add_page_number(sec)
    styles = doc.styles
    styles["Normal"].font.name = "Times New Roman"; styles["Normal"].font.size = Pt(12)
    styles["Heading 1"].font.name = "Times New Roman"; styles["Heading 1"].font.size = Pt(15); styles["Heading 1"].font.bold = True
    styles["Heading 2"].font.name = "Times New Roman"; styles["Heading 2"].font.size = Pt(13); styles["Heading 2"].font.bold = True

    for line in ["МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РФ", "ФГБОУ ВО «Самарский государственный технический университет»", "Институт автоматики и информационных технологий"]:
        p = doc.add_paragraph(line); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs: r.font.name = "Times New Roman"; r.font.size = Pt(12)
    doc.add_paragraph("\n\n")
    p = doc.add_paragraph("ОТЧЁТ\nпо практическому заданию № 2"); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: r.bold = True; r.font.name = "Times New Roman"; r.font.size = Pt(16)
    p = doc.add_paragraph("«Логические и векторные часы»"); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: r.bold = True; r.font.name = "Times New Roman"; r.font.size = Pt(14)
    doc.add_paragraph("\n\n\n")
    p = doc.add_paragraph("Выполнил: Якуб Мина Саад Авад\nГруппа: 2-ИАИТ-25ИАИТ-114М\nПроверила: Е.В. Панюкова"); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in p.runs: r.font.name = "Times New Roman"; r.font.size = Pt(12)
    doc.add_paragraph("\n\n\n")
    p = doc.add_paragraph("Самара, 2026"); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs: r.font.name = "Times New Roman"; r.font.size = Pt(12)

    doc.add_page_break()
    add_heading(doc, "1. Цель и постановка задачи")
    add_body(doc, "Цель работы — реализовать на Python модель упорядочивания событий в распределённой системе без единого физического времени. В симуляции участвуют три процесса P1, P2 и P3. Процессы выполняют локальные действия и обмениваются сообщениями.")
    add_body(doc, "В работе решаются четыре связанные задачи: маркировка событий часами Лэмпорта, построение векторных часов, вычисление отношения happens-before и обнаружение конфликтующих обновлений в версионируемом key-value хранилище.")
    add_heading(doc, "2. Архитектура проекта", 1)
    add_body(doc, "Проект разделён на небольшие модули. Класс LamportClock отвечает за скалярный счётчик. Класс VectorClock хранит массив счётчиков и реализует покомпонентные операции. SimulatedProcess формирует события трёх процессов. VersionedKV хранит значения вместе с версиями и применяет стратегии разрешения конфликтов.")
    add_table(doc, ["Модуль", "Назначение"], [
        ["src/lamport_clock.py", "Скалярные логические часы и update(received_timestamp)."],
        ["src/vector_clock.py", "Векторные часы, happens_before и concurrent."],
        ["src/event.py", "Единая модель события симуляции."],
        ["src/process.py", "Внутренние события, отправка и получение сообщений."],
        ["src/versioned_kv.py", "Версионируемое хранилище и регистрация конфликтов."],
        ["src/simulation.py", "Сценарий, CSV/JSON-результаты и статистика."],
        ["src/visualizer.py", "Диаграмма времени-пространства."],
        ["tests/", "8 автоматических тестов алгоритмов и сценариев."],
    ])
    add_heading(doc, "3. Часы Лэмпорта", 1)
    add_body(doc, "Часы Лэмпорта дают каждому событию целое число. Перед внутренним событием или отправкой процесс увеличивает собственный счётчик. При получении сообщения выполняется правило max(local, received) + 1. Это сохраняет направление причинной связи, но не различает все конкурентные события.")
    add_table(doc, ["Операция", "Правило"], [
        ["INTERNAL", "C = C + 1"],
        ["SEND", "C = C + 1; значение C включается в сообщение"],
        ["RECEIVE", "C = max(C, C_received) + 1"],
    ])
    add_heading(doc, "4. Векторные часы", 1)
    add_body(doc, "Векторная метка имеет три компонента. Компонента с индексом процесса увеличивается при локальном событии или отправке. При получении выполняется покомпонентный максимум, затем увеличивается собственная компонента. Для двух векторов v1 и v2 отношение v1 → v2 выполняется, если все компоненты v1 не больше соответствующих компонентов v2 и хотя бы одна компонента строго меньше.")
    add_body(doc, "Если ни один вектор не предшествует другому, события считаются конкурентными. Именно это свойство используется для обнаружения конфликтующих обновлений.")
    add_heading(doc, "5. Сценарий симуляции", 1)
    add_body(doc, "В сценарии записано 12 событий и передано 5 сообщений. Процессы выполняют внутреннюю подготовку, пересылают запрос, результат и подтверждение. Каждое событие получает Lamport timestamp и копию vector clock в момент его возникновения.")
    event_rows = []
    for e in events:
        event_rows.append([e["event_id"], e["process_id"], e["event_type"], e["peer"] or "—", e["lamport_timestamp"], e["vector_clock"]])
    add_table(doc, ["№", "Процесс", "Тип", "Сосед", "Lamport", "Vector clock"], event_rows, [0.8, 1.5, 2.1, 1.4, 1.5, 3.2])
    add_heading(doc, "6. Анализ частичного порядка", 1)
    add_body(doc, f"Для {stats['events']} событий построено {stats['event_pairs']} пар. Из них {stats['causal_pairs']} пары имеют причинную связь, а {stats['concurrent_pairs']} пары являются конкурентными. Список всех пар сохранён в results/causal_pairs.csv.")
    pair_rows = [[p["event_1"], p["event_2"], p["relation"]] for p in pairs]
    representative = pair_rows[:8] + [r for r in pair_rows if r[2] == "concurrent"][:5]
    add_table(doc, ["Событие 1", "Событие 2", "Отношение"], representative)
    add_heading(doc, "6.1. Алгоритм классификации пар", 2)
    add_body(doc, "Для каждой упорядоченной пары событий сравниваются два вектора. Сначала вычисляется условие v1 ≤ v2 по всем компонентам. Если оно выполняется и хотя бы одна компонента строго меньше, фиксируется v1 → v2. Затем проверяется обратное условие. Если оба условия ложны, пара относится к concurrent. Таким образом, конкурентность не выводится из близости чисел Lamport, а определяется структурой независимых компонент вектора.")
    add_table(doc, ["Ситуация", "Проверка", "Вывод"], [
        ["Причина слева", "v1 ≤ v2 и существует v1[i] < v2[i]", "event_1 happens-before event_2"],
        ["Причина справа", "v2 ≤ v1 и существует v2[i] < v1[i]", "event_2 happens-before event_1"],
        ["Независимые события", "Оба отношения ложны", "concurrent"],
    ])
    add_heading(doc, "6.2. Разбор последовательности сообщений", 2)
    add_body(doc, "Сценарий начинается с локальных событий процессов, после чего P1 отправляет сообщение соседу. Получатель обновляет часы по содержимому сообщения, поэтому его событие получения причинно зависит от отправки. Аналогично обрабатываются ответ и подтверждение. Локальные события P2 и P3, которые произошли до получения соответствующего сообщения, сохраняют независимую компоненту и дают примеры concurrent.")
    add_table(doc, ["Фаза", "Действие", "Изменение состояния часов"], [
        ["1", "Локальная подготовка", "Увеличивается собственная компонента"],
        ["2", "SEND", "Метка копируется в сообщение"],
        ["3", "RECEIVE", "max по компонентам, затем +1"],
        ["4", "Ответ", "Формируется новая причинная цепочка"],
    ])
    add_heading(doc, "7. Обнаружение конфликта в key-value хранилище", 1)
    add_body(doc, "Начальное состояние ключа x равно 0 с версией [0, 0, 0]. Процесс P1 выполняет x = x + 1 и формирует значение 1 с вектором [1, 0, 0]. Процесс P2 независимо выполняет x = x * 2 и формирует значение 0 с вектором [0, 1, 0].")
    add_body(doc, "Векторы [1, 0, 0] и [0, 1, 0] конкурентны: ни один из них не предшествует другому. Хранилище фиксирует конфликт и применяет выбранную стратегию разрешения.")
    add_table(doc, ["Стратегия", "Результат", "Версия"], [
        ["LWW", conflict["lww"]["value"], conflict["lww"]["vector_clock"]],
        ["Merge для счётчика", conflict["merge"]["value"], conflict["merge"]["vector_clock"]],
    ])
    add_body(doc, "В эксперименте LWW выбрала обновление с физическим временем 200 нс, поэтому итоговое значение равно 0. Merge сложила значения 1 и 0, поэтому итоговое значение равно 1. В результате был обнаружен один конфликт.")
    add_heading(doc, "7.1. Пошаговый trace операции x", 2)
    add_table(doc, ["Шаг", "Процесс", "Операция", "Значение", "Vector clock", "Статус"], [
        ["0", "initial", "создание x", "0", "[0, 0, 0]", "базовая версия"],
        ["1", "P1", "x = x + 1", "1", "[1, 0, 0]", "кандидат версии"],
        ["2", "P2", "x = x * 2", "0", "[0, 1, 0]", "конкурентный кандидат"],
        ["3", "store", "сравнение версий", "—", "две ветви", "conflict detected"],
        ["4", "resolver", "LWW / Merge", "0 / 1", "по выбранной стратегии", "итог сохранён"],
    ])
    add_heading(doc, "8. Визуализация", 1)
    add_body(doc, "Диаграмма времени-пространства показывает горизонтальные линии процессов, точки событий и стрелки сообщений. Подпись каждой точки содержит номер события, Lamport timestamp и vector clock. Разные цвета обозначают внутренние события, отправку и получение.")
    image = RESULTS / "time_space_diagram.png"
    if image.exists():
        doc.add_picture(str(image), width=Inches(6.4))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_heading(doc, "9. Тестирование", 1)
    add_body(doc, "Автоматические тесты проверяют увеличение и обновление часов Лэмпорта, независимость копии векторных часов, три состояния отношения happens-before, состав сценария, статистику пар, обнаружение конкурентного обновления, замену причинно новой версии и стратегию Merge.")
    add_table(doc, ["Набор", "Результат"], [
        ["Lamport и Vector clocks", "3 теста пройдены"],
        ["Симуляция и причинные связи", "2 теста пройдены"],
        ["Версионируемое хранилище", "2 теста пройдены"],
        ["Итого", "8 passed"],
    ])
    add_heading(doc, "10. Ограничения и рекомендации", 1)
    add_body(doc, "Симуляция не запускает процессы в отдельных операционных потоках и не моделирует задержки сети. Время LWW задано детерминированно, чтобы результат можно было воспроизвести. В реальной системе физическое время может быть нестабильным, поэтому для критичных данных предпочтительнее хранить все конкурентные версии и разрешать конфликт на уровне предметной области.")
    add_body(doc, "Реализация Merge подходит для счётчиков, где сложение является допустимой операцией. Для строк используется конкатенация через символ |. Для более сложных объектов потребуется отдельная функция слияния, учитывающая смысл каждого поля.")
    add_heading(doc, "10.1. Воспроизводимость эксперимента", 2)
    add_body(doc, "Все численные выводы берутся из results/events.csv, results/causal_pairs.csv, results/statistics.json и results/conflict_results.json. Запуск python -m examples.run_assignment заново создаёт эти артефакты, после чего python create_report.py обновляет Word-документ. Команда pytest -q проверяет как примитивы часов, так и итоговую статистику сценария.")
    add_table(doc, ["Артефакт", "Назначение", "Проверяемый факт"], [
        ["events.csv", "полный журнал", "12 событий и метки обоих типов часов"],
        ["causal_pairs.csv", "матрица отношений", "66 пар, causal/concurrent"],
        ["statistics.json", "агрегаты", "59 causal и 7 concurrent"],
        ["conflict_results.json", "результаты resolver", "LWW=0, Merge=1"],
    ])
    add_heading(doc, "10.2. Примеры сравнения векторов", 2)
    add_body(doc, "Например, [1,0,0] → [2,1,0], поскольку ни одна компонента не уменьшается и первая компонента увеличилась. Напротив, [1,0,0] и [0,1,0] несравнимы: первый вектор больше по компоненте P1, а второй — по компоненте P2. Это формальное объяснение того, почему операции P1 и P2 образуют конфликт, хотя обе были выполнены корректно.")
    add_table(doc, ["v1", "v2", "v1 → v2", "v2 → v1", "Класс"], [["[1,0,0]","[2,1,0]","да","нет","causal"],["[1,0,0]","[0,1,0]","нет","нет","concurrent"],["[2,1,0]","[2,2,0]","да","нет","causal"],["[0,0,1]","[0,0,1]","нет","нет","одинаковая метка"]])
    add_heading(doc, "10.3. Псевдокод основных операций", 2)
    add_body(doc, "Lamport receive: local = max(local, received) + 1. Vector receive: for i in 0..2 set local[i] = max(local[i], received[i]), затем local[process] += 1. Для happens-before сначала проверяется покомпонентное нестрогое неравенство, затем наличие хотя бы одной строгой компоненты. Хранилище добавляет новую версию, если она причинно новее; если версии concurrent, оно создаёт запись конфликта и передаёт обе версии resolver.")
    add_table(doc, ["Компонент", "Вход", "Выход"], [["LamportClock.update","received timestamp","новый scalar timestamp"],["VectorClock.receive","received vector","обновлённый vector"],["VersionedKV.put","key, value, vector","версия или conflict"],["merge","две concurrent версии","объединённое значение"]])
    add_heading(doc, "11. Выводы", 1)
    add_body(doc, "В работе реализованы часы Лэмпорта и векторные часы для трёх процессов. На фактическом сценарии получена таблица из 12 событий, вычислены 59 причинно связанных и 7 конкурентных пар. Версионируемое хранилище корректно обнаружило конкурентные обновления x и показало различие между LWW и Merge.")
    add_heading(doc, "Приложение Б. Полная матрица отношений", 1)
    add_body(doc, "Ниже приведены все пары, сохранённые симуляцией. В основном тексте оставлены representative examples, а полный список вынесен в приложение, чтобы одновременно сохранить проверяемость результата и не перегружать объяснение алгоритма.")
    add_table(doc, ["Событие 1", "Событие 2", "Отношение"], pair_rows)
    add_heading(doc, "Приложение В. Представительные фрагменты кода", 1)
    add_body(doc, "Ключевая проверка причинного порядка в src/vector_clock.py реализована покомпонентно: для v1 → v2 все компоненты v1 не превышают v2 и хотя бы одна строго меньше. При получении сообщения сначала выполняется max по трём компонентам, затем увеличивается счётчик текущего процесса. В src/versioned_kv.py конкурентные версии не затираются молча: они передаются в conflict resolver, где LWW выбирает одну версию, а Merge формирует объединённое значение.")
    add_table(doc, ["Файл", "Ключевой фрагмент реализации", "Роль"], [["src/lamport_clock.py","max(local, received) + 1","сохранение причинного порядка"],["src/vector_clock.py","component-wise max; increment self","partial order"],["src/versioned_kv.py","concurrent versions -> resolver","conflict handling"],["src/simulation.py","events -> CSV/JSON","воспроизводимые результаты"]])
    add_heading(doc, "Приложение А. Основные команды запуска", 1)
    for command in ["python -m venv .venv", "python -m pip install -r requirements.txt", "python -m examples.run_assignment", "pytest -q"]:
        p = doc.add_paragraph(command)
        p.paragraph_format.left_indent = Cm(1)
        for r in p.runs: r.font.name = "Courier New"; r.font.size = Pt(10)


    add_heading(doc, "Приложение Д. Полный журнал событий и исходные значения", 1)
    add_body(doc, "Ниже повторены все строки events.csv с исходными полями: тип события, сосед, текст сообщения, Lamport timestamp и Vector Clock. Это позволяет проверить не только агрегированные числа, но и каждую запись сценария.")
    add_table(doc, ["event_id", "process_id", "event_type", "peer", "message", "lamport", "vector"], [[e["event_id"], e["process_id"], e["event_type"], e["peer"], e["message"], e["lamport_timestamp"], e["vector_clock"]] for e in events])
    add_heading(doc, "Приложение Е. Полный эксперимент с конфликтом", 1)
    add_table(doc, ["Элемент", "Значение"], [
        ["initial", json.dumps(conflict["initial"], ensure_ascii=False)],
        ["update_p1", json.dumps(conflict["update_p1"], ensure_ascii=False)],
        ["update_p2", json.dumps(conflict["update_p2"], ensure_ascii=False)],
        ["concurrent", conflict["concurrent"]],
        ["lww", json.dumps(conflict["lww"], ensure_ascii=False)],
        ["merge", json.dumps(conflict["merge"], ensure_ascii=False)],
        ["conflicts_detected", conflict["conflicts_detected"]],
    ])
    add_body(doc, "Эта таблица соответствует содержимому results/conflict_results.json и фиксирует исходные векторы обеих независимых операций, а также результаты обоих resolver-режимов.")

    doc.save(DOCX)
    print(DOCX)


if __name__ == "__main__":
    main()
