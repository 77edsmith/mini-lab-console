// negotiated-congestion grid router, 3 signal layers (F, In2, B)
#include <bits/stdc++.h>
using namespace std; const double G=.3175; int NX,NY,NN,NC; const int NL=3; double X0,Y0;
struct Pad{double x,y,hx,hy;int net;}; vector<Pad> P; typedef vector<int> VI;
VI own[3]; // static owner: -1 free, -2 blocked, else net ; [0] track, [1] via
VI hT,hV; vector<float> hisT; int id(int l,int i){return l*NC+i;}
void mark(VI&o,int i,int n){ if(o[i]==-1)o[i]=n; else if(o[i]!=n)o[i]=-2; }
void rectm(VI&o,Pad&p,double r,int n){int a=max(0,int((p.x-p.hx-r-X0)/G)),b=min(NX-1,int((p.x+p.hx+r-X0)/G)+1),c=max(0,int((p.y-p.hy-r-Y0)/G)),d=min(NY-1,int((p.y+p.hy+r-Y0)/G)+1);
 for(int j=c;j<=d;j++)for(int i=a;i<=b;i++){double x=X0+i*G,y=Y0+j*G,u=max(0.,fabs(x-p.x)-p.hx),v=max(0.,fabs(y-p.y)-p.hy);if(hypot(u,v)<r-1e-6)mark(o,j*NX+i,n);}}
