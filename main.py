# Smallest Sweetheart: reply with the given name, one word from the
# given mood's list, and only the names of user lines the message
# brings up (shared word of 3+ chars); remember holds the message's names.
# Deterministic: no randomness, fixed word order, so two runs agree byte
# for byte. If the reply would repeat the last companion line word for
# word, an extra word (or a reversed name order, when already long) breaks it.
import json, os, sys

M = {'happy': 'yay', 'sad': 'sorry', 'tired': 'rest', 'anxious': 'breathe',
     'angry': 'vent', 'excited': 'thrilling', 'lonely': 'company', 'bored': 'game'}


def W(s):
    w = []
    a = ''
    for c in s:
        if c.isalnum():
            a += c
        elif a:
            w.append(a)
            a = ''
    if a:
        w.append(a)
    return w


def N(s):
    return [w for w in W(s) if w != 'I' and w[0].isupper()]


def solve(d):
    name = d['name']
    mw = M[d['mood']]
    msg = d['message']
    msgw = {w.lower() for w in W(msg) if len(w) >= 3}
    ups = []
    last = None
    for h in d['history']:
        if h.startswith('companion: '):
            last = h[11:]
        elif h.startswith('user: '):
            t = h[6:]
            if any(len(w) >= 3 and w.lower() in msgw for w in W(t)):
                ups.append(t)
    rec = list(dict.fromkeys(n for t in ups for n in N(t)))
    r = ' '.join([name, mw, 'here'] + rec + ([] if rec else ['again']))
    seq = [w.lower() for w in W(r)]
    if last is not None and seq == [w.lower() for w in W(last)]:
        r = r + ' again' if len(r) < 395 else ' '.join([name, mw] + rec[::-1])
    rem = []
    cur = ''
    for n in dict.fromkeys(N(msg)):
        if cur and len(cur) + 1 + len(n) > 90:
            rem.append(cur)
            cur = n
        elif cur:
            cur += ' ' + n
        else:
            cur = n
    if cur:
        rem.append(cur)
    return {'reply': r, 'remember': rem}


def main():
    try:
        fs = os.listdir('/input')
    except OSError:
        fs = []
    fs = sorted(f for f in fs if f.endswith('.in'))
    if fs:
        os.makedirs('/output', exist_ok=True)
        for f in fs:
            with open('/input/' + f, encoding='utf-8') as i:
                d = json.load(i)
            with open('/output/' + f[:-3] + '.out', 'w', encoding='utf-8') as o:
                o.write(json.dumps(solve(d), ensure_ascii=False) + '\n')
    else:
        s = sys.stdin.read()
        if s.strip():
            sys.stdout.write(json.dumps(solve(json.loads(s)), ensure_ascii=False) + '\n')


main()
