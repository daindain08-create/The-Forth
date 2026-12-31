// Independent audit. No numerical bound for M, no truncation at a proposed answer.
// Linux g++ -O3 -std=c++17 -fopenmp audit.cpp -o audit
#include <array>
#include <vector>
#include <algorithm>
#include <iostream>
#include <cassert>
#include <fstream>
#include <cstdint>
#include <map>
#include <string>
#include <omp.h>
using namespace std;
#ifdef NDEBUG
#error assertions required
#endif
constexpr int n=4, S=1<<n;
using V=array<int,n>;
int bit(int x){return 1<<x;}
struct Graph{
 int e,step[S]={};
 Graph(int code):e(code){
  for(int i=1;i<S;i++){
   int j=__builtin_ctz(i);
   step[i]=step[i-bit(j)]|((e>>(j*n))&(S-1));
  }
 }
 bool edge(int a,int b)const{return step[bit(a)]&bit(b);}
 bool essential()const{
  if(step[S-1]!=S-1)return false;
  for(int x=0;x<n;x++)if(!step[bit(x)])return false;
  return true;
 }
 int options()const{
  // Directly try replacements of the two middle letters in every 4-letter context.
  int mask=0;
  for(int a=0;a<n;a++)for(int b=0;b<n;b++)if(!edge(a,b)){
   bool ok=true;
   for(int x=0;x<n;x++)if(edge(x,a))for(int y=0;y<n;y++)if(edge(b,y)){
    bool fixed=false;
    for(int z=0;z<n;z++)fixed|=(edge(x,z)&&edge(z,b))||(edge(a,z)&&edge(z,y));
    ok &= fixed;
   }
   if(ok)mask|=bit(n*a+b);
  }
  return mask;
 }
 int cycle(int a)const{
  int s=bit(a);
  for(int i=1;i<=n;i++){s=step[s]; if(s&bit(a))return i;}
  return 0;
 }
 int residues(int x,int p)const{
  int q[n*n]={x},size=1,m=bit(x);
  for(int i=0;i<size;i++){
   int r=(q[i]/n+1)%p;
   for(int y=0;y<n;y++)if(edge(q[i]%n,y)){
    int z=n*r+y;
    if(!(m&bit(z))){m|=bit(z);q[size++]=z;}
   }
  }
  return m;
 }
};
struct Cycles{
 int cyclic=0;
 V p{},mask{},gr{};
 Cycles(const Graph&g){
  for(int a=0;a<n;a++)if((p[a]=g.cycle(a)))cyclic|=bit(a);
  for(int a=0;a<n;a++)if(p[a]){
   for(int j=0;j<p[a];j++)mask[a]|=cyclic<<(n*j);
   gr[a]=g.residues(a,p[a]);
  }
 }
 // Sufficient condition for divergence: an H length residue missing in G
 // between two G-cyclic vertices. No converse used in the computation.
 bool pump(const Graph&h)const{
  for(int x=0;x<n;x++)if(p[x]&&(h.residues(x,p[x])&mask[x]&~gr[x]))return true;
  return false;
 }
};
struct State{int a;V c;V next{},inc{};};
struct Solver{
 const Graph &g,&h;
 int cyc;
 int cache[n][S];vector<State> v;
 Solver(const Graph&G,const Graph&H,int C):g(G),h(H),cyc(C){
  for(auto& row:cache)fill(row,row+S,-2);
 }
 // Bound on how many future matches can be outside the reach of a cheaper
 // prefix set at the same offset. Negative means no certificate.
 int misses(int a,int Y){
  int &ans=cache[a][Y];if(ans!=-2)return ans;
  int u=bit(a),z=Y,sz=0,seq[S*S];
  for(;;){
   u=h.step[u];z=g.step[z];int key=u*S+z;
   int i=0;while(i<sz&&seq[i]!=key)++i;
   if(i<sz){
    int repeating=0,bad=0;
    for(int j=0;j<i;j++)bad+=bool((seq[j]/S)&~(seq[j]%S));
    for(int j=i;j<sz;j++)repeating|=(seq[j]/S)&~(seq[j]%S);
    return ans=(repeating&cyc)?-1:bad+__builtin_popcount(unsigned(repeating));
   }
   seq[sz++]=key;
  }
 }
 int add(int a,V c){
  // -1 = no retained representative for this endpoint.
  int Y=0;
  for(;;){
   int d=-1;
   for(int j=0;j<n;j++)if(!(Y&bit(j))&&c[j]>=0&&(d<0||c[j]<d))d=c[j];
   if(d<0)break;
   for(int j=0;j<n;j++)if(c[j]==d)Y|=bit(j);
   int b=misses(a,Y);
   if(b>=0)for(int j=0;j<n;j++)if(c[j]>d&&c[j]>=d+b)c[j]=-1;
  }
  for(int i=0;i<(int)v.size();i++)if(v[i].a==a&&v[i].c==c)return i;
  v.push_back({a,c});return int(v.size())-1;
 }
 void build(){
  for(int a=0;a<n;a++){V c;c.fill(1);c[a]=0;add(a,c);}
  for(int s=0;s<(int)v.size();s++){
   auto r=v[s]; V base;base.fill(-1);
   for(int i=0;i<n;i++)if(r.c[i]>=0)for(int j=0;j<n;j++)if(g.edge(i,j)){
    if(base[j]<0||base[j]>r.c[i])base[j]=r.c[i];
   }
   for(int b=0;b<n;b++){
    v[s].next[b]=-1;if(!h.edge(r.a,b))continue;
    V c=base; int inc=1;
    for(int j=0;j<n;j++)if(c[j]>=0){c[j]+=(j!=b);inc=min(inc,c[j]);}
    for(int &x:c)if(x>=0)x-=inc;
    int to=add(b,c);
    v[s].next[b]=to; v[s].inc[b]=inc;
   }
  }
 }
 // All possible right halves, including those with faults. At each step choose
 // an observed letter b and any legal right repair vertex j. A free first
 // vertex makes the cut. Longest walk value is the exact additional cost.
 int full(){
  int count=v.size()*n;
  vector<int> D(count,-2),next;
  for(int s=0;s<(int)v.size();s++)for(int b=0;b<n;b++)if(v[s].next[b]>=0)
   for(int j=0;j<n;j++){
    int i=v[s].next[b]*n+j;
    D[i]=max(D[i],v[s].inc[b]-(b!=j));
   }
  // Every reachable product vertex can also be entered at a fresh cut,
  // with weight at least -1. -2 means unreachable.
  for(int k=0;k<=count;k++){
   next=D;
   for(int i=0;i<count;i++)if(D[i]>=-1){
    auto &s=v[i/n];
    for(int b=0;b<n;b++)if(s.next[b]>=0)for(int j=0;j<n;j++)if(g.edge(i%n,j)){
     int dst=s.next[b]*n+j;
     next[dst]=max(next[dst],D[i]+s.inc[b]-(b!=j));
    }
   }
   if(next==D)return *max_element(D.begin(),D.end());
   D.swap(next);
  }
  return -1;
 }
 // Check only right halves already legal, independently of the free repair.
 int legal(){
  vector<int> D(v.size(),-1),next;
  // First letter of v crosses an H edge. Only subsequent letters require G.
  for(const auto &s:v)for(int b=0;b<n;b++)if(s.next[b]>=0)
   D[s.next[b]]=max(D[s.next[b]],s.inc[b]);
  for(int k=0;k<=(int)v.size();k++){
   next=D;
   for(int i=0;i<(int)v.size();i++)for(int b=0;b<n;b++)if(D[i]>=0&&g.edge(v[i].a,b)){
    int dst=v[i].next[b];next[dst]=max(next[dst],D[i]+v[i].inc[b]);
   }
   if(next==D)return *max_element(D.begin(),D.end());
   D.swap(next);
  }
  return -1;
 }
};
struct Rec{int G,H,m,states;};
int main(){
 vector<vector<Rec>> rows(1<<(n*n));
 #pragma omp parallel for schedule(dynamic,8)
 for(int i=0;i<(1<<(n*n));i++){
  Graph g(i); if(!g.essential())continue;
  int z=g.options();Cycles c(g);
  for(int f=z;f;f=(f-1)&z){
   Graph h(i|f);
   if(c.pump(h)){rows[i].push_back({i,i|f,-1,0});continue;}
   Solver s(g,h,c.cyclic);s.build();
   int m=s.full();int r=s.legal();
   assert(m>=1&&m==r);
   rows[i].push_back({i,i|f,m,(int)s.v.size()});
  }
 }
 map<int,long long> counts;int largest=0,states=0;long long total=0,allstates=0;
 ofstream f("pairs.csv");f<<"G,H,M,states\n";
 for(auto& group:rows)for(auto& x:group){
  counts[x.m]++;largest=max(largest,x.m);total++;allstates+=x.states;states=max(states,x.states);
  f<<x.G<<','<<x.H<<','<<x.m<<','<<x.states<<'\n';
 }
 cout<<"pairs "<<total<<" total_states "<<allstates<<" largest_state_count "<<states<<"\n";
 for(auto [k,v]:counts)cout<<"M "<<k<<" pairs "<<v<<'\n';
 for(auto& group:rows)for(auto& x:group)if(x.m==largest)cout<<"largest "<<x.G<<' '<<x.H<<' '<<x.m<<' '<<x.states<<'\n';
}
