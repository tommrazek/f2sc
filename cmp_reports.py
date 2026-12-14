"""Compare two f3d2sc --report JSON files: python3 cmp_reports.py OLD NEW

Each design falls in one class:
  rebuilt  final shape matches Fusion and nothing is imported
  imported final shape matches Fusion, but some features are imported (Fusion's own B-rep)
  wrong    final shape does not match Fusion (or was not judged)
Totals: designs, rebuilt (rebuilt matches), imported (matches with imports),
wrong (not matching), plus imports (features), checks, gaps.
Merge guard (MANAGER.md): rebuilt must not drop, and no design may go from
rebuilt/imported to wrong. Violations are listed under REGRESSIONS (exit 1).
"""
import json
import sys


def cls(st, imp):
    if st and st.startswith('match'):
        return 'imported' if imp else 'rebuilt'
    return 'wrong'


def load(p):
    r = json.load(open(p))
    out = {}
    for k, v in r.items():
        if not isinstance(v, dict):
            continue
        fs = v.get('final_shape') or {}
        imp = len(v.get('imported_instead', []))
        out[k] = dict(cls=cls(fs.get('status'), imp), gaps=len(v.get('gaps', [])), imp=imp,
                      chk=len(v.get('check_problems', [])), st=fs.get('status'),
                      impl=sorted(v.get('imported_instead', [])))
    return out


def tot(d):
    c = [x['cls'] for x in d.values()]
    return dict(designs=len(d), rebuilt=c.count('rebuilt'), imported=c.count('imported'),
                wrong=c.count('wrong'), imports=sum(x['imp'] for x in d.values()),
                checks=sum(x['chk'] for x in d.values()),
                gaps=sum(x['gaps'] for x in d.values()))


def main():
    a, b = load(sys.argv[1]), load(sys.argv[2])
    ta, tb = tot(a), tot(b)
    print('old', ta)
    print('new', tb)
    regs = []
    if tb['rebuilt'] < ta['rebuilt']:
        regs.append(f"rebuilt matches drop {ta['rebuilt']} -> {tb['rebuilt']}")
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        if x == y:
            continue
        if not x or not y:
            print('only in', 'new' if y else 'old', k)
            continue
        print(k, {f: (x[f], y[f]) for f in x if x[f] != y[f]})
        if x['cls'] != 'wrong' and y['cls'] == 'wrong':
            regs.append(f"{k}: {x['cls']} -> wrong")
    print('REGRESSIONS:', *(regs or ['none']), sep='\n  ')
    return 1 if regs else 0


if __name__ == '__main__':
    sys.exit(main())
