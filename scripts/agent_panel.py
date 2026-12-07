#!/usr/bin/env python3
"""herdr 에이전트 사용량 패널.

herdr 안의 한 패널에서 돌려 모든 에이전트의 상태와 토큰 사용량, Codex
한도를 보여 준다. 모델을 호출하지 않고 herdr CLI 출력과 에이전트가 디스크에
남긴 기록 파일(~/.claude, ~/.codex)만 읽는다(토큰 소모 없음).

실행: python3 scripts/agent_panel.py [--interval 3] [--once]
"""
# [수정 2026-11-30] 신규: herdr 에이전트 사용량 패널(읽기 전용)

import argparse
import dataclasses
import glob
import json
import os
import shutil
import subprocess
import time
from typing import Any

CLAUDE_GLOB = os.path.expanduser('~/.claude/projects/*/{sid}.jsonl')
CODEX_GLOB = os.path.expanduser('~/.codex/sessions/*/*/*/*-{sid}.jsonl')
USAGE_KEYS = ('input_tokens', 'output_tokens',
              'cache_creation_input_tokens', 'cache_read_input_tokens')

CLAUDE_LIMITS = os.path.expanduser('~/.cache/frybot/claude_limits.json')

WHERE_W = 22  # 위치 이름 칸 수
TAG_W = 8  # 같은 워크스페이스 안 구분 꼬리 최대 칸 수
RESET = '\033[0m'
DIM = '\033[2m'
BOLD = '\033[1m'
GREEN = '\033[32m'
YELLOW = '\033[33m'
RED = '\033[31m'
CYAN = '\033[36m'


@dataclasses.dataclass
class FileStat:
    """기록 파일 하나를 읽은 결과. 이어 읽기 위한 위치를 들고 있다."""

    path: str = ''
    offset: int = 0
    out_total: int = 0
    ctx: int = 0
    model: str = ''
    window: int = 0
    total_tokens: int = 0
    limits: dict[str, Any] | None = None
    limits_ts: str = ''
    last_ts: str = ''


_CACHE: dict[str, FileStat] = {}


def _fmt_tokens(n: int) -> str:
    """토큰 수를 짧게 표기한다(1.2k, 3.4M).

    Args:
        n: 토큰 수.

    Returns:
        짧은 문자열.
    """
    if n >= 1_000_000:
        return f'{n / 1_000_000:.1f}M'
    if n >= 1000:
        return f'{n / 1000:.0f}k'
    return str(n)


def _read_new_lines(stat: FileStat) -> list[dict[str, Any]]:
    """Offset 뒤에 새로 쓰인 JSON 줄만 읽는다.

    Args:
        stat: 읽을 파일 정보. offset이 갱신된다.

    Returns:
        파싱된 JSON 객체 목록.
    """
    rows: list[dict[str, Any]] = []
    try:
        size = os.path.getsize(stat.path)
        if size < stat.offset:  # 파일이 새로 쓰였으면 처음부터
            stat.offset = 0
            stat.out_total = 0
        with open(stat.path, 'rb') as f:
            f.seek(stat.offset)
            data = f.read()
    except OSError:
        return rows
    end = data.rfind(b'\n') + 1  # 쓰는 중인 마지막 줄은 다음에 읽음
    stat.offset += end
    for raw in data[:end].splitlines():
        try:
            rows.append(json.loads(raw))
        except ValueError:
            continue
    return rows


def _update_claude(stat: FileStat) -> None:
    """Claude 기록의 assistant usage를 누적한다.

    Args:
        stat: 파일 정보.
    """
    for row in _read_new_lines(stat):
        stat.last_ts = row.get('timestamp', stat.last_ts)
        if row.get('type') != 'assistant':
            continue
        msg = row.get('message', {})
        model = msg.get('model', '')
        usage = msg.get('usage') or {}
        if model.startswith('<'):  # <synthetic> 등 실제 호출 아님
            continue
        stat.model = model
        stat.out_total += usage.get('output_tokens') or 0
        stat.ctx = sum((usage.get(k) or 0) for k in USAGE_KEYS
                       if k != 'output_tokens')


