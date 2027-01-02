import sys,xml.etree.ElementTree as E
def L(f):
    r=E.parse(f).getroot();c={}
    for x in r.iter('comp'):
        c[x.get('ref')]=(x.findtext('value'),x.findtext('footprint'),tuple(sorted((p.get('name'),p.get('value') or '') for p in x.findall('property'))))
    n={}
    for x in r.find('nets'):
        for p in x.findall('node'): n[(p.get('ref'),p.get('pin'))]=x.get('name')
    return c,n
a,na=L(sys.argv[1]);b,nb=L(sys.argv[2])
print('quitadas',sorted(a.keys()-b.keys()));print('nuevas')
for r in sorted(b.keys()-a.keys()):print(' ',r,b[r][:2],{p:nb[(q,p)] for q,p in nb if q==r},[p for p in b[r][2] if 'dnp' in p[0].lower() or 'exclude' in p[0].lower()])
for r in sorted(a.keys()&b.keys()):
    if a[r]!=b[r]:print('cambia',r,a[r][:2],'->',b[r][:2],set(a[r][2])^set(b[r][2]))
def G(n):
    g={}
    for k,v in n.items():g.setdefault(v,set()).add(k)
    return g
ga={frozenset(v):k for k,v in G(na).items()}
print('redes distintas:')
for k,v in G(nb).items():
    if frozenset(v) not in ga:print('  NEW',k,sorted('.'.join(x) for x in v))
gb={frozenset(v) for v in G(nb).values()}
for v,k in ga.items():
    if v not in gb:print('  OLD',k,sorted('.'.join(x) for x in v))
