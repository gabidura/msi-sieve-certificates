// Paper V v16: separate-coordinate factor-count replay of both historical batches.
// Does not use the historical residual-depth modular-slicing implementation.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <future>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
namespace fs=std::filesystem;
constexpr int Q=30030, LIMIT=1000000;
const char* header="N,z,y,lo,hi,M,small_prime_count,residual_prime_count,base_survivor_count,actual_survivor_count,max_residual_depth,bonf_K_1,bonf_K_3,bonf_K_5,bonf_K_7\r\n";
struct Divisor { uint32_t inv, bound; bool divides(uint32_t x)const{return uint32_t(x*inv)<=bound;} };
Divisor magic(int p){uint32_t a=uint32_t(p),v=1; for(int i=0;i<5;++i)v*=2-a*v; return {v,UINT32_MAX/a};}
int isqrt(int n){int z=int(std::sqrt(double(n)));while((z+1)*(z+1)<=n)++z;while(z*z>n)--z;return z;}
std::vector<int> primes(){std::vector<int> ps;for(int p=2;p<=1000;++p){bool good=true;for(int q:ps){if(q*q>p)break;if(p%q==0){good=false;break;}}if(good)ps.push_back(p);}return ps;}
using Wheel=std::vector<std::vector<uint16_t>>;
Wheel build_wheel(){std::vector<int>a;for(int x=0;x<Q;++x)if(std::gcd(x,Q)==1)a.push_back(x);Wheel w(Q/2);for(int x:a)for(int y:a)w[((x+y)%Q)/2].push_back(uint16_t(x));return w;}
using Hist=std::array<int64_t,16>;
int64_t choose(int t,int k){if(t<k)return 0;int64_t c=1;for(int j=1;j<=k;++j)c=c*(t-j+1)/j;return c;}
void emit(std::ostream& f,int N,int z,int y,int pc,const Hist& h){int64_t A=0;int last=0;for(int t=0;t<int(h.size());++t){A+=h[t];if(h[t])last=t;}int small=y==13?6:11;
 f<<N<<','<<z<<','<<y<<','<<z+1<<','<<N-z-1<<','<<N-2*z-1<<','<<small<<','<<pc-small<<','<<A<<','<<h[0]<<','<<last;
 for(int K:{1,3,5,7}){int64_t L=h[0];for(int t=1;t<=last;++t)L-=h[t]*choose(t-1,K);f<<','<<L;}f<<"\r\n";
}
template<int C> void count_pairs(int N,int z,const std::vector<uint16_t>& residues,const std::vector<uint8_t>& depth,const std::array<Divisor,4>& ds,Hist& h13,Hist& h31){
 int mid=N/2,lo=z+1,hi=mid-1;
 for(int base=0;base<=hi;base+=Q){auto a=residues.begin(),b=residues.end();if(lo>base)a=std::lower_bound(a,b,lo-base);if(hi-base<Q-1)b=std::upper_bound(a,b,hi-base);
  for(auto it=a;it!=b;++it){int x=base+*it;unsigned u=depth[x],v=depth[N-x];int t=int((u&127)+(v&127));for(int j=0;j<C;++j)t-=int(ds[j].divides(uint32_t(x)));++h13[t];if(((u|v)&128)==0)++h31[t];}
 }
 for(auto& h:h13)h*=2;for(auto& h:h31)h*=2;
 if(mid>=lo && std::gcd(mid,Q)==1){unsigned d=depth[mid];++h13[d&127];if(!(d&128))++h31[d&127];}
}
void worker(int first,int last,const fs::path& out,const Wheel& w,const std::vector<int>& ps){
 std::vector<uint8_t> depth(last+1);size_t pi=0;std::array<Divisor,4> shared{};
 std::ofstream a(out/("y13_"+std::to_string(first)+".part"),std::ios::binary), b(out/("y31_"+std::to_string(first)+".part"),std::ios::binary);if(!a||!b)throw std::runtime_error("Cannot open shard");
 for(int N=first;N<=last;N+=2){int z=isqrt(N);while(pi<ps.size()&&ps[pi]<=z){int p=ps[pi++];if(p>13)for(int x=p;x<=last;x+=p){if(p<=31)depth[x]|=128;++depth[x];}}
  int C=0;for(size_t i=6;i<pi;++i)if(N%ps[i]==0){if(C==4)throw std::runtime_error("Unexpected shared-prime count");shared[C++]=magic(ps[i]);}
  Hist h13{},h31{};const auto& r=w[(N%Q)/2];switch(C){case 0:count_pairs<0>(N,z,r,depth,shared,h13,h31);break;case 1:count_pairs<1>(N,z,r,depth,shared,h13,h31);break;case 2:count_pairs<2>(N,z,r,depth,shared,h13,h31);break;case 3:count_pairs<3>(N,z,r,depth,shared,h13,h31);break;case 4:count_pairs<4>(N,z,r,depth,shared,h13,h31);break;}
  emit(a,N,z,13,int(pi),h13);emit(b,N,z,31,int(pi),h31);
 }
 a.close();b.close();if(!a||!b)throw std::runtime_error("Failed to write shard");
}
int main(int argc,char**argv){try{if(argc!=5)throw std::runtime_error("Usage: factor_pair_verify START STOP WORKERS OUTPUT_DIRECTORY");int first=std::stoi(argv[1]),last=std::stoi(argv[2]),workers=std::stoi(argv[3]);if(first<100000||last>LIMIT||first>last||first%2||last%2||workers<1)throw std::runtime_error("Invalid range or worker count");fs::path out=argv[4];fs::create_directories(out);auto begin=std::chrono::steady_clock::now();auto ps=primes();auto w=build_wheel();int n=(last-first)/2+1;workers=std::min(workers,n);std::vector<std::future<void>> tasks;std::vector<int> starts;
 for(int i=0;i<workers;++i){int l=first+2*int(int64_t(n)*i/workers),r=first+2*int(int64_t(n)*(i+1)/workers-1);starts.push_back(l);tasks.emplace_back(std::async(std::launch::async,[&,l,r]{worker(l,r,out,w,ps);}));}
 for(auto& task:tasks)task.get();
 for(int y:{13,31}){std::ofstream f(out/("batch_y"+std::to_string(y)+"_factor_pair.csv"),std::ios::binary);if(!f)throw std::runtime_error("Cannot create combined CSV");f<<header;for(int s:starts){auto path=out/("y"+std::to_string(y)+"_"+std::to_string(s)+".part");std::ifstream g(path,std::ios::binary);if(!g)throw std::runtime_error("Cannot open completed shard");f<<g.rdbuf();if(!f)throw std::runtime_error("Cannot combine shard");g.close();fs::remove(path);}f.close();if(!f)throw std::runtime_error("Cannot close combined CSV");}
 std::cout<<"Generated "<<2*n<<" rows in "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count()<<" seconds\n";return 0;}catch(const std::exception&e){std::cerr<<"ERROR: "<<e.what()<<'\n';return 1;}}