def _update_codex(stat: FileStat) -> None:
    """Codex 기록의 token_count 이벤트에서 사용량과 한도를 읽는다.

    Args:
        stat: 파일 정보.
    """
    for row in _read_new_lines(stat):
        stat.last_ts = row.get('timestamp', stat.last_ts)
        pay = row.get('payload') or {}
        if pay.get('type') != 'token_count':
            continue
        info = pay.get('info') or {}
        total = info.get('total_token_usage') or {}
        last = info.get('last_token_usage') or {}
        stat.total_tokens = total.get('total_tokens', stat.total_tokens)
        stat.out_total = total.get('output_tokens', stat.out_total)
        stat.ctx = last.get('input_tokens', stat.ctx)
        stat.window = info.get('model_context_window', stat.window)
        if pay.get('rate_limits'):
            stat.limits = pay['rate_limits']
            stat.limits_ts = row.get('timestamp', '')


def _session_stat(agent: str, sid: str) -> FileStat | None:
    """세션 ID로 기록 파일을 찾아 최신 상태로 읽는다.

    Args:
        agent: 'claude' 또는 'codex'.
        sid: herdr가 알려 준 세션 ID.

    Returns:
        파일 정보. 기록 파일이 없으면 None.
    """
    if not sid:
        return None
    key = f'{agent}:{sid}'
    stat = _CACHE.get(key)
    if stat is None:
        pattern = (CLAUDE_GLOB if agent == 'claude' else CODEX_GLOB)
        found = glob.glob(pattern.format(sid=sid))
        if not found:
            return None
        stat = FileStat(path=found[0])
        _CACHE[key] = stat
    if agent == 'claude':
        _update_claude(stat)
    else:
        _update_codex(stat)
    return stat


def _list_agents() -> list[dict[str, Any]]:
    """herdr에서 에이전트 목록을 가져온다.

    Returns:
        에이전트 딕셔너리 목록. herdr가 없거나 실패하면 빈 목록.
    """
    try:
        out = subprocess.run(['herdr', 'agent', 'list'], capture_output=True,
                             text=True, timeout=5, check=True).stdout
        return json.loads(out)['result']['agents']
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return []


def _age(ts: str) -> str:
    """ISO 시각이 지금보다 얼마나 전인지 짧게 표기한다.

    Args:
        ts: '2026-11-30T01:20:09.070Z' 형식 시각.

    Returns:
        '3m', '2h' 같은 문자열. 읽지 못하면 '-'.
    """
    try:
        struct = time.strptime(ts[:19], '%Y-%m-%dT%H:%M:%S')
    except ValueError:
        return '-'
    sec = time.time() - (time.mktime(struct) - time.timezone)
    if sec < 90:
        return f'{max(int(sec), 0)}s'
    if sec < 5400:
        return f'{int(sec / 60)}m'
    return f'{int(sec / 3600)}h'


def _pct_color(pct: float) -> str:
    """사용률에 따른 색.

    Args:
        pct: 사용률(0~100).

    Returns:
        ANSI 색 코드.
    """
    if pct >= 85:
        return RED
    if pct >= 60:
        return YELLOW
    return GREEN


def _bar(pct: float, width: int = 10) -> str:
    """사용률 막대를 만든다.

    Args:
        pct: 사용률(0~100).
        width: 막대 칸 수.

    Returns:
        색이 입혀진 막대 문자열.
    """
    fill = max(0, min(width, round(pct / 100 * width)))
    return (_pct_color(pct) + '█' * fill + DIM + '░' * (width - fill)
            + RESET)


