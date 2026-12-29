"""独立复核例题。运行 ./bin/uv run python outlines/人工智能原理/verify_examples.py"""
from functools import cache
from itertools import product
from math import log, tanh, pi
from pathlib import Path
import numpy as np
from scipy.special import softmax, expit
from scipy.optimize import approx_fprime

notes = {}
def check(i, actual, expected, note, tol=1e-7):
    np.testing.assert_allclose(actual, expected, atol=tol, rtol=0, err_msg=str(i))
    assert i == len(notes)+1
    notes[i]=note
    print(f"{i:02} PASS {note}")

# 01 概念判断以原文对照，另枚举反例的逻辑可能。
text=(Path(__file__).parent/"人工智能原理_期末复习提纲.md").read_text()
ans=text.split("### 例题 01")[1].split("**解答**")[1].split("###")[0]
assert all(k in ans for k in ("像人一样行动","像人一样思维","合理地思维","连接主义"))
check(1,sum(a and not b for a,b in product([0,1],repeat=2)),1,"术语人工核对，行为通过且证明无效可并存")
check(2,[np.dot([.8,.2],[10,40]),(17-10)/(40-10)],[16,7/30],"甲 16 分钟，临界 7/30")

def safe(m,c):
    return 0<=m<=3 and 0<=c<=3 and (m==0 or m>=c) and (m==3 or 3-m>=3-c)
def cross(state):
    m,c,d=state
    for i,j in product(range(3),repeat=2):
        a,b=m-d*i,c-d*j
        if 1<=i+j<=2 and safe(a,b):
            yield a,b,-d
layer={(3,3,1)}
seen=layer.copy()
widths=[]
while (0,0,-1) not in layer:
    layer={v for u in layer for v in cross(u)}-seen
    assert layer
    seen.update(layer)
    widths.append(len(layer))
route="33L 31R 32L 30R 31L 11R 22L 02R 03L 01R 02L 00R"
route=[(int(m),int(c),1 if d=="L" else -1) for m,c,d in route.split()]
assert all(v in cross(u) for u,v in zip(route,route[1:]))
check(3,widths,[3,1,1,1,1,1,1,1,1,2,1],"BFS 11 趟，逐边验人数及两岸安全")
def visit(stack,limit):
    queue=[("S",0)]
    out=""
    while queue:
        u,k=queue.pop(-1 if stack else 0)
        out+=u
        if u=="G": break
        ch={"S":"AB","A":"CD","B":"G","C":"E"}.get(u,"")
        if k<limit: queue.extend((v,k+1) for v in (ch[::-1] if stack else ch))
    return out
orders=[visit(False,9),visit(True,9),"".join(visit(True,k) for k in range(3))]
assert orders==["SABCDG","SACEDBG","SSABSACDBG"]
check(4,list(map(len,orders)),[6,7,10],"BFS、DFS、IDS 各 6、7、10 次")

def search(edges,h,greedy=False,reopen=False):
    q={"S":0}
    closed=set()
    order=""
    while q:
        u=min(q,key=lambda v:h[v]+(0 if greedy else q[v]))
        cost=q.pop(u)
        order+=u
        if u=="G": return cost,order
        closed.add(u)
        for (x,v),c in edges.items():
            if x==u and (v not in closed or reopen) and cost+c<q.get(v,np.inf):
                q[v]=cost+c
