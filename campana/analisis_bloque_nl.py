"""Análisis de un bloque de NL (P5 v1.7, §5.5): validez, ventanas y K_b con u(K_b).

Uso: python analisis_bloque_nl.py <CSV part_1 de NL200, NL400 o NL300>
"""
import csv,sys,numpy as np
f=sys.argv[1]
rows=list(csv.DictReader(open(f)))
g=lambda c:np.array([float(r[c]) for r in rows])
S=np.array([37.31,42.88,38.75,37.87]);N0=np.array([5.05,4.15,4.22,4.05]);R=np.array([17.2,17.7,17.6,17.6])
fase=np.array([r['fase'] for r in rows]); tc=g('t_corrida (s)'); tt=g('time (s)')
e=fase=='ensayo'; i0=np.argmax(e)
print('inicio', rows[i0]['date'], 'time', tt[i0], 'T inlet ini', rows[i0]['T inlet'], 'Tamb', rows[i0]['T amb'])
# reposo
rp=~e; print('reposo dur', tt[i0]-tt[0])
st=np.array([[int(r[f'hr{k}-state']) for k in range(1,5)] for r in rows])
cnt=np.array([[float(r[f'Current sensor {k}'])/0.02 for k in range(1,5)] for r in rows])
I=(cnt-N0)/S; Q=(st*R*I**2).sum(1)/1000
T4=g('Tp4');Tin=g('T inlet');Ta=g('T amb');F=g('Flow1');F4=g('Flow4');sp=g('sp F1')
t=tc[e]; print('ultimo t', t[-1], 'n', e.sum())
dt=np.diff(tt[e]); print('dt mediana %.2f max %.2f  n>1.5med %d'%(np.median(dt),dt.max(),(dt>1.5*np.median(dt)).sum()))
esp=(t[-1]-t[0])/np.median(dt)+1; print('perdida aprox %.2f %%'%(100*(1-len(t)/esp)))
# mascara
m=((t>=1200)&(t<2400)).astype(int)
dis=(st[e]!=m[:,None]).any(1); print('discrepancias mascara', dis.sum(), t[dis][:10])
print('sp unicos', np.unique(sp[e]))
Tmax=max(g(c)[e].max() for c in ['Tp1','Tp2','Tp3','Tp4']); print('Tmax T1-T4 %.2f'%Tmax)
# exclusiones §3
bad=(np.array([[g(c)[e]] for c in ['Tp1','Tp2','Tp3','Tp4','T inlet']]).squeeze()<0).any(0)|(np.array([[g(c)[e]] for c in ['Tp1','Tp2','Tp3','Tp4','T inlet']]).squeeze()>100).any(0)
bad|=(F[e]<0)|(F[e]>500)|(I[e]<0).any(1)&False|(I[e]>20).any(1)|(F[e]>420)|(sp[e]>400)
pt=t>=900; print('excluidas tras 900 s', bad[pt].sum(),'de',pt.sum())
def nef(x):
    if len(x)<3: return len(x)
    xc=x-x.mean(); r1=(xc[:-1]*xc[1:]).sum()/(xc*xc).sum(); return len(x)*(1-r1)/(1+r1)
res={}
for nm,a,b in [('apag1',900,1200),('enc',2100,2400),('apag2',3300,3600)]:
    w=(t>=a)&(t<b)&~bad; idx=np.where(e)[0][w]
    out={}
    for k,x in [('T4',T4[idx]),('Q',Q[idx]),('Tin',Tin[idx])]:
        s=x.std(ddof=1); ne=max(nef(x),1); out[k]=(x.mean(), s/np.sqrt(ne) if s>0 else 0)
    res[nm]=out
    print(f"{nm}: n={len(idx)} T4 {out['T4'][0]:.3f}±{out['T4'][1]:.4f} Q {out['Q'][0]:.4f}±{out['Q'][1]:.4f} kW Tin {out['Tin'][0]:.3f} Tamb {Ta[idx].mean():.2f} F1 {F[idx].mean():.1f} F4 {F4[idx].mean():.1f} desfase T4-Tin {(T4[idx]-Tin[idx]).mean():.3f}")
    if nm=='enc':
        for k in range(4): print(f'   R{k+1} I {I[idx,k].mean():.3f} DE {I[idx,k].std():.3f} ext {int(((cnt[idx,k]<=2)|(cnt[idx,k]>=990)).sum())}')
        print('   Q por R', (R*I[idx]**2).mean(0)/1000)
T1,uT1=res['apag1']['T4'];Te,uTe=res['enc']['T4'];T2,uT2=res['apag2']['T4']
Q1,uQ1=res['apag1']['Q'];Qe,uQe=res['enc']['Q'];Q2,uQ2=res['apag2']['Q']
dQ=Qe-(Q1+Q2)/2; uD=np.sqrt(uQe**2+(uQ1**2+uQ2**2)/4)
Ken=(Te-T1)/dQ; Kap=(Te-T2)/dQ; Kb=(Ken+Kap)/2
N=Te-(T1+T2)/2; uN=np.sqrt(uTe**2+(uT1**2+uT2**2)/4)
uesc=abs(Ken-Kap)/2; urui=abs(Kb)*np.sqrt((uN/N)**2+(uD/dQ)**2)
print(f'dQ {dQ:.4f} kW  K_enc {Ken:.4f} K_apag {Kap:.4f} K_b {Kb:.4f} °C/kW  u_esc {uesc:.4f} u_ruido {urui:.5f} u(K) {np.hypot(uesc,urui):.4f}')
print('dif Tin medias: enc-apag1 %.3f apag2-enc %.3f apag2-apag1 %.3f'%(res['enc']['Tin'][0]-res['apag1']['Tin'][0],res['apag2']['Tin'][0]-res['enc']['Tin'][0],res['apag2']['Tin'][0]-res['apag1']['Tin'][0]))