def _limit_line(name: str, lim: dict[str, Any] | None) -> str:
    """한도 한 줄을 만든다. 리셋 시각이 지났으면 낡은 값이라고 표시한다.

    Args:
        name: '5h' 또는 '주간'.
        lim: rate_limits의 primary/secondary 딕셔너리.

    Returns:
        한 줄 문자열.
    """
    if not lim:
        return f'{name:>3} 정보 없음'
    pct = float(lim.get('used_percent', 0))
    reset = lim.get('resets_at', 0)
    left = reset - time.time()
    if left <= 0:
        return f'{name:>3} {DIM}리셋됨(마지막 {pct:.0f}%){RESET}'
    if left < 5400:
        eta = f'{int(left / 60)}분 뒤'
    elif left < 172800:
        eta = f'{left / 3600:.0f}시간 뒤'
    else:
        eta = f'{left / 86400:.1f}일 뒤'
    return (f'{name:>3} {_bar(pct)} {_pct_color(pct)}{pct:3.0f}%{RESET} '
            f'{DIM}리셋 {eta}{RESET}')


def _clip(text: str, width: int) -> str:
    """표시 폭에 맞춰 문자열을 자른다(한글은 2칸으로 센다).

    Args:
        text: 원문.
        width: 최대 칸 수.

    Returns:
        잘린 문자열.
    """
    # [수정 2026-11-30] 말줄임표(…) 한 칸을 포함해 width를 넘지 않게 자름
    if sum(_wide(c) for c in text) <= width:
        return text
    used = 0
    out = []
    for ch in text:
        w = _wide(ch)
        if used + w > width - 1:
            break
        out.append(ch)
        used += w
    return ''.join(out) + '…'


def _entry(ag: dict[str, Any], stat: FileStat | None, width: int,
           where: str) -> tuple[str, str, str]:
    """에이전트 하나의 표시 줄을 만든다.

    Args:
        ag: herdr 에이전트 딕셔너리.
        stat: 기록 파일 정보. 없으면 None.
        width: 터미널 칸 수.
        where: 표시할 위치 이름(워크스페이스 이름).

    Returns:
        (첫 줄, 둘째 줄, 한 줄 압축형) 튜플.
    """
    status = ag.get('agent_status', '?')
    mark = {'working': f'{GREEN}●{RESET}', 'idle': f'{DIM}○{RESET}',
            'blocked': f'{YELLOW}◆{RESET}'}.get(status, '?')
    name = ag.get('name') or ag.get('agent', '?')
    title = ag.get('terminal_title_stripped', '')
    pane = _pad(where, WHERE_W)
    first = (f'{mark} {BOLD}{pane}{RESET}{name:<11.11}'
             f'{_clip(title, max(width - 50, 10))}')
    if stat is None:
        second = f'  {DIM}기록 파일 없음{RESET}'
        brief = f'{mark} {BOLD}{pane}{RESET}{DIM}기록 없음 {RESET}'
        return first, second, brief + _clip(title, max(width - 50, 8))
    if ag.get('agent') == 'codex':
        win = stat.window or 1
        ctx = f'ctx {_fmt_tokens(stat.ctx)}/{_fmt_tokens(win)}'
        tot = f'총 {_fmt_tokens(stat.total_tokens)}'
        short = f'{_fmt_tokens(stat.ctx)}/{_fmt_tokens(win)}'
        short_tot = _fmt_tokens(stat.total_tokens)
    else:
        ctx = f'ctx {_fmt_tokens(stat.ctx)}'
        tot = f'출력 {_fmt_tokens(stat.out_total)}'
        short = _fmt_tokens(stat.ctx)
        short_tot = _fmt_tokens(stat.out_total)
    model = stat.model.replace('claude-', '')
    second = (f'  {DIM}{ctx}  {tot}  {model}  활동 '
              f'{_age(stat.last_ts)} 전{RESET}')
    stats = f' {short:>9} {short_tot:>5} {_age(stat.last_ts):>4} '
    brief = (f'{mark} {BOLD}{pane}{RESET}{DIM}{stats}{RESET}'
             f'{_clip(title, max(width - 53, 8))}')
    return first, second, brief


