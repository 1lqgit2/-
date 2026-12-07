# -*- coding: utf-8 -*-
"""去掉 Form_Loading.unity 里两个广告位 ID 的尾随空白"""
import re, io

p = 'Assets/_Game/_Scenes/Form_Loading.unity'
raw = open(p, 'rb').read()
s = raw.decode('utf-8')

pat = re.compile(r"(  - ')([^'\r\n]*?)(\s*)(')")
changed = []

def repl(m):
    head, val, ws, tail = m.group(1), m.group(2), m.group(3), m.group(4)
    if ws:
        changed.append((val + ws, val))
    return head + val + tail

# 只处理 AdManager 块内的两行
lines = s.split('\n')
in_block = False
out = []
for i, line in enumerate(lines):
    if line.strip() in ('videoAdIdList:', 'interAdIdList:'):
        in_block = True
        out.append(line)
        continue
    if in_block:
        if line.startswith('  - '):
            m = pat.match(line)
            out.append(repl(m) if m else line)
            continue
        else:
            in_block = False
    out.append(line)

s2 = '\n'.join(out)
if s2 == s:
    print('没有需要修改的内容')
else:
    open(p, 'w', encoding='utf-8', newline='\n').write(s2)
    for a, b in changed:
        print('去除空白: %r -> %r' % (a, b))
