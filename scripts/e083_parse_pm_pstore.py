#!/usr/bin/env python3
# E-083: parse pstore console-ramoops and E-080/E-077 marker after a pm_test platform hang.
# Usage: python e083_parse_pm_pstore.py <console-ramoops file> [marker file] [--json]
import json
import re
import sys

CALL_RE = re.compile(r'calling\s+(?P<dev>\S.*?)\+\s+@\s+(?P<pid>\d+),\s+parent:\s*(?P<parent>.+?)\s*$')
RET_RE = re.compile(r'call\s+(?P<dev>\S.*?)\+\s+returned\s+(?P<err>-?\d+)\s+after\s+(?P<usec>\d+)\s+usecs')
ENTRY_RE = re.compile(r'PM: suspend entry\s+(?P<ts>.+?)\s*$')
EXIT_RE = re.compile(r'PM: suspend exit\s+(?P<ts>.+?)\s*$')
DEV_DONE_RE = re.compile(r'PM: suspend of devices complete after\s+(?P<ms>[0-9.]+)\s+msecs')
RES_DONE_RE = re.compile(r'PM: resume of devices complete after\s+(?P<ms>[0-9.]+)\s+msecs')
WAIT_RE = re.compile(r'suspend debug: Waiting for\s+(?P<sec>\d+)\s+second')
FAIL_RE = re.compile(r'PM: (?P<phase>late|noirq) suspend of devices failed')


def _clean(text):
    return text.replace('\x00', '').replace('\r', '')


def parse_pm(text):
    lines = _clean(text).splitlines()
    events = []
    pending = []
    calls = []
    returns = []
    entry = None
    exit_ = None
    dev_done = None
    res_done = None
    wait = None
    failed = []
    last_pm_line = ''
    for idx, line in enumerate(lines):
        m = ENTRY_RE.search(line)
        if m:
            entry = {'idx': idx, 'ts': m.group('ts'), 'line': line.strip()}
            events.append({'kind': 'entry', 'idx': idx, 'text': 'suspend entry ' + m.group('ts')})
            last_pm_line = line.strip()
            continue
        m = EXIT_RE.search(line)
        if m:
            exit_ = {'idx': idx, 'ts': m.group('ts'), 'line': line.strip()}
            events.append({'kind': 'exit', 'idx': idx, 'text': 'suspend exit ' + m.group('ts')})
            last_pm_line = line.strip()
            continue
        m = DEV_DONE_RE.search(line)
        if m:
            dev_done = {'idx': idx, 'ms': float(m.group('ms')), 'line': line.strip()}
            events.append({'kind': 'devices_complete', 'idx': idx, 'text': 'devices complete ' + m.group('ms') + ' ms'})
            last_pm_line = line.strip()
            continue
        m = RES_DONE_RE.search(line)
        if m:
            res_done = {'idx': idx, 'ms': float(m.group('ms')), 'line': line.strip()}
            events.append({'kind': 'resume_complete', 'idx': idx, 'text': 'resume complete ' + m.group('ms') + ' ms'})
            last_pm_line = line.strip()
            continue
        m = WAIT_RE.search(line)
        if m:
            wait = {'idx': idx, 'sec': int(m.group('sec')), 'line': line.strip()}
            events.append({'kind': 'test_wait', 'idx': idx, 'text': 'test wait ' + m.group('sec') + ' s'})
            last_pm_line = line.strip()
            continue
        m = FAIL_RE.search(line)
        if m:
            failed.append({'idx': idx, 'phase': m.group('phase'), 'line': line.strip()})
            events.append({'kind': 'suspend_failed', 'idx': idx, 'text': 'suspend failed ' + m.group('phase')})
            last_pm_line = line.strip()
            continue
        m = CALL_RE.search(line)
        if m:
            item = {'dev': m.group('dev').strip(), 'pid': int(m.group('pid')), 'parent': m.group('parent').strip(), 'idx': idx}
            calls.append(item)
            pending.append(item)
            events.append({'kind': 'calling', 'idx': idx, 'dev': item['dev'], 'text': 'calling ' + item['dev'] + '+'})
            last_pm_line = line.strip()
            continue
        m = RET_RE.search(line)
        if m:
            dev = m.group('dev').strip()
            item = {'dev': dev, 'err': int(m.group('err')), 'usec': int(m.group('usec')), 'idx': idx}
            returns.append(item)
            for j, p in enumerate(pending):
                if p['dev'] == dev:
                    pending.pop(j)
                    break
            events.append({'kind': 'returned', 'idx': idx, 'dev': dev, 'err': item['err'], 'usec': item['usec'], 'text': 'returned ' + dev + '+'})
            last_pm_line = line.strip()
            continue
    return {
        'line_count': len(lines),
        'entry': entry, 'exit': exit_, 'devices_complete': dev_done, 'resume_complete': res_done,
        'test_wait': wait, 'failed': failed, 'calls': calls, 'returns': returns, 'pending': pending,
        'events': events, 'last_pm_line': last_pm_line.strip(),
    }


def parse_marker(text):
    lines = [l.strip() for l in _clean(text).splitlines() if l.strip()]
    out = {'lines': lines, 'start': False, 'armed': False, 'returned': False, 'restored': False, 'armed_pm_print_times': None}
    for l in lines:
        if l.startswith('START'):
            out['start'] = True
        elif l.startswith('ARMED'):
            out['armed'] = True
            m = re.search(r'pm_print_times=(\S+)', l)
            if m:
                out['armed_pm_print_times'] = m.group(1)
        elif l.startswith('RETURNED'):
            out['returned'] = True
        elif l.startswith('RESTORED'):
            out['restored'] = True
    return out


