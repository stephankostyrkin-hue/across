"""Read-only SVG habit view, selectively adapted from Habitify Heatmap.

Upstream: justrelaxdc/tracker-habits-metrics, commit
 da4f3d30490c1e6ae8b8037e73cb65bd969a6280,
 src/components/controls/Heatmap.tsx (calendar-day generation/rendering).
Copyright (c) 2025 justrelaxdc. MIT; full notice accompanies this file.

This is not the Obsidian plugin. It has no file access, store, network,
write handlers, dependencies or streak scoring. Facts remain in the existing
journal; the input is an explicitly selected set of current facts.
"""
from datetime import date, timedelta
from html import escape
import re

VERSION = '0.1.1'
LABELS = {'done': 'сделано', 'partial': 'частично', 'skipped': 'пропущено по сообщению',
          'unknown': 'нет записи', 'mixed': 'разные сообщения, нужна сверка',
          'before-start': 'до выбранного начала', 'future': 'будущий день'}
ID_RE = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,95}')


def _text(value, maximum):
    if not isinstance(value, str) or len(value) > maximum:
        raise ValueError('Неверный текст или превышен защитный размер')
    if any(not (c in '\t\n\r' or '\u0020' <= c <= '\ud7ff'
                or '\ue000' <= c <= '\ufffd' or '\U00010000' <= c <= '\U0010ffff')
           for c in value):
        raise ValueError('Текст содержит недопустимые XML-символы')
    return value


def _id(value):
    if not isinstance(value, str) or not ID_RE.fullmatch(value):
        raise ValueError('Нужен неизменённый ID записи')
    return value


def _date(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('Нужна точная дата YYYY-MM-DD')
    return date.fromisoformat(value)


def build_heatmap(data):
    """Return dated cells and a derived SVG, without modifying any input."""
    if not isinstance(data, dict):
        raise ValueError('Нужен JSON-объект')
    habit_id = _id(data['habit_id'])
    title = _text(data['title'], 1024)
    if not title:
        raise ValueError('Нужно название')
    end = _date(data['end'])
    today = _date(data['today'])
    start = _date(data['start']) if 'start' in data else None
    if start is not None and start > today:
        raise ValueError('Начало привычки ещё не наступило')
    count = data['days']
    if type(count) is not int or not 1 <= count <= 366:
        raise ValueError('Защитный предел диапазона: от 1 до 366 дней')
    entries = data.get('entries', [])
    if not isinstance(entries, list) or len(entries) > 4096:
        raise ValueError('Нужны выбранные отметки, максимум 4096')
    by_date = {}
    by_id = {}
    for entry in entries:
        if not isinstance(entry, dict) or entry.get('habit_id') != habit_id:
            raise ValueError('Отметка относится к другой привычке')
        entry_id = _id(entry['id'])
        when = _date(entry['date'])
        if when > today or (start is not None and when < start):
            raise ValueError('Факт вне наступившего периода выбранной привычки')
        if entry.get('outcome') not in ('done', 'partial', 'skipped'):
            raise ValueError('Неизвестный исход не исправляется автоматически')
        _text(entry.get('text', ''), 4096)
        if entry_id in by_id:
            if by_id[entry_id] != entry:
                raise ValueError('Тот же ID содержит разные факты')
            continue
        by_id[entry_id] = entry
        by_date.setdefault(entry['date'], []).append(dict(entry))
    days = []
    for offset in range(count - 1, -1, -1):
        day = end - timedelta(days=offset)
        key = day.isoformat()
        found = by_date.get(key, [])
        outcomes = {entry['outcome'] for entry in found}
        if day > today:
            state = 'future'
        elif start is not None and day < start:
            state = 'before-start'
        elif len(outcomes) > 1:
            state = 'mixed'
        else:
            state = next(iter(outcomes)) if outcomes else 'unknown'
        days.append({'date': key, 'state': state, 'entries': found,
                     'is_start': start is not None and day == start})
    width = 540
    height = 110 + ((count + 13) // 14) * 38
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
             'role="img" aria-labelledby="habit-title habit-desc">',
             f'<title id="habit-title">{escape(title)}</title>',
             '<desc id="habit-desc">История выбранной привычки. Нет записи не означает пропуск. '
             'Производное представление, не отдельный журнал.</desc>',
             '<style>text{font-family:system-ui,sans-serif;fill:#333} '
             '.cell{fill:transparent;stroke:#aaa;stroke-width:1} '
             '.done{fill:#c5dedb;stroke:#39877d}.partial{fill:#e4efed;stroke:#39877d;stroke-dasharray:2 2} '
             '.skipped{fill:#ececec;stroke:#999}.unknown{stroke-dasharray:1 3} '
             '.mixed{stroke:#39877d;stroke-dasharray:5 2}.future,.before-start{opacity:.35} '
             '.start{stroke:#39877d;stroke-width:2} '
             '@media(prefers-color-scheme:dark){text{fill:#eee}.done{fill:#305d56}.partial{fill:#233e39}.skipped{fill:#383838}}</style>',
             f'<text x="12" y="25" font-size="18">{escape(title)}</text>',
             '<text x="12" y="48" font-size="11">Сплошная заливка: сделано · пунктир: частично · серая: пропущено</text>',
             '<text x="12" y="65" font-size="11">Нет отметки: нет записи. Пропуск не обнуляет предыдущие факты.</text>']
    for i, day in enumerate(days):
        x, y = 12 + (i % 14) * 37, 80 + (i // 14) * 38
        state = day['state']
        detail = '\n'.join(str(e.get('text', '')) for e in day['entries'])
        label = day['date'] + ': ' + LABELS[state] + (' · выбранное начало' if day['is_start'] else '')
        label += ('\n' + detail if detail else '')
        start_flag = 'true' if day['is_start'] else 'false'
        start_class = ' start' if day['is_start'] else ''
        parts += [f'<g data-date="{day["date"]}" data-state="{state}" data-start="{start_flag}"><title>{escape(label)}</title>',
                  f'<rect class="cell {state}{start_class}" x="{x}" y="{y}" width="30" height="28" rx="5"/>',
                  f'<text x="{x+15}" y="{y+18}" text-anchor="middle" font-size="11">{day["date"][-2:]}</text></g>']
    parts.append('</svg>')
    return {'habit_id': habit_id, 'title': title, 'days': days, 'svg': '\n'.join(parts)}


def main():
    """CLI reads only bounded stdin, writes only stdout/stderr."""
    import argparse
    import json
    import sys
    parser = argparse.ArgumentParser(description='Производная история привычки, без записи фактов')
    parser.add_argument('--format', choices=('svg', 'json'), default='svg')
    options = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError('Превышен защитный размер JSON 1 MiB')
        data = json.loads(raw.decode('utf-8'))
        result = build_heatmap(data)
    except (ValueError, KeyError, TypeError, OverflowError, RecursionError) as error:
        print(json.dumps({'status': 'error', 'message': str(error)}, ensure_ascii=False),
              file=sys.stderr)
        return 2
    print(result['svg'] if options.format == 'svg' else json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
