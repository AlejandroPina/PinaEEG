# Todo lo que une el lado ADS con el resto con JP1-JP3 abiertos. Uso: python caminos.py full.xml
import sys,xml.etree.ElementTree as E
r=E.parse(sys.argv[1]).getroot();net={};g={}
for x in r.find('nets'):
    for p in x.findall('node'):
        k=p.get('ref')+'.'+p.get('pin');net[k]=x.get('name');g.setdefault(x.get('name'),[]).append(k)
val={c.get('ref'):c.findtext('value') for c in r.iter('comp')}
ref=lambda k:k.split('.')[0]
ads=sorted({net[k] for k in net if ref(k) in('U5','U6')})
print('Redes de U5/U6 que tocan otros integrados o elementos activos:')
for n in ads:
    if n=='GND_EEG':continue
    o=[k for k in g[n] if ref(k)[0] in 'UQDJL' and ref(k) not in('U5','U6')]
    if o:print(' ',n,g[n],{ref(k):val[ref(k)] for k in g[n] if ref(k)[0]=='R'})
# propagacion solo por pasivos desde los railes vivos
vivos={'3V3','AVDD','VBAT','/VBAT','/VPRE','/RUN','/UV','/VIN_LDO'}&set(g)|{net['R1.1'],net['JP3.1']}
vis={n:[n] for n in vivos};c=list(vivos)
while c:
    n=c.pop()
    for k in g[n]:
        if ref(k)[0] in'RCL':
            for q,m in net.items():
                if ref(q)==ref(k) and m!='GND_EEG' and m not in vis:vis[m]=vis[n]+[ref(k)+'('+val[ref(k)]+')',m];c.append(m)
print('Redes ADS alcanzables desde railes vivos por pasivos:',[vis[n] for n in ads if n in vis])
print('R60',net['R60.1'],g[net['R60.1']])
