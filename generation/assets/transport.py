"""Three finite experiments. Python 3.10+ standard library only.
Run python transport.py <new-output-directory> to reproduce the figures.
"""
import json, math, sys
from pathlib import Path
from statistics import NormalDist

out = Path(sys.argv[1])
out.mkdir(exist_ok=True, parents=True)
ink, rust, teal, grey = '#183643','#b13d24','#006b66','#516368'
def label(x,y,t,c=ink,size=20):
    return f'<text x="{x}" y="{y}" text-anchor="middle" fill="{c}" font-size="{size}">{t}</text>'
def line(x,y,u,v,c=grey):
    return f'<path d="M{x} {y}L{u} {v}" stroke="{c}"/>'
def save(name,body):
    (out/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 360" font-family="Microsoft YaHei, sans-serif"><rect width="840" height="360" fill="#faf7ef"/>{body}</svg>', encoding='utf8')

# Independent endpoints, exact conditional mean velocity, Euler integration.
def integrate(z,n):
    x=z
    for i in range(n):
        t=i/n
        mean=math.tanh(t*x/(1-t)**2)
        x+=(mean-x)/(n-i)
    return x
N=4096
zs=[NormalDist().inv_cdf((i+.5)/N) for i in range(N)]
err={}
pic=''
for i,n in enumerate([1,2,4,8,16,32]):
    ys=[integrate(z,n) for z in zs]
    assert ys==sorted(ys)
    e=sum(abs(y-math.copysign(1,z)) for y,z in zip(ys,zs))/N
    err[n]=e
    x=150+i*116
    pic+=label(x,46,str(n)+' 步')+label(x,328,f'{e:.5f}',rust)
    bins=[0]*65
    for y in ys: bins[round((y+1)*32)]+=1
    for j,b in enumerate(bins):
        if b:
            r=45*math.sqrt(b/N)
            pic+=f'<rect x="{x-r:.2f}" width="{2*r:.2f}" height="3.5" y="{286-3.25*j:.2f}" fill="{teal}"/>'
for y,t in [(80,'+1'),(184,'0'),(288,'−1')]:
    pic+=line(88,y,790,y,'#b0bcb8')+label(51,y+6,t)
save('euler',pic+label(50,328,'W₁',rust))

# Same two outputs and same total squared Jacobian norm, different orientation.
# G=b*sqrt(2-a²)+a*w*z, z=±1. L=0.5*W2². Initial b=0 and a*w=0.1.
paths={}
pic=line(100,60,100,285)+line(100,285,790,285)
for i in [0,5,10,15,20]:
    pic+=label(100+34*i,316,str(i))
for i in [0,.45,.9]:
    pic+=label(56,291-i*250,str(i))+line(100,285-i*250,780,285-i*250,'#d7d4ca')
for a,c in [(.2,rust),(1,teal)]:
    w=.1/a
    ys=[]
    for i in range(21):
        ys.append(1-a*w)
        w-=.2*a*(a*w-1)
    paths[a]=ys
    pts=' '.join(f'{100+34*i},{285-y*250:.3f}' for i,y in enumerate(ys))
    pic+=f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="4"/>'
    pic+=label(650,268-ys[-1]*250,f'a = {a}   ·   {ys[-1]:.4f}',c)
save('response',pic+label(420,346,'梯度更新次数')+label(161,32,'W₂ 距离'))

# Use horizontal versus vertical gratings with diagonal bands of the other orientation.
def grating(k):
    return [[(x%2 if (x//2==(y//2 if k==0 else 7-y//2)) else y%2) for x in range(16)] for y in range(16)]
pic=''
for k,X in enumerate([grating(0),grating(1)]):
    avg=[[sum(X[2*i+di][2*j+dj] for di in range(2) for dj in range(2))/4 for j in range(8)] for i in range(8)]
    assert all(v==.5 for row in avg for v in row)
    x0=50+280*k
    for y,row in enumerate(X):
        for x,v in enumerate(row):
            if v: pic+=f'<rect x="{x0+11*x}" y="{80+11*y}" width="11" height="11" fill="{ink}"/>'
    pic+=label(x0+88,45,['左上 → 右下','左下 → 右上'][k])
pic+=label(700,45,'两者的块均值')+'<rect x="612" y="80" width="176" height="176" fill="#8a979a"/>'
save('alias',pic+label(420,315,'每个 2 × 2 小块恰有两个深色像素。取均值后，斜线方向消失。',rust))
assert err[1]==1 and err[2]<1 and paths[.2][-1]>paths[1][-1]
# Two distant signs, exhaustive enumeration of a common versus private draw.
pic=''
rates={}
for k,(name,fn) in enumerate([('独立抽签',lambda a,b:(a,b)),('共用一次',lambda a,b:(a,a)),('永远向左',lambda a,b:(0,0))]):
    outcomes=[fn(a,b) for a in range(2) for b in range(2)]
    rates[name]=sum(a==b for a,b in outcomes)/4
    cx=140+280*k
    pic+=label(cx,42,name)
    for i,(a,b) in enumerate([(0,0),(0,1),(1,0),(1,1)]):
        x,y=cx+100*b-50,118+92*a
        p=outcomes.count((a,b))/4
        pic+=f'<rect x="{x-48}" y="{y-44}" width="96" height="88" fill="{teal if a==b else rust}" opacity="{.04+.84*p}"/>'
        pic+=label(x,y+7,f"{p:.0%}",ink if p<.75 else "#fff")
    pic+=label(cx,310,f"一致率 {rates[name]:.0%}",teal)
save('joint',pic)
results={'N':N,'W1':err,'W2':{a:y[-1] for a,y in paths.items()},'pooled_difference':0,'agreement':rates}
(out/'metrics.json').write_text(json.dumps(results,indent=2))
print(results)
