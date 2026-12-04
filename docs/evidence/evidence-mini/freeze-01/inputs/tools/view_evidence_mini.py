"""Format CCL's integer output records only. No input event interpreter/checker."""
from pathlib import Path
import argparse
import json
import sys

STATES = ['未知', '仅正支持', '仅负支持', '冲突']
REASONS = ['路径有效', '空路径', '证据从未存在', '证据已撤销', '证据版本不匹配', '不是正证据', '路径不衔接', '路径终点不匹配']


def render(payload):
    if payload.get('fault'):
        return '运行时失败：' + payload['fault']['code'] + '。本次执行未完成，不能作为“未知”回答。'
    values = [int(x) for x in payload['output']]
    lines, cursor = [], 0
    while cursor < len(values):
        if len(values) - cursor < 2:
            raise ValueError('不完整的输出记录头')
        tag, size = values[cursor:cursor+2]
        if size < 0 or size > 168 or len(values) - cursor - 2 < size:
            raise ValueError('不完整的输出记录')
        row = values[cursor+2:cursor+2+size]
        cursor += 2 + size
        if tag == 100 and size == 4:
            lines.append(f'样机v{row[0]}：{row[1]}个实体，{row[2]}个事件。')
        elif tag == 110 and size == 10:
            operation = '加入' if row[2] == 1 else '撤销'
            sign = '正支持' if row[6] == 1 else '显式负支持'
            lines.append(f'{operation}证据#{row[3]} v{row[5]}，来源{row[4]}，{sign} R({row[7]},{row[8]})，状态版本{row[1]}。')
        elif tag == 111 and size == 3:
            lines.append(f'全量失效：状态版本{row[1]} → {row[2]}，此前查询及验证结果只保留作历史记录。')
        elif tag == 200 and size >= 8 and size == 8 + 2 * (row[6] + row[7]):
            if not 0 <= row[5] < 4 or not 0 <= row[6] <= 16 or not 0 <= row[7] <= 64:
                raise ValueError('无效查询记录')
            pairs = list(zip(row[8::2], row[9::2]))
            lines.append(f'查询#{row[1]} R({row[3]},{row[4]})：{STATES[row[5]]}（状态版本{row[2]}）；正依据{pairs[:row[6]]}；负依据{pairs[row[6]:]}。')
        elif tag == 300 and size >= 9 and size == 9 + 2 * row[8]:
            if not 0 <= row[6] < len(REASONS):
                raise ValueError('无效候选记录')
            result = '接受' if row[5] == 1 else '拒绝'
            lines.append(f'候选#{row[1]} {result}：{REASONS[row[6]]}，失败引用序号{row[7]}，状态版本{row[2]}。')
        elif tag == 400 and size == 8:
            lines.append(f'处理完成：事件{row[0]}，状态版本{row[1]}，查询{row[2]}，候选{row[3]}（接受{row[4]}／拒绝{row[5]}），检查候选引用{row[6]}次，搜索证据槽{row[7]}次。')
        elif tag == 900 and size == 4:
            lines.append(f'事件协议错误{row[0]}：事件{row[1]}，输入整数序号{row[2]}，状态版本{row[3]}。已停止处理。')
        else:
            raise ValueError('不识别的输出记录')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result_json', nargs='?', type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.result_json.read_text('utf-8-sig')) if args.result_json else json.load(sys.stdin)
        print(render(payload))
        return int(bool(payload.get('fault')))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        print('无法展示结果：' + str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