vector<pair<int,int>> disc(double r){vector<pair<int,int>>v;int k=r/G+1;for(int a=-k;a<=k;a++)for(int b=-k;b<=k;b++)if(hypot(a,b)*G<r-1e-6)v.push_back({a,b});return v;}
int main(){int np,nk,ni;double X1,Y1;cin>>X0>>Y0>>X1>>Y1>>NN>>np>>nk;NX=(X1-X0)/G+1;NY=(Y1-Y0)/G+1;NC=NX*NY;VI ext(NN);for(auto&e:ext)cin>>e;P.resize(np);for(auto&p:P)cin>>p.x>>p.y>>p.hx>>p.hy>>p.net;
 own[0].assign(NC,-1);own[1].assign(NC,-1);own[2].assign(NC,-1);
 const double TW=.3,CL=.2,VD=.8; for(auto&p:P){bool fo=p.net<=-1000;if(fo)p.net+=1000;int n=p.net<-1?-p.net-2:p.net<0?-2:p.net;rectm(own[fo?2:0],p,CL+TW/2+(fo?.02:.05),n);rectm(own[1],p,CL+VD/2+.01,-2);}
 for(int k=0;k<nk;k++){Pad q;cin>>q.x>>q.y>>q.hx>>q.hy;rectm(own[0],q,TW/2+.01,-2);rectm(own[1],q,VD/2+.01,-2);}
 for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){double m=min({i*G,j*G,(NX-1-i)*G,(NY-1-j)*G});if(m<.65)own[0][j*NX+i]=-2;if(m<.95)own[1][j*NX+i]=-2;}
 hT.assign(NC*NL,0);hV.assign(NC,0);hisT.assign(NC*NL,0);auto dTT=disc(TW+CL),dTV=disc(TW/2+VD/2+CL),dVV=disc(VD+CL);
 vector<vector<pair<int,int>>> R(NN); // edges (from,to)
 vector<set<int>> cells(NN),vias(NN); 
 auto app=[&](int n,int s){for(int c:cells[n]){int l=c/NC,i=c%NC,x=i%NX,y=i/NX;for(auto&d:dTT){int a=x+d.first,b=y+d.second;if(a>=0&&b>=0&&a<NX&&b<NY)hT[id(l,b*NX+a)]+=s;}for(auto&d:dTV){int a=x+d.first,b=y+d.second;if(a>=0&&b>=0&&a<NX&&b<NY)hV[b*NX+a]+=s;}}
  for(int i:vias[n]){int x=i%NX,y=i/NX;for(auto&d:dTV){int a=x+d.first,b=y+d.second;if(a>=0&&b>=0&&a<NX&&b<NY)for(int l=0;l<NL;l++)hT[id(l,b*NX+a)]+=s;}for(auto&d:dVV){int a=x+d.first,b=y+d.second;if(a>=0&&b>=0&&a<NX&&b<NY)hV[b*NX+a]+=s;}}};
 vector<VI> pins(NN);for(int i=0;i<np;i++)if(P[i].net>=0)pins[P[i].net].push_back(i);
 auto cellof=[&](Pad&p){return int(round((p.y-Y0)/G))*NX+int(round((p.x-X0)/G));};
 VI ord;for(int n=0;n<NN;n++)if(pins[n].size()>1)ord.push_back(n);
 vector<float> D(NC*NL);VI from(NC*NL);double pf=.5;int fail=0;
 for(int it=1;it<=400;it++){int bad=0,rer=0;fail=0;
  for(int n:ord){bool c=it==1;if(!c){app(n,-1);for(int k:cells[n])if(hT[k]>0){c=true;hisT[k]+=1;}for(int i:vias[n])if(hV[i]>0){c=true;for(int l=0;l<NL;l++)hisT[id(l,i)]+=1;}if(!c){app(n,1);continue;}bad++;}
   rer++;cells[n].clear();vias[n].clear();R[n].clear();VI todo=pins[n];set<int> tree;int s=cellof(P[todo[0]]);for(int l=0;l<NL;l++)if(!(ext[n]&&l==1))tree.insert(id(l,s));todo.erase(todo.begin());
   while(!todo.empty()){fill(D.begin(),D.end(),1e18f);typedef pair<float,int>Q;priority_queue<Q,vector<Q>,greater<Q>>q;for(int k:tree){D[k]=0;from[k]=-1;q.push({0,k});}
    unordered_map<int,int> tgt;for(int t:todo)tgt[cellof(P[t])]=t;int hit=-1;
    while(!q.empty()){auto[d,k]=q.top();q.pop();if(d>D[k])continue;int l=k/NC,i=k%NC;if(tgt.count(i)){hit=k;break;}int x=i%NX,y=i/NX;
     for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)if(a||b){int u=x+a,v=y+b;if(u<0||v<0||u>=NX||v>=NY)continue;int j=v*NX+u;int o=own[0][j];if(o==-2||(o>=0&&o!=n))continue;if(l==0){int o2=own[2][j];if(o2==-2||(o2>=0&&o2!=n))continue;}int kk=id(l,j);
       float st=(a&&b)?1.414f:1.f;st*=(l==0&&b&&!a)||(l==2&&a&&!b)?1.25f:1.f;float nd=d+st*(1+hisT[kk]*.6f)+hT[kk]*pf;if(nd<D[kk]){D[kk]=nd;from[kk]=k;q.push({nd,kk});}}
     bool pc=false;if(own[0][i]==n){for(int t:pins[n])if(cellof(P[t])==i)pc=true;}
     if(pc||own[1][i]==-1)for(int m=0;m<NL;m++)if(m!=l&&!(ext[n]&&m==1)){int kk=id(m,i);float nd=d+(pc?0:12+hV[i]*pf*1.5f+hisT[kk]);if(nd<D[kk]){D[kk]=nd;from[kk]=k;q.push({nd,kk});}}
    }
    if(hit<0){fail++;if(it==1)cerr<<"nopath net "<<n<<"\n";break;}
    for(int l=0;l<NL;l++)if(!(ext[n]&&l==1))tree.insert(id(l,hit%NC));
    todo.erase(find(todo.begin(),todo.end(),tgt[hit%NC]));
    for(int k=hit;;){tree.insert(k);cells[n].insert(k);int f=from[k];if(f<0)break;if(f%NC!=k%NC)R[n].push_back({f,k});else{bool pc=false;for(int t:pins[n])if(cellof(P[t])==k%NC)pc=true;if(!pc)vias[n].insert(k%NC);}k=f;}}
   app(n,1);}
  if(it%10==0)cerr<<it<<" bad "<<bad<<" fail "<<fail<<"\n";if(it>1&&!bad){cerr<<"done iter "<<it<<" fail "<<fail<<"\n";break;}pf=min(pf*1.15,60.);}
 for(int n:ord){for(auto&e:R[n])cout<<"T "<<n<<" "<<e.first/NC<<" "<<X0+(e.first%NC%NX)*G<<" "<<Y0+(e.first%NC/NX)*G<<" "<<X0+(e.second%NC%NX)*G<<" "<<Y0+(e.second%NC/NX)*G<<"\n";for(int i:vias[n])cout<<"V "<<n<<" 0 "<<X0+(i%NX)*G<<" "<<Y0+(i/NX)*G<<" 0 0\n";
  for(int t:pins[n]){int c=cellof(P[t]);for(int l=0;l<NL;l++)if(cells[n].count(id(l,c)))cout<<"T "<<n<<" "<<l<<" "<<P[t].x<<" "<<P[t].y<<" "<<X0+(c%NX)*G<<" "<<Y0+(c/NX)*G<<"\n";}}
}
