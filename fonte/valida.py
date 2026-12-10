import sys,glob,collections
ok=True
for f in sorted(glob.glob('/home/claude/sdc/q/*.txt')):
    L=[l.rstrip('\n') for l in open(f,encoding='utf-8') if l.strip() and not l.startswith('#')]
    c=collections.Counter(); seen=set()
    for i,l in enumerate(L):
        p=l.split('|')
        if len(p)!=7: print(f,i,'campos',len(p),l[:60]); ok=False; continue
        c[p[0]]+=1
        if len({x.strip().lower() for x in p[2:6]})<4: print(f,i,'alternativas repetidas',p[1][:50]); ok=False
        if (p[1],p[2]) in seen: print(f,i,'pergunta duplicada',p[1][:50]); ok=False
        seen.add((p[1],p[2]))
    print(f.split('/')[-1],len(L),dict(sorted(c.items())))
print('OK' if ok else 'ERROS')
