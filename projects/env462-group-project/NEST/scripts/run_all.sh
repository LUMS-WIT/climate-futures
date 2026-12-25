for S in OFF_25 OFF_50 OFF_90 OFF_CENSUS CAP_F0 OFF_90_CAP_F0 OFF_90_FREEZE DEEP_10 DEEP_25 OFF_90_DEEP_25; do
  python3 project_outputs/run_scenarios.py $S LTS_nexus_v2 || echo "FAILED $S"
  mix-models nest-pak report -s $S --theme water --theme energy-for-water || true
done
for S in OFF_90 OFF_90_CAP_F0; do
  python3 project_outputs/run_scenarios.py $S LTS_nexus_v2_rcp70 ${S}_R70 || echo "FAILED ${S}_R70"
  mix-models nest-pak report -s ${S}_R70 --theme water --theme energy-for-water || true
done
mix-models nest-pak report -s LTS_nexus_v2_rcp70 --theme water --theme energy-for-water || true
