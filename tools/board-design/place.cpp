// simulated annealing placer
#include <bits/stdc++.h>
using namespace std; struct P{int fix,n;double x,y;int r;double b[4];vector<array<double,2>>p;vector<int>net;};
static uint64_t S=88172645463325252ull;double U(){S^=S<<13;S^=S>>7;S^=S<<17;return (S>>11)*(1.0/9007199254740992.0);}
vector<P>A;vector<array<double,4>>O;double R[4];int NN;vector<vector<pair<int,int>>>N;vector<double>W;
void rot(int r,double x,double y,double&u,double&v){ if(r==0){u=x;v=y;}else if(r==1){u=-y;v=x;}else if(r==2){u=-x;v=-y;}else{u=y;v=-x;} }
void bx(const P&a,double*q){double u,v,w,z;rot(a.r,a.b[0],a.b[1],u,v);rot(a.r,a.b[2],a.b[3],w,z);q[0]=a.x+min(u,w);q[1]=a.y+min(v,z);q[2]=a.x+max(u,w);q[3]=a.y+max(v,z);}
double ov(double*a,double*b){double w=min(a[2],b[2])-max(a[0],b[0]),h=min(a[3],b[3])-max(a[1],b[1]);return(w>0&&h>0)?w*h+2*min(w,h):0;}
double cO(int i){double q[4],t[4],c=0;bx(A[i],q);c+=20*(max(0.,R[0]-q[0])+max(0.,R[1]-q[1])+max(0.,q[2]-R[2])+max(0.,q[3]-R[3]));for(auto&o:O)c+=ov(q,o.data());for(size_t j=0;j<A.size();j++)if((int)j!=i){bx(A[j],t);c+=ov(q,t);}return c;}
double cN(int n){double a=1e9,b=1e9,c=-1e9,d=-1e9,u,v;for(auto&k:N[n]){P&p=A[k.first];rot(p.r,p.p[k.second][0],p.p[k.second][1],u,v);u+=p.x;v+=p.y;a=min(a,u);b=min(b,v);c=max(c,u);d=max(d,v);}return W[n]*(c-a+d-b);}
double cW(int i,int j=-1){double s=0;static vector<int>m;m.assign(NN,0);for(int k:{i,j})if(k>=0)for(int n:A[k].net)if(n>=0&&!m[n]){m[n]=1;s+=cN(n);}return s;}
int main(int c,char**v){int n,o;long IT=atol(v[1]);S+=atoi(v[2])*7919;cin>>R[0]>>R[1]>>R[2]>>R[3]>>n>>NN>>o;A.resize(n);O.resize(o);N.resize(NN);W.resize(NN);for(auto&w:W)cin>>w;for(auto&q:O)for(auto&z:q)cin>>z;
for(int i=0;i<n;i++){P&a=A[i];cin>>a.fix>>a.x>>a.y>>a.r>>a.b[0]>>a.b[1]>>a.b[2]>>a.b[3]>>a.n;for(int k=0;k<a.n;k++){double x,y;int m;cin>>x>>y>>m;a.p.push_back({x,y});a.net.push_back(m);if(m>=0)N[m].push_back({i,k});}}
vector<int>F;for(int i=0;i<n;i++)if(!A[i].fix)F.push_back(i);auto g=[](double x){return round(x/.635)*.635;};for(int i:F){A[i].x=g(R[0]+U()*(R[2]-R[0]));A[i].y=g(R[1]+U()*(R[3]-R[1]));}
for(long t=0;t<IT;t++){double f=double(t)/IT,T=60*pow(.0008,f),L=.3+12*f;int i=F[int(U()*F.size())],j=-1;P s=A[i],q;double sp=2+(R[2]-R[0])*pow(1-f,2);
 double m=U();if(m<.2&&F.size()>1){do j=F[int(U()*F.size())];while(j==i);q=A[j];}
 double b=L*(cO(i)+(j>=0?cO(j):0))+cW(i,j);if(j>=0){swap(A[i].x,A[j].x);swap(A[i].y,A[j].y);}else if(m<.4)A[i].r=int(U()*4);else{A[i].x=g(s.x+(U()-.5)*sp);A[i].y=g(s.y+(U()-.5)*sp);if(U()<.2)A[i].r=int(U()*4);}
 double e=L*(cO(i)+(j>=0?cO(j):0))+cW(i,j);if(e>b&&U()>exp((b-e)/T)){A[i].x=s.x;A[i].y=s.y;A[i].r=s.r;if(j>=0){A[j].x=q.x;A[j].y=q.y;}}}
double t=0,w=0;for(int i:F)t+=cO(i);for(int k=0;k<NN;k++)w+=cN(k);cerr<<"overlap "<<t<<" wire "<<w<<"\n";for(auto&a:A)cout<<a.x<<" "<<a.y<<" "<<a.r<<"\n";}
