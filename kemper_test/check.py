import re, sys
"""usage: python3 check.py name   (compares name.out to name.exp)"""
n = sys.argv[1]
got = [' '.join(l.split()) for l in open(n + '.out', errors='ignore') if re.match(r'^\s*(Q|Q1)=', l)]
exp = [l.strip() for l in open(n + '.exp')]
ok = sum(g == e for g, e in zip(got, exp)); pend = 'pending' in open(n + '.out', errors='ignore').read().lower()
print(f'{n:10s} {ok}/{len(exp)} correct' + ('  (pending events)' if pend else '') + ('' if len(got) == len(exp) else f'  [only {len(got)} outputs]'))
