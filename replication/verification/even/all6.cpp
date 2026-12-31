// Scan all essential six-vertex G. Labels are sorted by (outdegree,loop,indegree).
// The weights restore the labeled count without assuming trivial automorphisms.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using U=uint64_t;
using A=array<int,6>;
const U all=(1ULL<<36)-1;
const int fac[]={1,1,2,6,24,120,720};
vector<int> choices[6][13];
int typeOf[6][64];
U encode(const A& g){
 U z=0; for(int i=0;i<6;i++) z|=U(g[i])<<(6*i); return z;
}
U mult(U x,const A& g){
 U y=0;for(int i=0;i<6;i++,x>>=6){
  int r=0;for(int mask=x&63;mask;mask&=mask-1) r|=g[__builtin_ctz(mask)];
  y|=U(r)<<(6*i);
 }return y;
}
bool cycle(int set,const A& g){
 int x=set;
 for(int t=0;t<6;t++){int y=0;for(int m=x;m;m&=m-1)y|=g[__builtin_ctz(m)];x=set&y;}
 return x!=0;
}
struct Scan{
 A g{}; U sorted=0,lab=0,late=0,pass=0,prims=0,eq=0;
 map<U,U> keep;
 void test(int cols){
  if(cols!=63)return;
  int last=-1,run=0,den=1;
  for(int i=0;i<6;i++){
   int d=0;for(int j=0;j<6;j++) d+=(g[j]>>i)&1;
   int k=8*typeOf[i][g[i]]+d;
   if(k<last)return;
   if(k!=last)den*=fac[run],run=0;
   last=k;run++;
  }
  int w=720/(den*fac[run]); sorted++;lab+=w;
  U m[128];m[1]=encode(g);
  int l=1,j=0;U cyc=m[1];
  for(;;){
   if(m[l]==all){prims+=w;j=l;break;}
   assert(l<126);
   U z=mult(m[l],g);
   j=l;while(j && m[j]!=z) --j;
   if(j)break;
   m[++l]=z;cyc|=z;
  }
  // j starts the eventual periodic part. A finite discrepancy at time
  // s >= 13 needs a transient endpoint or a missing bit in m[s].
  if(j<=13){if(j==13)eq+=w;return;}
  late+=w;
  int transient=0;
  for(int i=0;i<6;i++)if(!((cyc>>(7*i))&1))transient|=1<<i;
  U holes=0;
  for(int s=13;s<j;s++){
   int k=s;while(k<j)k+=l-j+1;
   holes|=m[k]&~m[s];
  }
  int rows=0,columns=0;
  for(int i=0;i<6;i++){
   int r=(holes>>(6*i))&63;
   if(r)rows|=1<<i;
   columns|=r;
  }
  if(!transient && !(cycle(rows,g)&&cycle(columns,g)))return;
  pass+=w;
  // All accepted representatives must be handled in the exact cost pass.
  keep[encode(g)]+=w;
 }
 void rec(int i,int type,int cols){
  if(i==6){test(cols);return;}
  for(int r:choices[i][type]){g[i]=r;rec(i+1,typeOf[i][r],cols|r);}
 }
};
int main(){
 for(int i=0;i<6;i++)for(int r=1;r<64;r++){
  int k=2*(__builtin_popcount(r)-1)+((r>>i)&1);
  typeOf[i][r]=k;
  for(int j=0;j<=k;j++)choices[i][j].push_back(r);
 }
 Scan s;
 #pragma omp parallel for schedule(dynamic,1)
 for(int x=1;x<=63;x++){
  Scan b;b.g[0]=x;b.rec(1,typeOf[0][x],x);
  #pragma omp critical
  {
   s.lab+=b.lab;s.sorted+=b.sorted;s.late+=b.late;s.pass+=b.pass;s.prims+=b.prims;s.eq+=b.eq;
   for(auto z:b.keep)s.keep[z.first]+=z.second;
  }
 }
 assert(s.lab==57366997447ULL);
 cerr<<"degree_sorted "<<s.sorted<<"\nessential "<<s.lab<<"\nprimitive "<<s.prims<<"\nperiodic_from_13_exact "<<s.eq<<"\nperiodic_start_gt_13 "<<s.late<<"\npassing_G_labeled "<<s.pass<<"\npassing_sorted "<<s.keep.size()<<"\n";
 for(auto z:s.keep)cout<<z.first<<" "<<z.second<<"\n";
}
