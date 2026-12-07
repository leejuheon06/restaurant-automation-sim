#!/usr/bin/env python3
"""Claude Code 상태줄 명령: 구독 한도를 파일에 저장한다(화면 출력 없음).

Claude Code가 stdin으로 넘기는 JSON에서 rate_limits만 꺼내
~/.cache/frybot/claude_limits.json에 저장한다. scripts/agent_panel.py가
이 파일을 읽어 Claude 한도를 보여 준다. 한도는 계정 전체 값이라 세션이
여럿이어도 가장 최근 값 하나만 남긴다. 어떤 경우에도 상태줄을 방해하지
않도록 오류는 조용히 넘기고 항상 0으로 끝난다.
"""
# [수정 2026-11-30] 신규: 패널용 Claude 한도 저장 상태줄 명령

import json
import os
import sys
import time

OUT_PATH = os.path.expanduser('~/.cache/frybot/claude_limits.json')


def main() -> None:
    """stdin의 상태줄 JSON에서 한도를 읽어 원자적으로 저장한다."""
    try:
        data = json.load(sys.stdin)
        limits = data.get('rate_limits')
        if not limits:
            return
        record = {
            'updated': time.time(),
            'session_id': data.get('session_id', ''),
            'rate_limits': limits,
        }
        os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
        tmp = f'{OUT_PATH}.{os.getpid()}.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(record, f)
        os.replace(tmp, OUT_PATH)
    except (OSError, ValueError, AttributeError):
        return


if __name__ == '__main__':
    main()
