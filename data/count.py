import sys, re, collections, json
word = re.compile(r'[\u0621-\u063A\u0641-\u064A\u067E\u0686\u0698\u06A9\u06AF\u06CC\u0622\u200c]+')
cnt = collections.Counter(); total=0
intext=False; LIMIT=int(sys.argv[1])
import bz2, io
for line in io.TextIOWrapper(bz2.BZ2File(sys.stdin.buffer), encoding='utf-8', errors='ignore'):
    if '<text' in line: intext=True
    if not intext: continue
    if '</text>' in line: intext=False
    # skip wiki markup lines like templates/tables crudely
    if line.startswith(('{{','|','!','[[رده','[[پرونده','<')) and '<text' not in line: continue
    ws = [w.strip('\u200c') for w in word.findall(line)]
    ws = [w for w in ws if w]
    cnt.update(ws); total += len(ws)
    if total >= LIMIT: break
json.dump({"total": total, "words": cnt.most_common(400000)}, open('data/freq.json','w'), ensure_ascii=False)
print(total, len(cnt))
