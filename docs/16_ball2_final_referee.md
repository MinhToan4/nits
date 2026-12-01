variant | tracked frames (mean over clips) | LABELLED frames: hit-rate (all) | HELD-OUT hit-rate | false-alarm held-out | false-alarm all
old    |   39.8%                       |  68/150 =  45.3%       |  8/18 =  44.4%  |  1/22 =   4.5%       |  1/39 =   2.6%
own    |   63.1%                       | 103/150 =  68.7%       | 12/18 =  66.7%  |  7/22 =  31.8%       |  8/39 =  20.5%
both   |   66.7%                       | 106/150 =  70.7%       | 13/18 =  72.2%  |  8/22 =  36.4%       |  9/39 =  23.1%

False alarms on NO-BALL frames: model-detected only  vs  detected+interpolated
  old   detected-only: all 1/39 (2.6%), held-out 1/22 (4.5%)  | with interpolation: all 1/39, held-out 1/22
  own   detected-only: all 6/39 (15.4%), held-out 6/22 (27.3%)  | with interpolation: all 8/39, held-out 7/22
  both  detected-only: all 7/39 (17.9%), held-out 7/22 (31.8%)  | with interpolation: all 9/39, held-out 8/22

per clip tracked fraction  old -> own -> both
  clips_D1_bball_youth_dribble_01.ogv             18.4% ->  29.5% ->  35.3%
  clips_D1_mart570_dribble_crossover.mp4          77.2% ->  69.7% ->  76.6%
  clips_D1_mart570_dribble_high.mp4               13.1% ->  56.6% ->  56.6%
  clips_D1_mart570_dribble_low_left.mp4           44.5% ->  51.8% ->  45.5%
  clips_D1_mart570_dribble_low_right.mp4          83.0% ->  86.7% ->  86.7%
  clips_D1_mart570_dribble_protect.mp4            20.0% ->  54.5% ->  54.5%
  clips_E2_bball_youth_shot_05.ogv                 1.9% ->  35.2% ->  38.6%
  clips_E2_marianna_tolo_freethrow.ogv            38.1% ->  69.4% ->  73.1%
  clips_E2_plos_pone_s001_set_shot.ogv            15.5% ->  49.1% ->  53.4%
  clips_E3_plos_pone_s009_jump_shot.ogv           63.2% ->  91.7% ->  91.7%
  clips_E4_plos_pone_s003_layup_1leg.ogv          60.3% ->  91.4% ->  91.4%
  clips_E4_plos_pone_s006_layup_2leg.ogv          30.0% ->  54.0% ->  52.0%
  clips_E4_plos_pone_s008_layup_run.ogv           23.6% ->  64.2% ->  64.2%
  clips_G3_bball_youth_defense_footwork_06.ogv    50.0% ->   1.0% ->  50.0%
  plos_s001.ogv                                   15.5% ->  49.1% ->  53.4%
  plos_s002.ogv                                   38.3% ->  63.3% ->  63.3%
  plos_s003.ogv                                   60.3% ->  91.4% ->  91.4%
  plos_s004.ogv                                   47.5% ->  77.5% ->  77.5%
  plos_s005.ogv                                   52.6% ->  64.5% ->  80.3%
  plos_s006.ogv                                   30.0% ->  54.0% ->  52.0%
  plos_s007.ogv                                   44.6% ->  91.1% ->  91.1%
  plos_s008.ogv                                   23.6% ->  64.2% ->  64.2%
  plos_s009.ogv                                   63.2% ->  91.7% ->  91.7%
