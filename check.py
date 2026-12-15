#!/usr/bin/env python3
"""校验 api.json 里所有 csp_XXX 是否都能在 spider.jar 的 dex 中找到对应爬虫类。

用法: python check.py [api.json] [spider.jar]
退出码 0 = 全部命中; 1 = 存在缺失类。
"""
import json, struct, sys, zipfile, collections

api = sys.argv[1] if len(sys.argv) > 1 else 'api.json'
jar = sys.argv[2] if len(sys.argv) > 2 else 'spider.jar'
PKG = 'com/github/catvod/spider/'

dex = zipfile.ZipFile(jar).read('classes.dex')
u32 = lambda o: struct.unpack_from('<I', dex, o)[0]
ss, so, ts, to = u32(56), u32(60), u32(64), u32(68)

def uleb(o):
    v = s = 0
    while True:
        b = dex[o]; o += 1; v |= (b & 0x7f) << s
        if not (b & 0x80): return v, o
        s += 7

strings = []
for i in range(ss):
    off = u32(so + i * 4); n, p = uleb(off)
    strings.append(dex[p:p + n].decode('utf-8', 'replace'))
types = [strings[u32(to + i * 4)] for i in range(ts)]
classes = {t[len('L') + len(PKG):-1].split('$')[0]
           for t in types
           if t.startswith('L' + PKG) and t.endswith(';')
           and '/' not in t[len('L') + len(PKG):-1]}

d = json.load(open(api, encoding='utf-8'))
csp = collections.defaultdict(list)
for i, s in enumerate(d['sites']):
    a = str(s.get('api', ''))
    if a.startswith('csp_'):
        csp[a[4:]].append((i, s.get('name')))
missing = {k: v for k, v in csp.items() if k not in classes}

print(f'jar 爬虫主类: {len(classes)} | 配置 csp 类名: {len(csp)} | 站点: {len(d["sites"])}')
print(f'首位站点: {d["sites"][0].get("name")} ({d["sites"][0].get("api")})')
if missing:
    print('!! 缺失类:')
    for k, v in missing.items():
        print(f'   csp_{k}: ' + ', '.join(f'[{i}]{n}' for i, n in v))
    sys.exit(1)
print('OK: 所有 csp_ 引用 100% 命中, 首页不会因缺类卡死')
