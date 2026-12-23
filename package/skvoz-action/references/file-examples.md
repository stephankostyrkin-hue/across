# Инженерные примеры файлового помощника

Этот материал нужен только при явной проверке или изменении программной механики. Не исполняй его ради обычного сохранения дела, дневника или картинки. Он создаёт вымышленные тестовые данные и проверяет API, а не помогает с текущей личной задачей. Для обычной записи используй короткий клиент в [файловом договоре](file-contract.md#operational-client).

## Проверенный вымышленный пример

Пример не зависит от проекта автора. Сохрани единственный блок Python ниже как `check_examples.py` в разрешённой тестовой папке. Через `terminal` запусти `python3 -B <путь-к-примеру> --skill-dir <каталог-установленного-SKILL.md> --fixtures <существующая-разрешённая-тестовая-папка>`. Аргументы передавай отдельно или заключай пути в кавычки. Нужны Python 3.9+ и macOS/Linux; это необязательная инженерная проверка. Скрипт создаёт только новый временный вымышленный дом внутри явно указанной тестовой папки, не читает личные данные и оставляет свидетельства там. Не указывай личный дом в качестве тестовой папки. Искусственный обрыв использует существующий `Store.fault`; это проверка механики файлов, не реальный диалог/интеграция.

```python
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument('--skill-dir', type=Path, required=True)
parser.add_argument('--fixtures', type=Path, required=True)
args = parser.parse_args()
skill_dir = args.skill_dir.resolve(strict=True)
FIX = args.fixtures.resolve(strict=True)
module = skill_dir / 'scripts/skvoz_files.py'
if not FIX.is_dir() or not (skill_dir / 'SKILL.md').is_file() or not module.is_file():
    parser.error('Expected an existing fixture directory and a complete skill package')
permitted_root = Path(tempfile.mkdtemp(prefix='invented-', dir=FIX))
home = permitted_root / 'home'
view_root = permitted_root / 'views'
spec = importlib.util.spec_from_file_location('contract_files', module)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
store = m.Store(permitted_root, home, view_root=view_root, writable=True)
observed = []

def cli(action, request=None, *flags, code=0):
    command = [sys.executable, '-B', str(module), '--root', str(permitted_root),
               '--home', str(home), '--views', str(view_root), action, *flags]
    run = subprocess.run(command, input=json.dumps(request, ensure_ascii=False)
                         if request is not None else '', text=True,
                         capture_output=True, timeout=10)
    observed.append(dict(command=command, request=request, returncode=run.returncode,
                         stdout=run.stdout, stderr=run.stderr))
    assert run.returncode == code, observed[-1]
    return json.loads(run.stdout or run.stderr)

def conflict(call):
    try:
        call()
    except m.Conflict:
        return
    raise AssertionError('Expected Conflict')

# CLI put/get; новый task, вторая задача и подзадача с тем же parent ID.
request = dict(operation_id='task-new', record_id='task-a',
               body='Вымышленное письмо: НЕ закончено.\r\n', kind='task',
               source='invented:example', status='partial')
first = cli('put', request)['record']
assert cli('get', None, '--id', 'task-a') == first
cli('put', dict(operation_id='task-b-new', record_id='task-b', body='Вымышленное второе дело'))
cli('put', dict(operation_id='sub-new', record_id='sub-a', body='Вымышленный заголовок',
                links={'parent': 'task-a'}))
assert store.get('sub-a')['link_versions'] == {'parent': 1}
# Точный повтор до/после обновления: ни дубля, ни повторной записи цели.
path = home / 'records/task-a.md'
mtime = path.stat().st_mtime_ns
assert cli('put', request)['record'] == first
assert path.stat().st_mtime_ns == mtime
assert len(list((home / 'records').glob('*.md'))) == 3
second = cli('put', dict(operation_id='task-update', record_id='task-a',
    body='Вымышленный частичный результат', kind='task', source='invented:example',
    status='partial', expected_version=first['version'],
    expected_hash=first['content_hash']))['record']
assert second['version'] == 2
mtime = path.stat().st_mtime_ns
assert cli('put', request)['record'] == first
assert path.stat().st_mtime_ns == mtime
assert store.get('task-a')['version'] == 2
assert cli('get', None, '--id', 'task-a', '--version', '1') == first
stale = cli('put', dict(operation_id='stale-update', record_id='task-a',
    body='Не должно записаться', expected_version=1,
    expected_hash=first['content_hash']), code=2)
assert stale['error'] == 'Conflict'
assert store.get('task-a') == second
conflict(lambda: store.put('stale-hash', 'task-a', 'Нет',
                           expected_hash=first['content_hash']))
try:
    store.put('task-new', 'task-a', 'Другой payload')
except ValueError:
    pass
else:
    raise AssertionError('Different payload accepted')

# Ручная правка: даже свежий hash не разрешает её усыновить.
path.write_bytes(path.read_bytes() + b'\nINVENTED MANUAL')
manual = path.read_bytes()
read_manual = store.get('task-a')
conflict(lambda: store.put('manual-update', 'task-a', 'Нет',
    expected_version=read_manual['version'], expected_hash=read_manual['content_hash']))
assert path.read_bytes() == manual

# Неизменный оригинал, отдельные correction/analysis и устаревший обзор.
body = ('НЕ сделал. Только заголовок 🧪\r\n'
        'Незаконченная мысль\n\n')
store.put('diary-new', 'day-a', body, kind='diary-original', source='invented:voice')
original_path = home / 'records/day-a.md'
original = original_path.read_bytes()
store.put('analysis-new', 'analysis-a', 'Вымышленный разбор v1', kind='analysis',
          links={'source': 'day-a'})
store.put('review-new', 'review-a', 'Вымышленный обзор', kind='review',
          dependencies={'analysis-a': 1})
store.put('correction-new', 'correction-a', 'Вымышленная поправка автора',
          kind='correction', links={'source': 'day-a'})
analysis = store.get('analysis-a')
store.put('analysis-update', 'analysis-a', 'Вымышленный разбор v2', kind='analysis',
          expected_version=analysis['version'], expected_hash=analysis['content_hash'],
          links={'source': 'day-a', 'correction': 'correction-a'})
conflict(lambda: store.put('original-overwrite', 'day-a', 'Нет',
                           kind='diary-original', expected_version=1))
assert original_path.read_bytes() == original
assert store.get('day-a')['body'].encode('utf-8') == body.encode('utf-8')
assert store.get('analysis-a', version=1) == analysis
assert store.get('review-a')['stale_dependencies'] == ['analysis-a']
assert store.get('review-a')['stale'] is True

# Неизвестный исход: искусственный обрыв после эффекта, CLI recover без повтора.
def crash(stage):
    if stage == 'after_effect':
        raise RuntimeError('invented interruption')
store.fault = crash
try:
    store.put('unknown-outcome', 'recovered-a', 'Вымышленный сохранённый текст')
except RuntimeError:
    pass
else:
    raise AssertionError('Interruption missing')
recovered_path = home / 'records/recovered-a.md'
written = recovered_path.read_bytes()
mtime = recovered_path.stat().st_mtime_ns
assert cli('recover', None, '--op', 'unknown-outcome')['status'] == 'applied'
assert recovered_path.read_bytes() == written
assert recovered_path.stat().st_mtime_ns == mtime
assert cli('put', dict(operation_id='unknown-outcome', record_id='recovered-a',
                       body='Вымышленный сохранённый текст'))['status'] == 'applied'
assert recovered_path.stat().st_mtime_ns == mtime
# Обрыв до эффекта: recover ничего не создаёт.
store.fault = lambda stage: (_ for _ in ()).throw(RuntimeError('invented before'))
try:
    store.put('before-outcome', 'not-written', 'Нет эффекта')
except RuntimeError:
    pass
else:
    raise AssertionError('Interruption missing')
assert cli('recover', None, '--op', 'before-outcome', code=2)['status'] == 'not_applied'
assert not (home / 'records/not-written.md').exists()
store.fault = lambda stage: None

# CLI project: init/auto/explicit_refresh; ручная правка и конфликт сохраняются.
for page, slug in [('Сегодня', 'today'), ('Неделя', 'week')]:
    assert cli('project', dict(operation_id=slug+'-init', page=page,
        body='Вымышленное начало', mode='init'))['status'] == 'applied'
    assert cli('project', dict(operation_id=slug+'-auto', page=page,
        body='Вымышленное обновление', mode='auto'))['status'] == 'applied'
assert cli('project', dict(operation_id='course-init', page='Мой курс',
    body='Вымышленный выбранный курс', mode='init'))['status'] == 'applied'
course = view_root / 'Мой курс.md'
course_before = course.read_bytes()
assert cli('project', dict(operation_id='course-auto', page='Мой курс',
    body='Не заменять', mode='auto'))['status'] == 'skipped'
assert course.read_bytes() == course_before
assert cli('project', dict(operation_id='course-explicit', page='Мой курс',
    body='Вымышленная явная редакция', mode='explicit_refresh'))['status'] == 'applied'
assert course.read_bytes() == 'Вымышленная явная редакция'.encode('utf-8')
for page, slug in [('Опоры', 'support'), ('Как мне помогать', 'help')]:
    assert cli('project', dict(operation_id=slug+'-init', page=page,
        body='Вымышленный выбранный текст', mode='init'))['status'] == 'applied'
today = view_root / 'Сегодня.md'
today.write_bytes(b'INVENTED MANUAL TODAY')
for mode in ['auto', 'explicit_refresh']:
    result = cli('project', dict(operation_id='manual-'+mode, page='Сегодня',
        body='Вымышленное предложение', mode=mode), code=2)
    assert result['status'] == 'conflict'
    assert today.read_bytes() == b'INVENTED MANUAL TODAY'
    assert (home / result['proposed']).read_bytes() == 'Вымышленное предложение'.encode('utf-8')
# Существующая неучтённая страница также не принимается.
other_home = permitted_root / 'other-home'
other_views = permitted_root / 'other-views'
other_views.mkdir()
preexisting = other_views / 'Неделя.md'
preexisting.write_bytes(b'INVENTED PREEXISTING')
other = m.Store(permitted_root, other_home, view_root=other_views)
assert other.sync_projection('no-adopt', 'Неделя', 'Нет', mode='init')['status'] == 'conflict'
assert preexisting.read_bytes() == b'INVENTED PREEXISTING'
# Частичный исход представления: recover завершает baseline, не переписывает страницу.
store.fault = crash
try:
    store.sync_projection('projection-unknown', 'Опоры', 'Вымышленная новая опора',
                          mode='explicit_refresh')
except RuntimeError:
    pass
else:
    raise AssertionError('Interruption missing')
support = view_root / 'Опоры.md'
mtime = support.stat().st_mtime_ns
assert cli('recover', None, '--op', 'projection-unknown')['status'] == 'applied'
assert support.stat().st_mtime_ns == mtime
baseline = json.loads((home / 'projections/Опоры.json').read_text())
assert baseline['hash'] == m.digest(support.read_bytes())
store.fault = lambda stage: None

# Явный экспорт при остановленном писателе; read-only get и export_home.
readonly = m.Store(permitted_root, home, view_root=view_root, writable=False)
assert readonly.get('day-a')['body'] == body
exported = cli('export')
assert exported == m.export_home(permitted_root, home)
assert exported == readonly.export()
assert set(exported) == {'schema_version', 'helper_version', 'records', 'versions'}
assert exported['schema_version'] == 1 and exported['helper_version'] == '0.1.1'
assert len(exported['records']) == 8
assert len(exported['versions']) == 10
assert next(x for x in exported['records'] if x['id']=='sub-a')['links'] == {'parent':'task-a'}
assert original_path.read_bytes() == original
assert path.read_bytes() == manual
(permitted_root / 'observed-cli.json').write_text(
    json.dumps(observed, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(dict(status='PASS', cli_calls=len(observed),
    records=len(exported['records']), versions=len(exported['versions']),
    fixture=str(permitted_root), original_sha256=m.digest(original),
    manual_sha256=m.digest(manual), checks=[
      'exact replay no duplicate/no rewrite', 'guarded update/stale rejection',
      'manual record preserved', 'diary original unchanged/correction/analysis/history',
      'dependency stale', 'recover applied/not_applied/projection baseline',
      'projection init/auto/explicit_refresh', 'course auto skipped',
      'manual view conflict/proposal preserved', 'unmanaged view not adopted',
      'CLI put/get/recover/project/export', 'read-only/full export limits']),
    ensure_ascii=False))
```

Проверка этого блока не подтверждает разрешения настоящего дома, работу Obsidian, календаря, диалогов, обычного нового Desktop-входа, независимую приёмку или готовность всего продукта. Экспорт ручной правки читает её как есть, но не узаконивает последующее обновление и не переписывает исторические версии.
