import time, statistics, struct
from interpolacion import repartir, Interpolador
from mouse_ble import Mouse

for x in range(-20,21):
    for y in range(-20,21):
        for dt in [0, .005, .015, .031, .100]:
            steps = repartir(x,y,dt)
            assert 1<=len(steps)<=5
            assert tuple(map(sum, zip(*steps))) == (x,y)
assert repartir(1,0,.015)==[(1,0)]
assert repartir(12,-6,.015)==[(4,-2)]*3
events=[]
m=Mouse(lambda *args:events.append(args))
m.smooth(True)
def frame(x, h=0, button=0, wheel=128):
    p=bytearray(60)
    p[4],p[15],p[23]=button,wheel,h
    struct.pack_into('<HH',p,16,x,0)
    m.report(None,p)
frame(0)
time.sleep(.015)
frame(12,button=64)
frame(12,button=64)
n=len(events)
time.sleep(.03)
assert len(events)==n and (2,) in events
frame(42,h=3)
assert events[-1]==(4,)
frame(567,button=128,wheel=240)
assert events[-2:]==[(8,),(2048,0,0,120)]
time.sleep(.015)
frame(630,h=0)
frame(630,h=4)
n=len(events)
time.sleep(.03)
assert len(events)==n
m.smooth(False)
frame(0)
frame(40)
assert events[-1]==(1,40,0)
print("OK reparto, parada, elevacion, botones, rueda y modo directo")
times=[]
def record(x,y):times.append((time.perf_counter(),x,y))
a=Interpolador(record)
for _ in range(12):a.agregar(30,-15,.015)
time.sleep(.05)
assert tuple(map(sum,zip(*(e[1:] for e in times))))==(360,-180)
a.cerrar()
times.clear()
m=Mouse(lambda flag,x,y:record(x,y))
m.smooth(True)
frame(0)
base=time.perf_counter()
for i in range(1,301):
    time.sleep(max(0,base+i*.015-time.perf_counter()))
    frame(i*12)
time.sleep(.04)
m.smooth(False)
assert sum(t[1] for t in times)==3600
intervals=[1000*(b[0]-a[0]) for a,b in zip(times,times[1:])]
print(len(times),'eventos, Hz',round(1000/statistics.mean(intervals),2),'mediana ms',round(statistics.median(intervals),3),'p95 ms',round(statistics.quantiles(intervals,n=100)[94],3))
