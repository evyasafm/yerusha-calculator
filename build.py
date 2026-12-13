#!/usr/bin/env python3
"""Build the public page (index.html) from the full calculator.

Usage: python3 build.py [path-to-full-calculator.html]
Default source: ~/dev/yerusha-tests/yerusha-calculator.html

Two changes only: the "שונות" section is removed, and a notice strip is added at the top.
"""
import os, re, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/dev/yerusha-tests/yerusha-calculator.html')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')
NOTICE = 'נעשה לשימוש אישי בלבד, יש להתייעץ עם מומחה לפני הגשה'

s = open(SRC, encoding='utf-8').read()

# 1. Remove the "שונות" section: the one <details class="... misc-bar"> block, which has no nested <details>.
m = re.search(r'<details class="[^"]*\bmisc-bar\b[^"]*">.*?</details>\n?', s, re.S)
assert m, 'misc-bar section not found'
block = m.group(0)
assert block.count('<details') == 1 and '<summary>שונות</summary>' in block, 'unexpected misc-bar structure'
s = s[:m.start()] + s[m.end():]
assert 'misc-bar">' not in s

# 2. Notice strip at the top of the page.
assert s.count('<body>') == 1 and s.count('</head>') == 1
style = ('<style>.public-notice{background:#7a1f1f;color:#fff;text-align:center;font-weight:700;'
         'font-size:0.95rem;line-height:1.4;padding:9px 14px;margin-bottom:14px;}</style>\n'
         '<meta name="robots" content="noindex">\n')
s = s.replace('</head>', style + '</head>')
s = s.replace('<body>', '<body>\n<div class="public-notice" role="note">' + NOTICE + '</div>')

open(OUT, 'w', encoding='utf-8').write(s)
print('wrote', OUT, len(s), 'chars')