def _claude_limits() -> tuple[dict[str, Any] | None, float]:
    """상태줄 명령이 저장한 Claude 한도를 읽는다.

    Returns:
        (rate_limits 딕셔너리, 저장 시각(unix 초)). 파일이 없으면 (None, 0).
    """
    # [수정 2026-11-30] Claude 한도: 상태줄 저장 파일에서 읽음
    try:
        with open(CLAUDE_LIMITS, encoding='utf-8') as f:
            rec = json.load(f)
        return rec['rate_limits'], float(rec['updated'])
    except (OSError, ValueError, KeyError, TypeError):
        return None, 0.0


def _claude_window(win: dict[str, Any] | None) -> dict[str, Any] | None:
    """Claude 한도 창을 Codex와 같은 키로 바꾼다.

    Args:
        win: {'used_percentage', 'resets_at'} 딕셔너리.

    Returns:
        {'used_percent', 'resets_at'} 딕셔너리. 없으면 None.
    """
    if not win:
        return None
    return {'used_percent': win.get('used_percentage', 0),
            'resets_at': win.get('resets_at', 0)}


def _age_sec(updated: float) -> str:
    """저장 시각이 지금보다 얼마나 전인지 짧게 표기한다.

    Args:
        updated: unix 초. 0이면 기록 없음.

    Returns:
        '3m' 같은 문자열. 기록이 없으면 '-'.
    """
    if not updated:
        return '-'
    sec = time.time() - updated
    if sec < 90:
        return f'{max(int(sec), 0)}s'
    if sec < 5400:
        return f'{int(sec / 60)}m'
    return f'{int(sec / 3600)}h'


def _wide(ch: str) -> int:
    """문자 한 개의 표시 칸 수(한글 등은 2칸).

    Args:
        ch: 문자 하나.

    Returns:
        1 또는 2.
    """
    return 2 if ord(ch) > 0x2E80 else 1


def _pad(text: str, width: int) -> str:
    """표시 칸 수 기준으로 자르고 오른쪽을 공백으로 채운다.

    Args:
        text: 원문.
        width: 칸 수.

    Returns:
        정확히 width칸인 문자열.
    """
    clipped = _clip(text, width)
    used = sum(_wide(c) for c in clipped)
    return clipped + ' ' * max(width - used, 0)


# [수정 2026-11-30] 패널 ID(wZ:p1) 대신 워크스페이스 이름을 보여 줌
def _workspace_labels() -> dict[str, str]:
    """Herdr 워크스페이스 ID → 이름(label) 표를 가져온다.

    Returns:
        {'wZ': 'etc', ...}. herdr 호출에 실패하면 빈 딕셔너리.
    """
    try:
        out = subprocess.run(['herdr', 'workspace', 'list'],
                             capture_output=True, text=True, timeout=5,
                             check=True).stdout
        return {w['workspace_id']: w.get('label') or w['workspace_id']
                for w in json.loads(out)['result']['workspaces']}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return {}


def _where_names(agents: list[dict[str, Any]],
                 labels: dict[str, str]) -> dict[str, str]:
    """패널마다 보여 줄 위치 이름을 만든다.

    워크스페이스에 에이전트가 하나면 이름만, 여럿이면 '이름·구분'을 붙인다.
    구분은 에이전트에 붙인 이름, 없으면 종류(claude/codex), 같은 종류가
    겹치면 패널 번호를 덧붙인다.

    Args:
        agents: herdr 에이전트 목록.
        labels: 워크스페이스 ID → 이름.

    Returns:
        {pane_id: 표시 이름}.
    """
    per_ws: dict[str, list[dict[str, Any]]] = {}
    for ag in agents:
        per_ws.setdefault(ag.get('workspace_id', '?'), []).append(ag)
    names: dict[str, str] = {}
    for ws, members in per_ws.items():
        base = labels.get(ws, ws)
        if len(members) == 1:
            names[members[0]['pane_id']] = base
            continue
        tags = [m.get('name') or m.get('agent', '?') for m in members]
        seen: dict[str, int] = {}
        for m, tag in zip(members, tags, strict=True):
            tag = _clip(tag, TAG_W)
            if tags.count(m.get('name') or m.get('agent', '?')) > 1:
                seen[tag] = seen.get(tag, 0) + 1
                tag = f'{_clip(tag, TAG_W - 1)}{seen[tag]}'
            tail = '·' + tag
            room = WHERE_W - sum(_wide(c) for c in tail)
            names[m['pane_id']] = _clip(base, max(room, 4)) + tail
    return names