e={"SA":10,"SC":5,"AC":2,"CA":3,"AG":1,"CG":9,"CD":2,"GD":4,"DG":6,"DS":7}
v,order=search(e,dict.fromkeys("SACGD",0))
assert order=="SCDAG"
check(5,[v,5+9-v],[9,5],"UCS 出队 s,c,d,a,b，最短 9，误差 5")
e={"SA":2,"SB":1,"AG":6,"BC":2,"CG":2}
h=dict(zip("SABCG",[3,1,4,2,0]))
a,b=search(e,h,True),search(e,h)
assert (a[1],b[1])==("SAG","SABCG")
check(6,[a[0],b[0]]+[c+h[y]-h[x] for (x,y),c in e.items()],[8,5,0,2,5,0,0],"贪婪 8，A* 5，所有边一致")
p="724506831"
dist=[sum(abs(a-b) for a,b in zip(divmod(p.index(str(i)),3),divmod(i,3))) for i in range(1,9)]
assert dist==[3,1,2,2,2,3,3,2]
check(7,[sum(x>0 for x in dist),sum(dist)],[8,18],"错位 8，曼哈顿 18")
e={"SA":3,"SB":1,"BA":1,"AG":3}
h=dict(zip("SABG",[0,0,4,0]))
check(8,[search(e,h,reopen=t)[0] for t in [False,True]],[6,5],"永久关闭 6，重开 5")
check(9,[(x,y) for x in range(1,4) for y in range(1,10) if x*x==y],[(1,1),(2,4),(3,9)],"平方关系双向支持 3 组")
check(10,[s for s in product(range(2),range(2),range(3)) if len(set(s))==3],[(0,1,2),(1,0,2)],"三角着色恰两解，C 绿")
edges=[(0,1),(1,2),(4,0),(4,1),(4,2),(4,5),(4,6),(5,6),(6,0)]
def valid(s):
    return all(s[i]!=s[j] for i,j in edges if max(i,j)<len(s))
check(11,[sum(valid((0,1,2,t,k)) for k in range(3)) for t in range(3)]+[valid((0,1,0,0,2,0,1))],[0,0,0,1],"T 三色均无效，回跳 V 后九边全通过")
v=[2,4,4,2]
def attack(i,j):
    return abs(v[i]-v[j]) in (0, abs(i-j))
def conflicts():
    return sum(attack(i,j) for i in range(4) for j in range(i))
tot=[conflicts()]
for j,ans in zip([2,3],[[1,2,2,2],[1,3,0,1]]):
    scores=[]
    for x in range(1,5):
        v[j]=x
        scores.append(sum(attack(i,j) for i in range(4) if i!=j))
    assert scores==ans
    v[j]=np.argmin(scores)+1
    tot.append(conflicts())
