// Labelled five-vertex screen. The count unit is one G, never a (G,H) pair.
#include <algorithm>
#include <map>
#include <fstream>
#include <string>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>
#include <numeric>
#include <omp.h>
namespace costs {
#include "costs.inc"
}
#ifdef NDEBUG
#error enable assertions
#endif
using namespace std;
using U=uint32_t;
constexpr int n=5,B=10;
constexpr U FULL=(1u<<25)-1,ROW=31;
U row(U m,int i){return m>>(i*5)&31;}
U edge(int i,int j){return 1u<<(5*i+j);}
U trans(U m){
 U z=0;
 while(m){int b=__builtin_ctz(m);m&=m-1;z|=edge(b%5,b/5);}
 return z;
}
struct Map{
 U succ[32];
 Map(U g){
  succ[0]=0;
  for(int a=1;a<32;a++)succ[a]=succ[a&(a-1)] | row(g,__builtin_ctz(a));
 }
 U forward(U m)const{
  U r=0;for(int i=0;i<5;i++)r|=succ[row(m,i)]<<(5*i);
  return r;
 }
};
U legal_options(U g,U g2){
 U in=trans(g),in2=trans(g2),e=0;
 for(int a=0;a<5;a++)for(int b=0;b<5;b++)if(!(g&edge(a,b))){
  if(!(row(in,a)&~row(in2,b))||!(row(g,b)&~row(g2,a)))e|=edge(a,b);
 }
 return e;
}
// Work backwards from position 10. For each X_i keep a set of possible Y_i.
// To advance through (x,y)->(z,w), require x->z, y->w, and G^11(x,w)=0.
bool pass(const Map& in,U g,U g10,U g11){
 U no=FULL^g10,Q=no;
 for(int i=9;i>=1;i--){
  U R=0;
  for(int x=0;x<5;x++){
   U Ynext=0;
   for(U Z=row(g,x);Z;Z&=Z-1)Ynext|=row(Q,__builtin_ctz(Z));
   R|=(row(no,x)&in.succ[Ynext&~row(g11,x)])<<(5*x);
  }
  if(!R)return false;
  if(R==Q)break;
  Q=R;
 }
 return Q!=0;
}
U reach(U g){
 U m=g;
 for(int x=0;x<n;x++)for(int y=0;y<n;y++)if(m&edge(y,x))m|=row(m,x)<<(5*y);
 return m;
}
int exact(U g,U h,U extras){
 costs::Graph G(g),H(h);
 assert(G.essential()&&G.options()==(int)extras&&!((h^g)&~extras));
 costs::Cycles cyc(G);if(cyc.pump(H))return -1;
 costs::Solver s(G,H,cyc.cyclic);s.build();
 int m=s.full();assert(m>0 && m==s.legal());return m;
}
struct Stats{
 long long count[12]={};
 void add(const Stats &s){for(int i=0;i<12;i++)count[i]+=s.count[i];}
};
int main(){
 array<int,n> p{0,1,2,3,4};set<pair<U,U>> wi;
 do{
  U a=edge(p[0],p[2]);for(int i=0;i<5;i++)a|=edge(p[i],p[(i+1)%5]);
  wi.insert({a,edge(p[1],p[3])|edge(p[4],p[1])});
 }while(next_permutation(p.begin(),p.end()));
 const auto target=wi;
 vector<map<pair<int,int>,long long>> freq(omp_get_max_threads());
 vector<array<Stats,3>> bythread(omp_get_max_threads());
 #pragma omp parallel for schedule(dynamic,32768)
 for(int mask=0;mask<(1<<25);mask++){
  U g=mask,seen=0;bool good=true;
  for(int x=0;x<5;x++){U u=row(g,x);seen|=u;good&=(u!=0);}
  if(!good||seen!=ROW)continue;
  Map out(g);
  U g2=out.forward(g),g10=g2;
  for(int i=3;i<=10&&g10!=FULL;i++)g10=out.forward(g10);
  U g11=out.forward(g10);
  bool prim=(g11==FULL),per11=false;
  if(!prim){
   // Look directly for a return to G^11, instead of bounding the index.
   U a=g11;
   for(int l=1;l<=60;l++){
    a=out.forward(a);
    if(a==FULL){prim=true;break;}
    if(a==g11){per11=true;break;}
   }
   assert(prim||per11);
  }
  U closure=prim?FULL:reach(g);
  int type=prim?0:(closure==FULL?1:2);
  auto& count=bythread[omp_get_thread_num()][type].count;
  count[0]++;
  int q=0; for(int i=0;i<n;i++)q+=!(closure&edge(i,i));
  assert(2*q<B);
  if(per11)count[1]++;
  U ext=legal_options(g,g2);
  count[2]+=(ext!=0);
  if(g10==FULL)continue;
  Map in(trans(g));
  if(!pass(in,g,g10,g11))continue;
  count[3]++;
  if(!ext)continue;
  count[4]++;
  if(prim){
   assert(target.count({g,ext}));count[5]++;
   for(U z=ext;z;z=(z-1)&ext){
    int m=exact(g,g|z,ext);freq[omp_get_thread_num()][{z==ext?0:1,m}]++;
   }
   continue;
  }
  U h=g|ext;Map ho(h);
  U h11=h;
  for(int i=2;i<=11;i++)h11=ho.forward(h11);
  // Diagnostic screen using the maximal locally admissible H.
  // once powers agree, step them forward until mismatch or return.
  U x=g11,y=h11,diff=x^y;
  if(!diff){
   for(int t=1;t<=60;t++){
    x=out.forward(x);y=ho.forward(y);
    diff=x^y;
    if(diff||x==g11)break;
   }
   assert(diff||x==g11);
  }
  if(diff)count[6]++;
  else count[7]++;
  // The possibility of eventual asymmetry at cyclic endpoints for H_max
  // is diagnostic only and is never used to discard all its subgraphs.
  U flags=0;
  for(int i=0;i<n;i++)if(closure&edge(i,i))flags|=(1u<<i);
  U cyclicPairs=0;for(int i=0;i<n;i++)if(flags>>i&1)cyclicPairs|=flags<<(5*i);
  // Ensure H also sits in its periodic part by time 17, check 60 offsets.
  if(diff){
   U a=g11,b=h11;
   for(int j=0;j<6;j++){a=out.forward(a);b=ho.forward(b);}
   U aa=a,bb=b,mismatch=0;
   for(int j=0;j<60;j++){
    mismatch|=b&~a;
    a=out.forward(a);b=ho.forward(b);
    if(a==aa&&b==bb)break;
   }
   assert(a==aa&&b==bb);
   if(mismatch&cyclicPairs)count[8]++;else count[9]++;
   int m=exact(g,h,ext); assert((m==-1)==bool(mismatch&cyclicPairs));
   freq[omp_get_thread_num()][{2,m}]++;
  }
 }
 array<Stats,3> all;
 for(auto &r:bythread)for(int j=0;j<3;j++)all[j].add(r[j]);
 assert(all[0].count[5]==(int)wi.size());
 cout<<"G_type,essential,periodic_from_11_nonprimitive,addable,eq1,eq1_and_addable,W5_confirmed,Hmax_diff_from_11,Hmax_same_from_11,Hmax_diff_and_infinite,Hmax_diff_and_finite\n";
 for(int j=0;j<3;j++){
  cout<<(j==0?"primitive":j==1?"strong_periodic":"reducible");
  for(int i=0;i<10;i++)cout<<','<<all[j].count[i];
  cout<<'\n';
 }
 map<pair<int,int>,long long> f;
 for(auto& t:freq)for(auto& u:t)f[u.first]+=u.second;
 ofstream file("costs5.csv");file<<"family,M,labelled_pairs\n";
 for(auto [k,v]:f)file<<(k.first==0?"W5_both":k.first==1?"W5_single":"reducible_Hmax_diff")<<','<<k.second<<','<<v<<'\n';
}
