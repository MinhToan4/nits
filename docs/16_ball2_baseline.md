variant | tracked frames (mean over clips) | LABELLED frames: hit-rate (all) | HELD-OUT hit-rate | false-alarm held-out | false-alarm all
old    |   41.2%                       |  72/150 =  48.0%       |  9/18 =  50.0%  |  1/22 =   4.5%       |  1/39 =   2.6%
own    |   65.1%                       | 103/150 =  68.7%       | 12/18 =  66.7%  |  9/22 =  40.9%       | 11/39 =  28.2%
both   |   69.1%                       | 109/150 =  72.7%       | 13/18 =  72.2%  | 10/22 =  45.5%       | 12/39 =  30.8%

False alarms on NO-BALL frames: model-detected only  vs  detected+interpolated
  old   detected-only: all 1/39 (2.6%), held-out 1/22 (4.5%)  | with interpolation: all 1/39, held-out 1/22
  own   detected-only: all 6/39 (15.4%), held-out 6/22 (27.3%)  | with interpolation: all 11/39, held-out 9/22
  both  detected-only: all 7/39 (17.9%), held-out 7/22 (31.8%)  | with interpolation: all 12/39, held-out 10/22

per clip tracked fraction  old -> own -> both
  clips_D1_bball_youth_dribble_01.ogv             19.8% ->  31.4% ->  38.6%
  clips_D1_mart570_dribble_crossover.mp4          77.9% ->  71.0% ->  76.6%
  clips_D1_mart570_dribble_high.mp4               15.9% ->  61.4% ->  61.4%
  clips_D1_mart570_dribble_low_left.mp4           45.5% ->  55.5% ->  52.7%
  clips_D1_mart570_dribble_low_right.mp4          83.0% ->  86.7% ->  86.7%
  clips_D1_mart570_dribble_protect.mp4            20.9% ->  66.4% ->  66.4%
  clips_E2_bball_youth_shot_05.ogv                 2.9% ->  40.0% ->  40.5%
  clips_E2_marianna_tolo_freethrow.ogv            42.5% ->  69.4% ->  73.9%
  clips_E2_plos_pone_s001_set_shot.ogv            16.4% ->  52.6% ->  56.9%
  clips_E3_plos_pone_s009_jump_shot.ogv           63.2% ->  91.7% ->  91.7%
  clips_E4_plos_pone_s003_layup_1leg.ogv          62.1% ->  91.4% ->  91.4%
  clips_E4_plos_pone_s006_layup_2leg.ogv          35.0% ->  56.0% ->  56.0%
  clips_E4_plos_pone_s008_layup_run.ogv           23.6% ->  67.0% ->  67.0%
  clips_G3_bball_youth_defense_footwork_06.ogv    52.5% ->   1.5% ->  52.5%
  plos_s001.ogv                                   16.4% ->  52.6% ->  56.9%
  plos_s002.ogv                                   39.2% ->  63.3% ->  63.3%
  plos_s003.ogv                                   62.1% ->  91.4% ->  91.4%
  plos_s004.ogv                                   48.8% ->  77.5% ->  77.5%
  plos_s005.ogv                                   53.9% ->  65.8% ->  81.6%
  plos_s006.ogv                                   35.0% ->  56.0% ->  56.0%
  plos_s007.ogv                                   44.6% ->  91.1% ->  91.1%
  plos_s008.ogv                                   23.6% ->  67.0% ->  67.0%
  plos_s009.ogv                                   63.2% ->  91.7% ->  91.7%
