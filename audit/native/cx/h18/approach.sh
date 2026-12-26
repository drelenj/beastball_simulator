#!/bin/sh
# Controlled-arrival ablation and the carrier's state at first contact.
set -eu
lab=audit/native/cx/h18
build=${1:-build}
where=$(mktemp -d)
trap 'rm -rf "$where"' EXIT
sed -e '/^int main/,$d' -e '/if (policy > 0 && end.first >= 0)/,+1d' \
    -e '/struct End {/a\  double heightAt{}, supportAt{}, runnerSpeed{}, brakeNeeded{}, offsetAt{}; bool airborne{};' \
    -e '/end.contactMove = int(b.d.move);/a\        end.heightAt=q.position[2];end.supportAt=cp.reach-cp.distance;end.runnerSpeed=planar(q.velocity);end.airborne=b.air();end.offsetAt=off;end.brakeNeeded=closing>0?closing*closing/(2*(std::max(0.,dist)+cp.reach)):0;' \
    engine/tests/decision/given.cpp > "$where/main.cpp"
cat >>"$where/main.cpp" <<'CPP'
int main() {
  Test t(load_match("engine/rules/section13.txt"),"engine/rules/epv-v2.txt");
  std::cout<<"case,exact,seed,policy,task,cue,arrival,touch,down,tackle,close_mps,required_brake,runner_mps,runner_z,airborne,strike_height_error,tackler_support,held_ms,security_N,reason\n";
  for (int sample=0;sample<=4;++sample) {
    exact_execution=!sample;
    const int seed=sample ? sample:1;
    for(const auto &s:t.cases) {
      if(s.block() || s.axis!="control")continue;
      for(int policy:{0,36}) {
        End r=t.play(s,100000*seed+s.pairing,policy);
        std::cout<<s.id<<','<<exact_execution<<','<<seed<<','<<policy<<','<<s.task<<','<<s.cue
          <<','<<r.arrival<<','<<r.first<<','<<r.down<<','<<r.stopped<<','<<r.contactSpeed
          <<','<<r.brakeNeeded<<','<<r.runnerSpeed<<','<<r.heightAt<<','<<r.airborne<<','<<r.offsetAt
          <<','<<r.supportAt<<','<<r.held<<','<<r.securityAt<<','<<r.why<<'\n';
      }
    }
  }
}
CPP
c++ -std=c++20 -O3 -DNDEBUG -ffp-contract=off -Iengine/include -Iengine/tests/decision \
  "$where/main.cpp" "$build/libcx_core.a" -o "$where/trial"
"$where/trial" > "$where/response.csv"
gzip -n -c "$where/response.csv" > "$lab/response.csv.gz"
