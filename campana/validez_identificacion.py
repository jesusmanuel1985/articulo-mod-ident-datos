"""Validez de una corrida IS o IP (P5 v1.7): V1, V2, V4, máscara, exclusiones y datos de paridad.

Uso: python validez_identificacion.py <CSV part_1> <comando_XX.csv> <mascara_A.csv>
Nota: el chequeo de comando de este script no admite el desfase de muestreo; la verificación de V1
admite que la consigna registrada coincida con el archivo en algún instante de los 4 s previos.
"""
import csv,sys,numpy as np
f,cmdf,mskf=sys.argv[1:4]
rows=list(csv.DictReader(open(f)))
g=lambda c:np.array([float(r[c]) for r in rows])
S=np.array([37.31,42.88,38.75,37.87]);N0=np.array([5.05,4.15,4.22,4.05]);R=np.array([17.2,17.7,17.6,17.6])
e=np.array([r['fase']=='ensayo' for r in rows]); i0=np.argmax(e)
tc=g('t_corrida (s)');tt=g('time (s)')
print('inicio',rows[i0]['date'],'t',round(tt[i0],1),'fin',rows[-1]['date'],'ultimo t_corr',round(tc[-1],1))
T0=g('T inlet');Ta=g('T amb');F=g('Flow1');sp=g('sp F1')
print('T0 inicio %.3f  Tamb inicio %.3f'%(T0[i0],Ta[i0]))
# reposo slope last 300 s
rp=np.where(~e)[0]; w=rp[tt[rp]>=tt[i0]-300]; T4=g('Tp4')
p=np.polyfit(tt[w],T4[w],1)[0]*60; print('pendiente T4 ult 300 s reposo %.4f °C/min'%p)
t=tc[e]; ie=np.where(e)[0]
dt=np.diff(tt[e]); print('n',e.sum(),'dt med %.2f max %.2f huecos>2x %d'%(np.median(dt),dt.max(),(dt>2*np.median(dt)).sum()))
# command
c=np.loadtxt(cmdf,delimiter=',',skiprows=1); spf=np.interp(t,c[:,0],c[:,1])
bad_c=np.abs(sp[e]-spf)>0.5
# consecutive
runs=0;mx=0
for b in bad_c:
  runs=runs+1 if b else 0; mx=max(mx,runs)
print('comando distinto del archivo: %d muestras, racha max %d'%(bad_c.sum(),mx), t[bad_c][:8].round(1))
# mask
m=np.loadtxt(mskf,delimiter=',',skiprows=1)
st=np.array([[int(r[f'hr{k}-state']) for k in range(1,5)] for r in rows])[e]
mk=np.zeros((len(t),4),int)
for j in range(len(t)):
  k=np.searchsorted(m[:,0],t[j],side='right')-1; mk[j]=m[k,1:5]
dis=(st!=mk).any(1); print('discrepancias mascara',dis.sum(),t[dis][:10].round(1))
Tc=['Tp1','Tp2','Tp3','Tp4','T inlet']
TT=np.array([g(x)[e] for x in Tc]).T
cnt=np.array([[float(r[f'Current sensor {k}'])/0.02 for k in range(1,5)] for r in rows])[e]
I=(cnt-N0)/S
bad=((TT<0)|(TT>100)).any(1)|(F[e]<0)|(F[e]>500)|(I>20).any(1)|(F[e]>420)|(sp[e]>400)
u=t>=900
print('tras 900 s: n %d excluidas %d (%.2f %%)  F>420: %d'%(u.sum(),bad[u].sum(),100*bad[u].mean(),(F[e][u]>420).sum()))
print('utiles',(u&~bad).sum())
print('Tmax T1-T4 %.2f'%TT[:,:4].max())
print('Tamb media tras 900 s %.3f, todo el tramo %.3f; T0 media tras 900 %.3f'%(Ta[e][u].mean(),Ta[e].mean(),T0[e][u].mean()))
print('Flow1 vs sp: sp400 media F1 %.1f flow4 %.1f; sp200 F1 %.1f'%(F[e][u&(sp[e]==400)].mean() if (u&(sp[e]==400)).any() else np.nan, g('Flow4')[e][u&(sp[e]==400)].mean() if (u&(sp[e]==400)).any() else np.nan, F[e][u&(sp[e]==200)].mean() if (u&(sp[e]==200)).any() else np.nan))
on=st==1
for k in range(4):
  x=I[on[:,k]&u,k]; ext=((cnt[on[:,k]&u,k]<=2)|(cnt[on[:,k]&u,k]>=990)).sum()
  print(f'R{k+1} encendida: n {len(x)} media {x.mean():.2f} min {x.min():.2f} max {x.max():.2f} ext {ext}; apagada max cuentas {cnt[~on[:,k],k].max():.0f}')
Q=(st*R*I**2).sum(1)/1000; print('Q total max %.2f kW media %.2f'%(Q.max(),Q.mean()))
