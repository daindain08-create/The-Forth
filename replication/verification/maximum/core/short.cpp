// Full traversal of H words to length 2B+1, independent free-end dynamic programming.
// Only the two central cuts can attain B since the shorter side must have size >= B.
#include <bits/stdc++.h>
using namespace std;
using Row=array<int,8>;
int n,B,N,word_[100],leftcost[100];
unsigned long long leaves,all,high,ties;
string winner;int wincuts;
inline int step(Row const&v,Row&w,int x){
 int m=200;
 for(int i=0;i<n;i++){
  int f=v[i==0?n-1:i-1];
  if(i==2)f=min(f,v[0]);
  w[i]=f+(x!=i);
  m=min(m,w[i]);
 }
 return m;
}
int suffix(int st,int len){
 Row x={},y={};
 for(int p=st;p<len;p++){step(x,y,word_[p]);x=y;}
 return *min_element(x.begin(),x.begin()+n);
}
void dfs(int pos,Row const&dp,int x){
 word_[pos]=x;Row w={};int c=step(dp,w,x);leftcost[pos+1]=c;all++;
 if(pos+1>=2*B && c>=B){
  int q=0;
  for(int i=B;i<=pos+1-B;i++){
   if(c-leftcost[i]<B)continue;
   int g=c-leftcost[i]-suffix(i,pos+1);
   assert(g<=B);
   if(g==B)q++;
  }
  if(q){
   assert(pos+1==N);
   string s;
   for(int j=0;j<N;j++)s+=char('0'+word_[j]);
   winner=s;ties+=q;high++;wincuts=q;
  }
 }
 if(pos+1==N){leaves++;return;}
 dfs(pos+1,w,(x+1)%n);
 if(x==0||x==1||x==n-1)dfs(pos+1,w,(x+2)%n);
}
int main(int argc,char**argv){
 assert(argc==2);
 ofstream f(string(argv[1])+"/short.csv");
 f<<"n,B,length,all_positive_lengths,last_length,attaining_words,attaining_cuts,word\n";
 for(n=4;n<=7;n++){
  B=n*(n-3);N=2*B+1;
  all=leaves=high=ties=0;winner="";wincuts=0;
  for(int x=0;x<n;x++)dfs(0,Row{},x);
  string t;int x=3;
  for(int i=0;i<B;i++){t+=char('0'+x);x=x==0?2:(x+1)%n;}
  assert(high==1&&wincuts==2&&winner==t+'1'+t);
  f<<n<<','<<B<<','<<N<<','<<all<<','<<leaves<<','<<high<<','<<ties<<','<<winner<<endl;
 }
}
