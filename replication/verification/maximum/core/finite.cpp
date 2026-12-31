// Unrestricted enumeration of essential G with K_one = 1 through n=4.
#include <bits/stdc++.h>
using namespace std;
using Mat=int;
int n;
inline bool has(Mat g,int i,int j){return g>>(n*i+j)&1;}
Mat rev(Mat g){int h=0;for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(has(g,i,j))h|=1<<(n*j+i);return h;}
Mat prod(Mat g,Mat h){int r=0;for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(has(g,i,j))r|=((h>>(n*j))&((1<<n)-1))<<(n*i);return r;}
bool total(Mat g){for(int i=0;i<n;i++)if(!((g>>(n*i))&((1<<n)-1)))return false;return true;}
int exponent(Mat G){
 int f=(1<<(n*n))-1,t=G;
 for(int d=1;d<=(n-1)*(n-1)+1;d++,t=prod(t,G))if(t==f)return d;
 return -1;
}
int bound(Mat G,Mat H,int e){ // -1 iff eventual criterion fails
 if(e>0)return e-1;
 int cyc=0,U=G,V=H;
 for(int i=1;i<=n;i++,U=prod(U,G))for(int x=0;x<n;x++)if(has(U,x,x))cyc|=1<<x;
 map<pair<int,int>,int> seen;int last=0;U=G;
 for(int d=1;;d++){
  auto key=make_pair(U,V);
  if(seen.count(key)){
   if(last>=seen[key])return -1;
   return last+2*(n-__builtin_popcount(cyc));
  }
  seen[key]=d;
  for(int i=0;i<n;i++)for(int j=0;j<n;j++)
   if((cyc>>i&1)&&(cyc>>j&1)&&has(V,i,j)&&!has(U,i,j))last=d;
  U=prod(U,G);V=prod(V,H);
 }
}
const int INF=99;
using Vec=array<int,4>;
struct Node{int x; Vec a; int depth; bool clean;vector<int> adj;};
vector<Node> machine(Mat G, Mat H,int B){ // longest legal suffix, capped at max(1,B)
 int P=max(1,B);
 vector<Node> v;
 unordered_map<long long,int> ids;
 auto add=[&](int x, Vec a){
  int lo=*min_element(a.begin(),a.begin()+n); assert(lo<=1);
  long long key=x;
  for(int j=0;j<n;j++){a[j]-=lo;if(a[j]>B)a[j]=INF;key=key*128+a[j];}
  if(ids.count(key))return ids[key];
  int i=v.size();ids[key]=i;v.push_back({x,a,1,false,{}});return i;
 };
 for(int i=0;i<n;i++){Vec a={1,1,1,1};a[i]=0;int t=add(i,a);v[t].clean=true;}
 for(int i=0;i<(int)v.size();i++){
  Vec u={INF,INF,INF,INF};
  for(int j=0;j<n;j++)for(int k=0;k<n;k++)if(has(G,k,j))u[j]=min(u[j],v[i].a[k]);
  for(int x=0;x<n;x++)if(has(H,v[i].x,x)){
   Vec a=u;for(int j=0;j<n;j++)a[j]+=x!=j;
   int k=add(x,a);if(has(G,v[i].x,x))v[i].adj.push_back(k);
  }
 }
 queue<int> q;
 for(int i=0;i<(int)v.size();i++)q.push(i);
 while(q.size()){
  int i=q.front();q.pop();
  for(int j:v[i].adj){
   bool c=v[i].clean&&!v[j].clean;
   int d=min(P,v[i].depth+1);
   if(c||d>v[j].depth){v[j].depth=max(v[j].depth,d);v[j].clean|=c;q.push(j);}
  }
 }
 return v;
}
// A local test for a single extra arc. Quantifiers over *all* legal incident contexts.
int extras(int G){
 int z=0,P=prod(G,G);
 for(int a=0;a<n;a++)for(int b=0;b<n;b++)if(!has(G,a,b)){
  bool l=true,r=true;
  for(int x=0;x<n;x++){
   if(has(G,x,a)&&!has(P,x,b))l=false;
   if(has(G,b,x)&&!has(P,a,x))r=false;
  }
  if(l||r)z|=1<<(a*n+b);
 }
 return z;
}
pair<int,int> canon(int G,int H){
 int t[]={0,1,2,3};
 pair<int,int>best{G,H};
 do{
  int g=0,h=0;
  for(int i=0;i<n;i++)for(int j=0;j<n;j++){
   if(has(G,i,j))g|=1<<(t[i]*n+t[j]);
   if(has(H,i,j))h|=1<<(t[i]*n+t[j]);
  }
  best=min(best,make_pair(g,h));
 }while(next_permutation(t,t+n));
 return best;
}
int main(int argc,char**argv){
 assert(argc==2);
 ofstream summary(string(argv[1])+"/all4.csv"),obs(string(argv[1])+"/orbits.csv");
 summary<<"n,primitive,M,number\n";obs<<"n,G,H,number\n";
 for(n=2;n<=4;n++){
  int lim=n==2?1:n==3?2:4;
  map<pair<int,int>,long long> b,cls;
  int mx=-1;
  long long pairs=0;
  for(int G=1;G<(1<<(n*n));G++){
   if(!total(G)||!total(rev(G)))continue;
   vector<int>t={0,1,2,3};int who=0;
   do{
    int g=0;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(has(G,i,j))g|=1<<(t[i]*n+t[j]);
    if(g<G){who=0;break;}
    if(g==G)who++;
   }while(next_permutation(t.begin(),t.begin()+n));
   if(!who)continue;
   int mult=(n==4?24:n==3?6:2)/who;
   int e=exponent(G),z=extras(G);
   for(int f=z;f;f=(f-1)&z){
    int H=G|f, U=bound(G,H,e),m=-1;
    if(U>=0){
     auto L=machine(G,H,U),R=machine(rev(G),rev(H),U);
     int a=-1,r=-1,s=-1;
     for(auto &x:L){
      Vec v={INF,INF,INF,INF};
      for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(has(G,i,j))v[j]=min(v[j],x.a[i]);
      for(auto&y:R)if(has(H,x.x,y.x)){
       int q=INF;
       for(int j=0;j<n;j++)q=min(q,v[j]+y.a[j]);
       assert(q<=U);m=max(m,q);
       if(x.clean)a=max(a,q);
       if(y.clean)r=max(r,q);
       if(x.clean&&y.clean)s=max(s,q);
      }
     }
     assert(s==1&&m==a&&m==r);
     mx=max(mx,m);
    }
    if(m>=lim)cls[canon(G,H)]+=mult;
    pairs+=mult;b[{e>0,m}]+=mult;
   }
  }
  for(auto [key,val]:b)summary<<n<<','<<key.first<<','<<key.second<<','<<val<<endl;
  for(auto [key,val]:cls)obs<<n<<','<<key.first<<','<<key.second<<','<<val<<endl;
  cerr<<n<<" pairs "<<pairs<<" mx "<<mx<<" classes "<<cls.size()<<endl;
 }
}
