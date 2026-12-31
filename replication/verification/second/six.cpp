// Every labelled loopless oriented graph on six vertices. No rooting or isomorphism reduction.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
using namespace std;
using Mat=array<unsigned,6>;
constexpr int n=6, K=13;
Mat g;
long long total,sc,primitive,large,local,bridge,wpair;
Mat mul(Mat a, Mat b){
    Mat c{};
    for(int i=0;i<n;i++)for(unsigned z=a[i];z;z&=z-1)c[i]|=b[__builtin_ctz(z)];
    return c;
}
bool full(Mat a){for(unsigned v:a)if(v!=63)return false;return true;}
bool arc(Mat a,int i,int j){return (a[i]>>j)&1;}
void check(){
    total++;
    unsigned z=0;for(auto r:g){if(!r)return;z|=r;}if(z!=63)return;
    Mat f=g;
    for(int i=0;i<n;i++){
        f[i]|=1u<<i;
        for(int j=0;j<n;j++)if(arc(f,j,i))f[j]|=f[i];
    }
    if(!full(f))return;
    sc++;
    Mat a=g,b{},c{};
    int e=1;
    while(!full(a)&&e<26){
        if(e==K)b=a;
        if(e==K+1)c=a;
        a=mul(a,g);++e;
    }
    if(!full(a))return;
    primitive++;
    if(e<K+2)return;
    large++;
    Mat q=mul(g,g);int adds=0;
    for(int x=0;x<n;x++)for(int y=0;y<n;y++)if(!arc(g,x,y)){
        bool ok1=true,ok2=true;
        for(int i=0;i<n;i++){
            if(arc(g,i,x)&&!arc(q,i,y))ok1=false;
            if(arc(g,y,i)&&!arc(q,x,i))ok2=false;
        }
        adds+=(ok1||ok2);
    }
    if(!adds)return;
    local++;
    // all pairs of G-walks X,Y of K vertices with obstructions for both offsets
    Mat live{};
    for(int i=0;i<n;i++)live[i]=63^b[i];
    for(int l=1;l<K;l++){
        Mat step=mul(live,g), next{};
        for(int x=0;x<n;x++)for(int u=0;u<n;u++)if(arc(g,x,u))
            next[u]|=step[x]&~c[x]&~b[u];
        live=next;
    }
    if(*max_element(live.begin(),live.end())==0)return;
    bridge++;
    // Identify W_6 by actually following its Hamilton cycle
    for(int i=0;i<n;i++)if(__builtin_popcount(g[i])==2){
        for(unsigned w=g[i];w;w&=w-1){
            int u=__builtin_ctz(w);unsigned seen=1u<<i;
            if((g[i]^(1u<<u))!=g[u])continue;
            while(!(seen>>u&1)&&__builtin_popcount(g[u])==1){seen|=1u<<u; u=__builtin_ctz(g[u]);}
            if(seen==63&&u==i&&adds==2){wpair++;return;}
        }
    }
    assert(false);
}
void rec(int i,int j){
    if(i==n-1){check();return;}
    if(j==n){rec(i+1,i+2);return;}
    rec(i,j+1);g[i]|=1u<<j;rec(i,j+1);g[i]^=1u<<j;
    g[j]|=1u<<i;rec(i,j+1);g[j]^=1u<<i;
}
int main(){
    rec(0,1);
    printf("oriented,strong,primitive,exponent_ge_15,has_extra,passes_both_offsets,W6\n%lld,%lld,%lld,%lld,%lld,%lld,%lld\n",total,sc,primitive,large,local,bridge,wpair);
    assert(total==14348907 && bridge==720 && wpair==720);
}