def classify(pm, marker):
    entry = pm['entry']
    exit_ = pm['exit']
    pending = pm['pending']
    wait = pm['test_wait']
    m_ret = bool(marker and marker.get('returned'))
    m_armed = bool(marker and marker.get('armed'))
    pm_times_ok = bool(marker and marker.get('armed_pm_print_times') == '1')
    exited = bool(exit_ and (not entry or exit_['idx'] > entry['idx']))
    if exited or m_ret:
        verdict = 'RETURNED'
        if m_ret and not exited:
            reason = 'marker says RETURNED; console ring has no complete suspend exit (possible ring truncation)'
        else:
            reason = 'suspend exit present; echo mem returned (check marker for rc and restored settings)'
        return {'verdict': verdict, 'candidate': None, 'reason': reason}
    if pending:
        dev = pending[-1]['dev']
        reason = 'unmatched calling for %s; hang likely inside this device callback during late/noirq path' % dev
        if m_armed and not pm_times_ok:
            reason += ' (WARN: ARMED pm_print_times is not 1; callback lines may be incomplete)'
        return {'verdict': 'HANG_IN_CALLBACK', 'candidate': dev, 'reason': reason}
    if wait is not None:
        return {'verdict': 'HANG_AFTER_TEST_WAIT_BEFORE_RESUME', 'candidate': None, 'reason': 'all callback calls matched and 5s test wait reached; no suspend exit -> hang between wait and first resume callback'}
    if entry is not None:
        if m_armed and not pm_times_ok:
            return {'verdict': 'UNKNOWN_DEBUG_DISABLED', 'candidate': None, 'reason': 'suspend entry with no callback lines but marker ARMED pm_print_times is not 1; enable pm_print_times and retry'}
        return {'verdict': 'HANG_BEFORE_FIRST_CALLBACK', 'candidate': None, 'reason': 'suspend entry present but no callback calling lines: suspect pre-callback path (suspend_device_irqs, wakeup arm, platform_suspend_prepare, or dpm_suspend_late entry)'}
    if pending:
        dev = pending[-1]['dev']
        return {'verdict': 'HANG_IN_CALLBACK', 'candidate': dev, 'reason': 'unmatched calling for %s (console ring lacks suspend entry; truncated ring)' % dev}
    return {'verdict': 'NO_PM_EVIDENCE', 'candidate': None, 'reason': 'no PM suspend entry/calling/exit lines found; pstore may be empty or overwritten'}


def render(path, pm_text, marker_path=None, marker_text=None):
    pm = parse_pm(pm_text)
    marker = parse_marker(marker_text) if marker_text is not None else None
    verdict = classify(pm, marker)
    out = []
    out.append('== E-083 PM pstore analysis ==')
    out.append('pstore=%s bytes=%d lines=%d' % (path, len(pm_text.encode('utf-8', 'replace')), pm['line_count']))
    out.append('marker=%s' % (marker_path or '(none)'))
    if marker is not None:
        out.append('marker_flags: START=%s ARMED=%s RETURNED=%s RESTORED=%s armed_pm_print_times=%s' % (marker['start'], marker['armed'], marker['returned'], marker['restored'], marker['armed_pm_print_times']))
        for l in marker['lines']:
            out.append('  ' + l)
    out.append('verdict=%s' % verdict['verdict'])
    if verdict['candidate']:
        out.append('candidate_device=%s' % verdict['candidate'])
    out.append('reason=%s' % verdict['reason'])
    out.append('suspend_entry=%s' % ('yes @%d' % pm['entry']['idx'] if pm['entry'] else 'no'))
    out.append('suspend_exit=%s' % ('yes @%d' % pm['exit']['idx'] if pm['exit'] else 'no'))
    out.append('devices_complete=%s' % (str(pm['devices_complete']['ms']) + ' ms' if pm['devices_complete'] else 'no'))
    out.append('resume_complete=%s' % (str(pm['resume_complete']['ms']) + ' ms' if pm['resume_complete'] else 'no'))
    out.append('test_wait=%s' % (str(pm['test_wait']['sec']) + ' s' if pm['test_wait'] else 'no'))
    out.append('calls=%d returns=%d pending=%d' % (len(pm['calls']), len(pm['returns']), len(pm['pending'])))
    if pm['pending']:
        out.append('unmatched_calls:')
        for p in pm['pending']:
            out.append('  dev=%s parent=%s pid=%s line=%d' % (p['dev'], p['parent'], p['pid'], p['idx'] + 1))
    out.append('last_pm_line=%s' % pm['last_pm_line'])
    out.append('last_events:')
    for ev in pm['events'][-25:]:
        out.append('  %5d %-18s %s' % (ev['idx'] + 1, ev['kind'], ev['text']))
    return '\n'.join(out) + '\n', {'pstore': path, 'marker': marker_path, 'pm': pm, 'marker_data': marker, 'verdict': verdict}


def main(argv):
    args = [a for a in argv[1:] if a != '--json']
    as_json = '--json' in argv[1:]
    if len(args) < 1:
        print('usage: e083_parse_pm_pstore.py <console-ramoops> [marker] [--json]')
        return 2
    path = args[0]
    marker_path = args[1] if len(args) > 1 else None
    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        pm_text = f.read()
    marker_text = None
    if marker_path:
        try:
            with open(marker_path, 'r', encoding='utf-8', errors='replace') as f:
                marker_text = f.read()
        except OSError as e:
            marker_text = ''
            print('WARN: marker unreadable: %s' % e, file=sys.stderr)
    text, data = render(path, pm_text, marker_path, marker_text)
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        sys.stdout.write(text)
    return 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main(sys.argv))