check(12,tot+v,[4,3,0,2,4,1,3],"冲突 4→3→0，终局 2413")
@cache
def win(s):
    return any(not win(s[:i]+s[i+1:]+(j,n-j)) for i,n in enumerate(s) for j in range(1,(n+1)//2))
check(13,[win((7,)),win((4,))]+[win((i,7-i)) for i in (1,2,3)],[0,0,1,1,1],"穷举三种首着均送出胜态，B 必胜")
tree=[[3,5,6],[2,9,1],[4,3,8]]
alpha=-np.inf
visited=[]
for row in tree:
    beta=np.inf
    for u in row:
        visited.append(u)
        beta=min(beta,u)
        if beta<=alpha: break
    alpha=max(alpha,beta)
check(14,[max(map(min,tree)),alpha]+visited,[3,3,3,5,6,2,4,3],"根 3，检查 6 叶，剪 3 叶")
N=np.array([79,10,11])
check(15,np.array([60,1,2])/N+np.sqrt(log(sum(N))/N),[1.0009,.7786,.8289],"UCT 选一，更新 61/80",5.1e-5)
check(16,[np.dot([.6,.4],np.min([[7,5],[0,9]],axis=1)),3+.4*9,4/5],[3,6.6,.8],"期望 3，区间 [3,6.6]，临界 0.8")
x=np.array([2104,1600,2400,1416,3000])
y=np.array([400,330,369,232,540])
w,b=np.linalg.lstsq(np.c_[x,np.ones(5)],y,rcond=None)[0]
check(17,[w,b,2000*w+b,np.mean((y-w*x-b)**2)],[.165119,26.7899,357.028,1249.785],"最小二乘预测 357.028，MSE 1249.785",.0005)
res=np.array([[1,-1,2,-2,0,0],[0,0,0,0,3,-3]])
check(18,[*(res**2).mean(1),np.abs(res[0]).mean(),np.sqrt((res[0]**2).mean())],[5/3,3,1,1.291],"三折选直线，RMSE 1.291",.0005)
X=np.array([[1,1],[1,-1]])
y=np.array([4,2])
coef=np.array([np.linalg.solve(X.T@X+l*np.eye(2),X.T@y) for l in (0,2)])
check(19,np.c_[coef,((coef@X.T-y)**2).sum(1),(coef**2).sum(1)],[[3,1,0,10],[1.5,.5,5,2.5]],"岭解 (1.5,0.5)，RSS 5")
def grad(fn,x):
    return approx_fprime(np.asarray(x,float),fn,1e-7)
x=np.array([1.,2.])
g=grad(lambda w:-np.log(expit(w@x)),[0,0])
check(20,[*g,expit(-.2*g@x)],[-.5,-1,.62246],"差分梯度 (−0.5,−1)，新概率 0.62246",5e-6)
w=np.log([1,2,3])
g=grad(lambda u:-np.log(softmax(u)[1]),w)
assert np.argmax(w-.6*g)==1 and np.allclose(softmax(w),softmax(w+100))
check(21,g,[1/6,-2/3,1/2],"Softmax 差分梯度，更新后第 2 类最高")
M=np.array([[8,2,0],[1,3,1],[1,0,4]])
prec=np.diag(M)/M.sum(1)
rec=np.diag(M)/M.sum(0)
check(22,[prec[0],rec[0],M[1:,1:].sum()/M[1:].sum(),M.trace()/M.sum(),2/(1/prec.mean()+1/rec.mean())],[.8,.8,.8,.75,11/15],"A 三率 0.8，微观 0.75，宏观 11/15")
def loss(u):
    a=np.maximum(0,u[:4].reshape(2,2)@[2,1]+u[4:6])
    return (u[6:8]@a+u[8]-1)**2/2
u=np.array([1,-1,-1,1,0,0,2,3,0.])
g=grad(loss,u)
check(23,[*g,loss(u-.1*g)],[4,2,0,0,2,0,1,0,1,.605],"九个参数差分，损失 0.5→0.605",2e-6)
check(24,sum((a+1)*b for a,b in zip([4,3,2],[3,2,1])),26,"前馈 26 个参数")
windows=np.lib.stride_tricks.sliding_window_view(np.array([[1,2,0],[0,3,1],[2,1,4]]),(2,2))
def conv(k):
    return np.einsum('ijkl,kl->ij',windows,k.reshape(2,2))
k=np.array([1.,0,0,-1])
check(25,[*conv(k).flat,conv(k).mean(),*grad(lambda z:conv(z).max(),k)],[-2,1,-1,-1,-.75,2,0,3,1],"池化 1 与 −0.75，核梯度差分通过")
h=(8+2-3)+1
check(26,[h,(3*3*3+1)*4+((h//2)**2*4+1)*5,(8*8*3+1)*h*h*4],[8,437,49408],"CNN 总 437，全连接替代首层 49408")
h=0
states=[]
for x in [log(3)/2,0,-.25]:
    h=tanh(x+.5*h)
    states.extend([h,2*h])
check(27,states,[.5,1,.244919,.489837,-.126854,-.253707],"三步递推末输出 −0.253707",5.1e-7)
check(28,[*grad(lambda z:(z[0]*(z[0]+1))**2/2,[.5]),.5**10],[1.5,1/1024],"BPTT 差分 1.5，十步 1/1024",1e-6)
c=expit(log(3))*.8+.5*tanh(-log(3)/2)
check(29,[c,.5*tanh(c),c*.75**2],[.35,.16819,.196875],"LSTM 单元 0.35，隐状态 0.16819",5e-6)
def gru(r,z):
    return z*tanh(2*r*.8+.1)+(1-z)*.8
check(30,[gru(.25,.6),gru(0,.6),gru(.25,0)],[.597270,.379801,.8],"GRU 0.597270，单门清零两种结果均通过",5.1e-7)

s=np.array([1.,1.])@np.array([[np.sqrt(2)*log(3),0],[0,0]]).T/np.sqrt(2)
v=np.diag([2,4])
check(31,[*softmax(s),*(softmax(s)@v),*(softmax(s+[-np.inf,0])@v)],[.75,.25,1.5,1,0,4],"权重 3/4 与 1/4，输出 (1.5,1)，掩码后 (0,4)")
mask=np.triu(np.full((3,3),-np.inf),1)
A=softmax(mask,axis=1)
check(32,[*(A@[2,4,9]),*(A@[9,4,2])],[2,3,5,9,6.5,5],"因果前缀均值两组核对")
check(33,[2*5**2,2*3*8*4+8*8,2*8*16,2*10**2],[50,256,256,200],"分数 50→200，参数 512")
def pos(t):
    return np.array([np.sin(t),np.cos(t)])
R=np.array([[0,1],[-1,0]])
np.testing.assert_allclose(R@pos(pi/3),pos(pi/3+pi/2))
check(34,[pos(t)@pos(t+pi/3) for t in [0,pi/2]],[.5,.5],"共同旋转前后点积均为 1/2")
q=np.array([np.mean([2,0,4,6]),2.5]+[1]*8)
prob=np.full(10,.2/10)
prob[q.argmax()]+=.8
check(35,[q[0],prob[0],prob.sum(),prob@q],[3,.82,1,2.67],"首臂均值 3，估计收益 2.67")
P=np.zeros((7,7))
for i,row in enumerate([{1:.5,4:.5},{2:.8,6:.2},{3:.6,5:.4},{6:1},{0:.1,4:.9},{0:.2,1:.4,2:.4},{6:1}]):
    for j,v in row.items():
        P[i,j]=v
assert np.allclose(P.sum(1),1)
rewards36=r=np.array([-2,-2,-2,10,-1,1,0])
check(36,[*(P@P)[0],r[0]+.5*P[0]@r],[.05,0,.4,0,.45,0,.1,-2.75],"P 的平方首行和为 1，回报 −2.75")
def evaluate(pol):
    nxt=np.array([[0,1],[1,0]])[np.arange(2),pol]
    return np.linalg.solve(np.eye(2)-.5*np.eye(2)[nxt],np.array([[1.,0],[4,1]])[np.arange(2),pol])
def improve(v):
    return (np.array([[1.,0],[4,1]])+.5*v[[[0,1],[1,0]]]).argmax(1)
old=evaluate([0,0])
new=evaluate(improve(old))
check(37,[*old,*new,*improve(new)],[2,8,4,8,1,0],"线性方程 (2,8)→(4,8)，走、留稳定")
def sweep(v,op):
    out=np.zeros((4,4))
    for x,y in product(range(4),repeat=2):
        if x+y in (0,6): continue
        out[x,y]=-1+op([v[i,j] if 0<=i<4 and 0<=j<4 else v[x,y]
                         for i,j in [(x+1,y),(x-1,y),(x,y-1),(x,y+1)]])
    return out
ev=vi=np.zeros((4,4))
for _ in range(2):
    ev=sweep(ev,np.mean)
    vi=sweep(vi,np.max)
check(38,[*ev.flat,vi[0,1],vi[1,1]],[0,-1.75,-2,-2,-1.75,-2,-2,-2,-2,-2,-2,-1.75,-2,-2,-1.75,0,-1,-2],"16 格同步评价及最优更新 (−1,−2)")
def returns(rewards):
    g=0
    out=[]
    for r in rewards[::-1]:
        g=r+.5*g
        out.insert(0,g)
    return out
a,b,c=returns([2,0,4])
check(39,[np.mean([a,0]),np.mean([a,c,0]),b],[1.5,7/3,2],"A 首访 1.5、每访 7/3，B 为 2")
l,r=returns([2,6])
q=np.array([(6+l)/3,(4+r)/2,1])
p=np.full(3,.1)
p[q.argmax()]+=.7
check(40,[*q,p@q],[11/3,5,1,67/15],"MC 改进后状态估值 67/15")
v=[2,4,0]
for i,r,j in [(0,1,1),(1,2,0),(0,0,2)]:
    v[i]+=.5*(r+.5*v[j]-v[i])
check(41,[*v[:2],1+.5*returns([1,2,0])[0]],[1.25,3.625,2],"TD (1.25,3.625)，MC 首访 2")
targets=2+.9*np.array([2,np.dot([.75,.25],[6,2]),max(6,2),0])
check(42,4+.5*(targets-4),[3.9,5.25,5.7,3],"三法 3.9、5.25、5.7，终止均 3")
X=np.array([[1,1],[1,0],[1,-1]])
w=np.array([1.,2.])
target=1+.5*X[1]@w
g=grad(lambda u:.5*(target-X[0]@u)**2,w)
w-=.2*g
check(43,[*w,*(X@w)],[.7,1.7,2.4,.7,-1],"固定目标差分，参数 (0.7,1.7)，C 不变")
g=grad(lambda u:log(softmax(u)[0]),[0.,0.])
check(44,[*(.2*2*g),softmax(.4*g)[0],*(.6*g)],[.2,-.2,.59869,.3,-.3],"得分函数差分，新概率 0.59869",5e-6)
delta=2+.5*2-1
theta=.1*delta*grad(lambda u:log(expit(u[0])),[0])[0]
check(45,[1+.2*delta,theta,expit(theta)],[1.4,.1,.52498],"同步 TD 误差 2，L 概率 0.52498",5e-6)
T=np.array([.5,.5])
B=np.array([.75,.25])
R=np.array([1,-1])
sample=[0,0,1,0]
check(46,[T@R,B@R,np.mean((T/B*R)[sample]),B@(T/B*R)],[0,.5,0,0],"普通重要性采样估计 0，目标均值 0")
# 补充检查正文中的逻辑、置换、随机平均与折扣收敛公式。
assert all(not ((not a or b) and a and not b) for a,b in product([False,True],repeat=2))
rng=np.random.default_rng(20261229)
Q,K,V=[rng.normal(size=(5,4)) for _ in range(3)]
def attention(q,k,v):
    return softmax(q@k.T/np.sqrt(q.shape[1]),axis=1)@v
perm=[3,1,4,2,0]
out=attention(Q,K,V)
np.testing.assert_allclose(attention(Q,K[perm],V[perm]),out)
np.testing.assert_allclose(attention(Q[perm],K[perm],V[perm]),out[perm])
for alpha in [.03,.4,.85]:
    g=rng.normal(size=10)
    v=2
    for reward in g:
        v+=alpha*(reward-v)
    np.testing.assert_allclose(v,2*(1-alpha)**10+alpha*(1-alpha)**np.arange(9,-1,-1)@g)
proper=np.linalg.solve(np.eye(7)-.5*P,rewards36)
v=np.zeros(7)
for _ in range(50):
    v=rewards36+.5*P@v
np.testing.assert_allclose(v,proper,atol=1e-12)
# 枚举网格上的同步价值迭代至稳定，独立用到最近终点的曼哈顿距离核对。
for _ in range(16):
    vi=sweep(vi,np.max)
np.testing.assert_allclose(vi,[[-min(i+j,6-i-j) for j in range(4)] for i in range(4)])
assert len(notes)==46
print("PASS | 46/46 | 01 概念对照与逻辑检查，02–46 数值或枚举断言")
