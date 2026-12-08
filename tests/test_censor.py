"""python3 tests/test_censor.py: censor() in build/gen.py must hide the middle of every word longer than 3 letters."""
import re, math, os

src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../build/gen.py')).read()
ns = {'re': re, 'math': math}
exec(re.search(r'^def censor\(name\):.*?(?=^\S)', src, re.S | re.M).group(0), ns)
censor = ns['censor']

CASES = {'Thesis Draft': 'Th**is Dr**t', 'Trip Planner': 'T**p Pla**er', 'My Shop': 'My S**p',
         'Garden Log': 'Ga**en Log', 'bot WA': 'bot WA', 'Recipe Finder': 'Re**pe Fi**er', 'app-v2': 'app-v2'}
for a, b in CASES.items():
    assert censor(a) == b, (a, censor(a), b)
    assert all(len(w) <= 3 or '**' in w for w in re.findall(r'[^\W_]+', censor(a)))
print('ok', len(CASES))
