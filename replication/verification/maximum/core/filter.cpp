// Boolean walk-length screen, independent of the cost automaton. Two necessary conditions for M >= n(n-3).
#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;
static int n;
static U F,mask;
inline U row(U a,int i){return (a>>(n*i))&mask;}
inline U mul(U a,U b){
 U res=0;
 for(int i=0;i<n;i++){
  U z=0;
  for(U h=row(a,i);h;h&=h-1)z|=row(b,__builtin_ctz(h));
  res|=z<<(n*i);
 }
 return res;
}
U addable(U g){
 U g2=mul(g,g),r=0;
 for(int a=0;a<n;a++)for(int b=0;b<n;b++)if(!(row(g,a)>>b&1)){
  bool L=true,R=true;
  for(int i=0;i<n;i++){
   if((row(g,i)>>a&1)&&!(row(g2,i)>>b&1))L=false;
   if((row(g,b)>>i&1)&&!(row(g2,a)>>i&1))R=false;
  }
  if(L||R)r|=1u<<(a*n+b);
 }
 return r;
}
U enc(vector<int> v,int kind){
 U g=0;for(int i=0;i<n;i++)g|=1u<<(n*v[i]+v[(i+1)%n]);
 g|=1u<<(n*v[0]+v[2]);
 if(kind!=1)g|=1u<<(n*v[1]+v[3]);
 if(kind==3)g|=1u<<(n*v[n-1]+v[1]);
 return g;
}
int main(int argc,char**argv){
 assert(argc==2);ofstream out(string(argv[1])+"/filter.csv");
 out<<"n,primitive,K_ge_B,pair_screen,addable,with_two,expected_W\n";
 for(n=4;n<=5;n++){
  mask=(1u<<n)-1;F=(1u<<(n*n))-1;
  int B=n*(n-3);
  long long prim=0,a=0,b=0,c=0,d=0;
  vector<int> v(n);iota(v.begin(),v.end(),0);map<U,U> expected;
  do{expected[enc(v,1)]=enc(v,3);}while(next_permutation(v.begin(),v.end()));
  const auto want=expected;
  #pragma omp parallel for schedule(dynamic,8192) reduction(+:prim,a,b,c,d)
  for(int gi=1;gi<=int(F);gi++){
   U g=gi,cc=0;bool ok=true;
   for(int i=0;i<n;i++){U r=row(g,i);if(!r){ok=false;break;}cc|=r;}
   if(!ok||cc!=mask)continue;
   U p=g,prev=p;int j=1;
   while(p!=F&&j<B){prev=p;p=mul(p,g);if(p==prev)break;j++;}
   if(p==F){prim++;continue;}
   if(p==prev&&j>1)continue;
   U Z=p;
   while(j<(n-1)*(n-1)+1&&Z!=F){Z=mul(Z,g);j++;}
   if(Z!=F)continue;
   prim++;
   U gt=0;
   for(U z=g;z;z&=z-1){int k=__builtin_ctz(z);gt|=1u<<(n*(k%n)+k/n);}
   U no=F^p,no1=F^mul(p,g);
   U X=no,Y=no;
   for(int i=1;i<B&&X;i++){
    X=no&mul(gt,mul(X,g));
    Y=no&mul(gt,mul(Y,g)&no1);
   }
   if(!X)continue;
   a++;if(!Y)continue;
   b++;U e=addable(g);if(!e)continue;
   c++;if(__builtin_popcount(e)>=2)d++;
   assert(want.count(g)&&want.at(g)==(g|e));
  }
  assert(c==int(want.size())&&c==d);
  out<<n<<','<<prim<<','<<a<<','<<b<<','<<c<<','<<d<<','<<want.size()<<endl;
 }
}
