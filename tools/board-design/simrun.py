from sim import *
def R(n,t,**k):
    a,d=run(n,t,**k); return a,d
print('101'); 
for A,Bk in ((.05,.05),(.5,.5),(.05,.5),(.5,.05),(.95,.95),(0,0)):
    t,d=R(101,.15,knobs={'A':A,'B':Bk,'C':.99}); print(' A',A,'B',Bk,'f1 %.0f f2 %.0f'%(f(t,d['S1']),f(t,d['S4'])),'spk',rng(t,d['spk']),supply(t,d))
print('301')
for A in (0.01,.99): t,d=R(301,.06,knobs={'A':A},jumps={'JP1':'12'}); print(' A',A,'f %.0f'%f(t,d['S1']),*[s+' '+rng(t,d[s]) for s in('S1','S2','S3','S4')],supply(t,d))
print('401')
for j,nm in (({},'steady'),({'JP1':'12'},'burst'),({'JP1':'23'},'twotone')):
    t,d=R(401,2,knobs={'A':.5,'C':.5},jumps=j,step=2e-5); print(nm,'slow %.2f tone %.0f'%(f(t,d['S1'],0.1),f(t,d['S4'])),'spk',rng(t,d['spk']),supply(t,d))
print('501')
for j in ('JP1','JP2','JP3'):
    t,d=R(501,5,knobs={'A':.5},jumps={j:'12'},btn={1:'PULSE(5 0 2.5 1u 1u 9 99)'},step=2e-5)
    ff=[]
    for a in (.3,.8,1.5,2.4,3,3.6,4.5):
        k=(t>a-.08)&(t<a+.08); ff.append(round(f(t[k]-t[k][0],d['S3'][k],0)))
    print(j,'freq at .3 .8 1.5 2.4 | 3 3.6 4.5 s',ff,rng(t,d['S3']),supply(t,d,0.05))
