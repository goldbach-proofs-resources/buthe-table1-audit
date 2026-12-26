// Independent integer enclosure of psi(x;q,a) on the first BMOR band.
// Build: g++ -O3 -std=c++20 ap_window.cpp -o ap_window
// All logarithm and comparison arithmetic is integer. See README.md for error budgets.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using U = std::uint64_t;
constexpr U start = 8000000000ULL, finish = 10000000000ULL;
constexpr U scale = 1ULL << 25, unit = 1ULL << 30, grid = 1ULL << 16;
constexpr U slack = 768, block = 200000, last = 105;
constexpr U series(U m) {  // unit * log(m/grid), rounded down
    U z = (m-grid)*unit/(m+grid), t = z, s = 0;
    for (unsigned j=1; j<=23; j+=2) {
        s += t/j;
        t = ((t*z/unit)*z)/unit;
    }
    return 2*s;
}
constexpr U log_two = series(2*grid);
std::array<U,grid> logs;
U label(U p) {
    unsigned e = std::bit_width(p)-1;
    U m = (p*grid) >> e;
    return (e*log_two + logs[m-grid])/(unit/scale);
}

// Each q divides at least one bucket size. Constant divisors avoid a division per q.
template<unsigned... D> struct Histogram {
    template<unsigned d> static inline std::array<U,d> bins{};
    static void add(U n, U w) { ((bins<D>[n%D] += w), ...); }
    static U value(unsigned q, unsigned a) {
        U sum = 0;
        bool matched = ((D%q==0 && [&]() {
            for (unsigned i=a; i<D; i+=q) sum += bins<D>[i];
            return true;
        }()) || ...);
        if (!matched) throw std::logic_error("uncovered modulus");
        return sum;
    }
};
using Counts = Histogram<61,67,71,73,79,83,86,89,94,97,101,103,162,174,186,276,300,385,
                         455,504,720,792,1020,1140,1470,2496,3034,3127>;

struct Mark { U next, step; };
struct Extremum {
    std::int64_t margin = INT64_MAX;
    U l=0, u=0, a=0, observed=0, required=0;
    void record(U left, U right, unsigned residue, U lhs, U rhs) {
        auto d = std::int64_t(lhs)-std::int64_t(rhs);
        if (d < margin) {
            margin=d; l=left; u=right; a=residue; observed=lhs; required=rhs;
        }
    }
};

int main(int argc, char** argv) {
    const bool sample = argc==2 && std::string(argv[1])=="--sample";
    if (argc>1 && !sample) throw std::invalid_argument("only --sample is supported");
    for (U i=0; i<grid; ++i) logs[i]=series(i+grid);
    std::vector<Mark> marks;
    std::vector<std::pair<U,U>> powers;
    std::vector<bool> composite(100001);
    for (U p=2; p*p<=finish; ++p) {
        if (composite[p]) continue;
        for (U k=p*p; k<composite.size(); k+=p) composite[k]=true;
        if (p!=2) marks.push_back({p*p,2*p});
        for (U k=p*p; k<=finish; ) {
            powers.emplace_back(k,label(p));
            if (k>finish/p) break;
            k*=p;
        }
    }
    std::sort(powers.begin(), powers.end());
    auto power = powers.begin();
    std::array<unsigned,last+1> phi{};
    std::array<Extremum,last+1> lower{},upper{};
    std::array<std::array<U,last>,last+1> previous{};
    std::vector<std::pair<unsigned,unsigned>> classes;
    for (unsigned q=3; q<=last; ++q)
        for (unsigned a=1; a<q; ++a)
            if (std::gcd(a,q)==1) { ++phi[q]; classes.emplace_back(q,a); }
    if (classes.size()!=3372) throw std::logic_error("class count");
    Counts::add(2,label(2));
    U prime_count=1, windows=0;
    std::array<unsigned char,block/2> sieve;
    for (U l=0; l<finish; l+=block) {
        U u=l+block;
        sieve.fill(0);
        if (!l) sieve[0]=1;
        for (auto& mark : marks) {
            for (;mark.next<u;mark.next+=mark.step) sieve[(mark.next-l)/2]=1;
        }
        for (U i=0; i<sieve.size(); ++i) if (!sieve[i]) {
            const U p=l+2*i+1;
            Counts::add(p,label(p));
            ++prime_count;
        }
        while (power!=powers.end() && power->first<=u) {
            Counts::add(power->first,power->second);
            ++power;
        }
        if (sample) {
            std::cout<<"q,a,ticks\n";
            for (auto [q,a]:classes) std::cout<<q<<','<<a<<','<<Counts::value(q,a)<<'\n';
            return 0;
        }
        if (u%1000000000ULL==0) std::cerr<<"n="<<u<<" primes="<<prime_count<<"\n";
        if (u<start) continue;
        for (auto [q,a] : classes) {
            const U value=Counts::value(q,a);
            if (l>=start) {
                const U b=scale*l/(840*24);
                // Lower: psi(l) >= u/phi - b. Upper: psi(u) <= l/phi + b.
                lower[q].record(l,u,a,previous[q][a]+b,(u*scale+phi[q]-1)/phi[q]);
                upper[q].record(l,u,a,l*scale/phi[q]+b,value+(u/q+1)*slack);
            }
            previous[q][a]=value;
        }
        if (l>=start) ++windows;
    }
    if (windows*block!=finish-start || power!=powers.end() || prime_count!=455052511ULL)
        throw std::logic_error("incomplete scan");
    std::cout<<"q,phi,side,margin_ticks,l,u,a,lhs_ticks,rhs_ticks\n";
    bool passed=true;
    for (unsigned q=3; q<=last; ++q) {
        for (int side=0; side<2; ++side) {
            const auto& w = side?upper[q]:lower[q];
            std::cout<<q<<','<<phi[q]<<','<<(side?"upper":"lower")<<','<<w.margin<<','
                     <<w.l<<','<<w.u<<','<<w.a<<','<<w.observed<<','<<w.required<<'\n';
            if (w.margin<0 || w.margin==INT64_MAX) passed=false;
        }
    }
    std::cerr<<"windows="<<windows<<" prime_powers_exp_ge_2="<<powers.size()
             <<" sides="<<2*windows*classes.size()<<" result="<<(passed?"PASS":"INCONCLUSIVE")<<'\n';
    return passed?0:1;
}
