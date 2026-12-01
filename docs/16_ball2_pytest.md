........................................................................ [  9%]
........................................................................ [ 19%]
..................ss.................................................... [ 29%]
........................................................................ [ 39%]
......................................
Real dribble/run-up sanity (not classification accuracy): [('s009', None, 'KHONG_DU_DU_LIEU', 0.2, ['ball_position', 'wrist_stiffness', 'ball_control', 'free_arm', 'elbow_pivot', 'trunk_lean', 'ball_side_lean', 'knee_flexion', 'head_pitch']), ('s009', (18, 65), 'KHONG_DU_DU_LIEU', 0.2, ['ball_position', 'wrist_stiffness', 'ball_control', 'free_arm', 'elbow_pivot', 'trunk_lean', 'ball_side_lean', 'knee_flexion', 'head_pitch']), ('s003', (10, 60), 'KHONG_DU_DU_LIEU', 0.25, ['flight_phase', 'knee_flexion', 'trunk_lean', 'arm_swing', 'head_pitch', 'shoulders', 'running_knees', 'relaxed_arm_swing', 'foot_surface']), ('s006', (0, 40), 'DUNG', 0.75, ['flight_phase', 'knee_flexion', 'trunk_lean', 'head_pitch', 'running_knees', 'relaxed_arm_swing', 'foot_surface']), ('s008', (5, 40), 'KHONG_DU_DU_LIEU', 0.0, ['trajectory', 'trunk_lean', 'running_knees', 'relaxed_arm_swing', 'foot_surface', 'running', 'head_pitch', 'shoulders', 'knee_flexion', 'arm_swing'])]
.................................. [ 49%]
...........
Nine-clip sanity check - NOT an accuracy claim
clip | action | verdict | errors | valid_frac | coverage | unchecked
s001 | E2 | DUNG | - | 0.994 | 0.667 | stance: No reliable profile direction: shoulder width 0.562 torso (requires <0.4), nose offset 0.016 torso (requires >0.18), consistency 0.800 (requires >=0.9); basket absent; kinetic_chain: Projected segment 6-8 too short: 0.15267 torso at frame 58 < 0.18 (foreshortening/pose ambiguity, not missing joints); early_forearm: Prerequisite unavailable: Projected segment 6-8 too short: 0.15267 torso at frame 58 < 0.18 (foreshortening/pose ambiguity, not missing joints); ball_set: Ball centre/hand contact absent: chest/waist-to-head path, grip and 5cm forehead distance cannot be measured; wrist_flexion_ball: COCO-17 has no hand/finger orientation: wrist flexion and finger roll unobserved; ball_release: No ball track: true release, trajectory, spin and secure hold unobserved; weight_transfer: No foot-contact or force data: weight on front foot and ground push unknown; gaze: COCO face points do not measure eye gaze or target fixation; ball_lift: Prerequisite unavailable: No identifiable supported preparation/event for this check
s002 | E9 | KHONG_DU_DU_LIEU | - | 0.974 | 0.000 | 
s003 | E4 | KHONG_DU_DU_LIEU | - | 0.953 | 0.000 | 
s004 | E_TIP_IN | KHONG_DU_DU_LIEU | - | 0.929 | 0.000 | 
s005 | E_DUNK | KHONG_DU_DU_LIEU | - | 0.959 | 0.000 | 
s006 | E4 | KHONG_DU_DU_LIEU | - | 0.976 | 0.000 | 
s007 | E9 | KHONG_DU_DU_LIEU | - | 0.976 | 0.000 | 
s008 | E4 | KHONG_DU_DU_LIEU | - | 0.992 | 0.000 | 
s009 | E3 | DUNG | - | 0.989 | 0.500 | prep_knees: Knee flexion in depth unobservable in frontal/oblique view or missing legs; kinetic_chain: Textbook E3 specifies simultaneous jump/arm motion, not rigid knee-hip-elbow peak ordering; force/ball timing unavailable; apex_timing: No ball track: true release relative to apex unknown; E3a is late only (496), never early; drift: No calibrated facing/basket axis: image-x drift cannot distinguish forward lunge, lateral travel or permitted fadeaway (503); ball_set: Ball centre/hand contact absent: chest/waist-to-head path, grip and 5cm forehead distance cannot be measured; wrist_flexion_ball: COCO-17 has no hand/finger orientation: wrist flexion and finger roll unobserved; ball_release: No ball track: true release, trajectory, spin and secure hold unobserved; foot_push: No foot-contact/force events: simultaneous two-foot takeoff and force unknown; guide_hand: No ball-hand contact: guide-hand departure relative to extension unknown; preparation_speed: No defender, fake or readiness context: cannot assign a preparation time limit; balance: 2D pose cannot establish dynamic balance in flight without depth/force context; takeoff_both: feet keypoints not supplied; ball_lift: Prerequisite unavailable: No identifiable supported preparation/event for this check; jump_apex: feet keypoints not supplied
............................................................. [ 59%]
........................................................................ [ 69%]
........................................................................ [ 79%]
........................................................................ [ 89%]
........................................................................ [ 99%]
.....                                                                    [100%]
723 passed, 2 skipped in 16.56s

Final rerun after adding the stdout regression test:
`D:\NITS\.venv\Scripts\python -m pytest -q -p no:cacheprovider`
**724 passed, 2 skipped in 14.60s**.