def render(agents: list[dict[str, Any]], width: int, height: int) -> str:
    """패널 화면 전체를 문자열로 만든다.

    Args:
        agents: herdr 에이전트 목록.
        width: 터미널 칸 수.
        height: 터미널 줄 수.

    Returns:
        화면 문자열.
    """
    rows = []
    codex_limits: dict[str, Any] | None = None
    codex_ts = ''
    for ag in agents:
        kind = ag.get('agent', '')
        sid = (ag.get('agent_session') or {}).get('value', '')
        stat = _session_stat(kind, sid) if kind in ('claude', 'codex') else None
        if kind == 'codex' and stat and stat.limits and (
                stat.limits_ts > codex_ts):
            codex_limits, codex_ts = stat.limits, stat.limits_ts
        rows.append((ag, stat))

    lines = [f'{BOLD}에이전트 {len(agents)}개{RESET}  '
             f'{DIM}{time.strftime("%H:%M:%S")}{RESET}']
    lines.append(f'{CYAN}Codex 한도{RESET} {DIM}(기록 {_age(codex_ts)} 전)'
                 f'{RESET}')
    if codex_limits:
        lines.append(_limit_line('5h', codex_limits.get('primary')))
        lines.append(_limit_line('주간', codex_limits.get('secondary')))
    else:
        lines.append(f'{DIM}  기록 없음{RESET}')
    # [수정 2026-11-30] Claude 5시간·주간 한도 표시(상태줄 저장 파일)
    c_limits, c_updated = _claude_limits()
    lines.append(f'{CYAN}Claude 한도{RESET} {DIM}(기록 {_age_sec(c_updated)}'
                 f' 전, 계정 공통){RESET}')
    if c_limits:
        lines.append(_limit_line('5h', _claude_window(
            c_limits.get('five_hour'))))
        lines.append(_limit_line('주간', _claude_window(
            c_limits.get('seven_day'))))
    else:
        lines.append(f'{DIM}  기록 없음(세션이 응답하면 채워짐){RESET}')
    lines.append('─' * min(width, 60))

    # [수정 2026-11-30] 일하는 중 → 최근 활동 순으로 정렬
    rows.sort(key=lambda r: r[1].last_ts if r[1] else '', reverse=True)
    rows.sort(key=lambda r: r[0].get('agent_status') != 'working')
    where = _where_names(agents, _workspace_labels())
    entries = [_entry(ag, stat, width, where.get(ag.get('pane_id'), '?'))
               for ag, stat in rows]
    # [수정 2026-11-30] 2줄씩이 화면 높이를 넘으면 한 줄 모드로 압축
    if len(lines) + 2 * len(entries) > height - 1:
        lines.extend(e[2] for e in entries)
    else:
        for first, second, _ in entries:
            lines.extend([first, second])
    return '\n'.join(lines)


def main() -> None:
    """패널을 실행한다. Ctrl-C로 끝낸다."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--interval', type=float, default=3.0)
    parser.add_argument('--once', action='store_true',
                        help='한 번만 출력하고 끝냄(시험용)')
    args = parser.parse_args()
    try:
        while True:
            size = shutil.get_terminal_size((60, 40))
            frame = render(_list_agents(), size.columns, size.lines)
            if args.once:
                print(frame)
                return
            print('\033[H\033[J' + frame, end='', flush=True)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print()


if __name__ == '__main__':
    main()
