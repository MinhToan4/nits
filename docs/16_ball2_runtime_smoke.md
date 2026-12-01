load C:\Users\toanm\.cache\rtmlib\hub\checkpoints\yolox_m_8xb8-300e_humanart-c2c7a14a.onnx with onnxruntime backend
load C:\Users\toanm\.cache\rtmlib\hub\checkpoints\rtmpose-m_simcc-body7_pt-body7-halpe26_700e-256x192-4d3e73dd_20230605.onnx with onnxruntime backend
{
  "action": "E3",
  "verdict": "DUNG",
  "errors": [],
  "metrics": {
    "torso_px": 118.29872383152646,
    "shooting_arm": "right",
    "release_frame": 95,
    "event_start_frame": 71,
    "preparation_frame": 80,
    "hip_apex_frame": 94,
    "jump_start_frame": 80,
    "jump_height_torso": 0.33085577549541245,
    "apex_lag_frames": 1,
    "wrist_event_apex_lag_s": 0.03336666666666667,
    "wrist_event_after_apex_tolerance": false,
    "hip_dx_torso": 0.06360709902896655,
    "foot_events": {
      "feet": {
        "left": {
          "contact_intervals": [],
          "toe_off": [],
          "heel_strike": [],
          "reliability": 0.0,
          "reason": "Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit"
        },
        "right": {
          "contact_intervals": [],
          "toe_off": [],
          "heel_strike": [],
          "reliability": 0.0,
          "reason": "Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit"
        }
      },
      "airborne": [],
      "hip_apex_frame": null,
      "primary_jump": null,
      "reliability": 0.0,
      "reason": "Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit",
      "floor": {
        "slope": -0.2948069977617077,
        "intercept_px": 1291.0087634879883,
        "residual_torso": 0.5547844719629801
      },
      "assumptions": [
        "Fixed camera and locally planar floor; smooth camera pan cannot be excluded from a single skeleton"
      ],
      "torso_px": 118.21855073821105
    },
    "ball_events": {
      "held_intervals": [
        {
          "start": 0,
          "end": 24,
          "hand": "left",
          "confidence": 0.6548121571540833,
          "contact_verified": false
        },
        {
          "start": 62,
          "end": 67,
          "hand": "left",
          "confidence": 0.7305321097373962,
          "contact_verified": false
        },
        {
          "start": 68,
          "end": 83,
          "hand": "left",
          "confidence": 0.773560643196106,
          "contact_verified": false
        },
        {
          "start": 84,
          "end": 89,
          "hand": "left",
          "confidence": 0.45177382230758667,
          "contact_verified": false
        },
        {
          "start": 0,
          "end": 31,
          "hand": "right",
          "confidence": 0.5780120491981506,
          "contact_verified": false
        },
        {
          "start": 35,
          "end": 51,
          "hand": "right",
          "confidence": 0.6808651089668274,
          "contact_verified": false
        },
        {
          "start": 61,
          "end": 83,
          "hand": "right",
          "confidence": 0.7305321097373962,
          "contact_verified": false
        },
        {
          "start": 86,
          "end": 90,
          "hand": "right",
          "confidence": 0.45177382230758667,
          "contact_verified": false
        }
      ],
      "releases": [],
      "release": {
        "status": "unknown",
        "frame": null,
        "reason": "Held proximity observed, but departure lacks contiguous same-track detections, sustained distance growth or shot ascent"
      },
      "apex": {
        "status": "unknown",
        "frame": null,
        "reason": "Release/flight not supported"
      },
      "hoop_crossing": {
        "status": "unknown",
        "frame": null,
        "reason": "No rim-opening box supplied"
      },
      "outcome": {
        "status": "unknown",
        "frame": null,
        "reason": "No rim-opening box supplied"
      },
      "entry_angle": {
        "status": "unknown",
        "frame": null,
        "reason": "No rim-opening box supplied"
      },
      "physical_make": {
        "status": "unknown",
        "frame": null,
        "reason": "2D ball centres cannot prove passage through a 3D rim"
      },
      "meta": {
        "thresholds": {
          "event_conf": {
            "value": 0.25,
            "unit": "detector score",
            "source": "heuristic - needs calibration"
          },
          "held_distance": {
            "value": 0.45,
            "unit": "torso lengths from wrist (NOT contact)",
            "source": "heuristic - needs calibration"
          },
          "held_seconds": {
            "value": 0.1,
            "unit": "seconds",
            "source": "heuristic - needs calibration"
          },
          "release_distance": {
            "value": 0.7,
            "unit": "torso lengths from wrist",
            "source": "heuristic - needs calibration"
          },
          "release_window": {
            "value": 0.1,
            "unit": "seconds sustained separation",
            "source": "heuristic - needs calibration"
          },
          "transition_window": {
            "value": 0.2,
            "unit": "seconds from held to detached",
            "source": "heuristic - needs calibration"
          },
          "release_growth": {
            "value": 0.15,
            "unit": "torso lengths over separation window",
            "source": "heuristic - needs calibration"
          },
          "distance_jitter": {
            "value": 0.025,
            "unit": "torso lengths per frame",
            "source": "heuristic - needs calibration"
          },
          "shot_ascent": {
            "value": 0.1,
            "unit": "torso lengths after departure",
            "source": "heuristic - needs calibration"
          },
          "apex_window": {
            "value": 0.1,
            "unit": "minimum seconds of observed flight each side of ball apex",
            "source": "heuristic - needs calibration"
          },
          "apex_prominence": {
            "value": 0.15,
            "unit": "torso lengths of ascent and descent",
            "source": "heuristic - needs calibration"
          },
          "rim_fit_seconds": {
            "value": 0.08,
            "unit": "seconds each side of crossing",
            "source": "heuristic - needs calibration"
          },
          "rim_residual": {
            "value": 0.1,
            "unit": "rim width",
            "source": "heuristic - needs calibration"
          },
          "rim_edge_margin": {
            "value": 0.1,
            "unit": "rim width",
            "source": "heuristic - needs calibration"
          }
        },
        "detected_fraction": 0.9022556390977443,
        "torso_px": 118.29872383152646,
        "contact_verified": false,
        "kind": "shot"
      }
    },
    "ball_detected_fraction": 0.9022556390977443
  },
  "quality": {
    "valid_frac": 0.9792127377266696,
    "checks": {
      "prep_knees": {
        "status": "unknown",
        "reason": "Knee flexion in depth unobservable in frontal/oblique view or missing legs",
        "textbook_lines": [
          487
        ],
        "tier": "P",
        "core": true
      },
      "stance_width": {
        "status": "pass",
        "value": 0.04907571503240926,
        "textbook_lines": [
          487
        ],
        "tier": "P",
        "core": true
      },
      "arm_raise": {
        "status": "pass",
        "value": 1.1383746896762639,
        "textbook_lines": [
          488
        ],
        "tier": "P",
        "core": true
      },
      "kinetic_chain": {
        "status": "unknown",
        "reason": "Textbook E3 specifies simultaneous jump/arm motion, not rigid knee-hip-elbow peak ordering; force/ball timing unavailable",
        "textbook_lines": [
          488,
          499
        ],
        "tier": "R",
        "core": true
      },
      "apex_timing": {
        "status": "unknown",
        "reason": "Upright fixed-camera evidence not supplied; image-y is not established vertical",
        "tier": "B",
        "textbook_lines": [
          488,
          493,
          496
        ],
        "core": true
      },
      "drift": {
        "status": "unknown",
        "reason": "No calibrated facing/basket axis: image-x drift cannot distinguish forward lunge, lateral travel or permitted fadeaway (503)",
        "textbook_lines": [
          494,
          503
        ],
        "tier": "R",
        "core": true
      },
      "ball_set": {
        "status": "unknown",
        "reason": "Ball track supplied; full criterion also needs grip, ball-hand support and forehead distance calibration; partial positions are not full compliance",
        "tier": "B",
        "textbook_lines": [
          487,
          488
        ],
        "core": true
      },
      "wrist_flexion_ball": {
        "status": "unknown",
        "reason": "COCO-17 has no hand/finger orientation: wrist flexion and finger roll unobserved",
        "textbook_lines": [
          488
        ],
        "tier": "H",
        "core": true
      },
      "ball_release": {
        "status": "unknown",
        "reason": "Ball-wrist departure may be measured; spin, secure hold and finger contact are still unmeasured",
        "tier": "B",
        "textbook_lines": [
          488,
          496
        ],
        "core": true
      },
      "foot_push": {
        "status": "unknown",
        "reason": "No foot-contact/force events: simultaneous two-foot takeoff and force unknown",
        "textbook_lines": [
          488
        ],
        "tier": "R",
        "core": true
      },
      "guide_hand": {
        "status": "unknown",
        "reason": "No ball-hand contact: guide-hand departure relative to extension unknown",
        "textbook_lines": [
          488
        ],
        "tier": "B",
        "core": true
      },
      "preparation_speed": {
        "status": "unknown",
        "reason": "No defender, fake or readiness context: cannot assign a preparation time limit",
        "textbook_lines": [
          492,
          504
        ],
        "tier": "R",
        "core": true
      },
      "balance": {
        "status": "unknown",
        "reason": "2D pose cannot establish dynamic balance in flight without depth/force context",
        "textbook_lines": [
          493
        ],
        "tier": "R",
        "core": true
      },
      "takeoff_both": {
        "status": "unknown",
        "reason": "Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit",
        "textbook_lines": [
          488
        ],
        "tier": "P",
        "core": true
      },
      "ball_lift": {
        "status": "unknown",
        "reason": "Upright fixed-camera evidence not supplied; image-y is not established vertical",
        "tier": "B",
        "textbook_lines": [
          487,
          488
        ],
        "core": true
      },
      "jump_apex": {
        "status": "unknown",
        "reason": "Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit",
        "textbook_lines": [
          488,
          493
        ],
        "tier": "P",
        "core": false
      }
    },
    "unknown": [
      "prep_knees",
      "kinetic_chain",
      "apex_timing",
      "drift",
      "ball_set",
      "wrist_flexion_ball",
      "ball_release",
      "foot_push",
      "guide_hand",
      "preparation_speed",
      "balance",
      "takeoff_both",
      "ball_lift",
      "jump_apex"
    ],
    "release_is_proxy": true,
    "interpolated_frac": 0.006191950464396285,
    "smooth_window_frames": 5,
    "arm_valid_frac": {
      "left": 0.9699248120300752,
      "right": 0.8646616541353384
    },
    "ball_event_cache_recomputed": true,
    "ball_identity_verified": false,
    "core_evaluated": 2,
    "core_total": 15,
    "evaluable_P": 2,
    "total_P": 4,
    "min_evaluable_P": 2,
    "coverage_threshold": 0.5,
    "coverage_P_threshold": 0.5,
    "quality_gate_passed": true,
    "quality_gate_reason": "",
    "verdict_scope": "Evaluated 2D proxies only; DUNG is not full certainty",
    "policy_thresholds": {
      "min_evaluable_P": {
        "value": 2,
        "unit": "checks",
        "source": "heuristic - needs calibration"
      },
      "coverage_P_threshold": {
        "value": 0.5,
        "unit": "fraction",
        "source": "heuristic - needs calibration"
      },
      "evidence_medium": {
        "value": 0.6,
        "unit": "fraction",
        "source": "heuristic - needs calibration"
      },
      "evidence_high": {
        "value": 0.85,
        "unit": "fraction",
        "source": "heuristic - needs calibration"
      }
    },
    "ball_runtime": {
      "available": true,
      "source": "own",
      "fps": 29.97002997002997,
      "n_frames": 133,
      "model": "D:\\NITS\\models\\ball\\own_best.onnx",
      "identity_verified": false,
      "thresholds": {
        "imgsz": {
          "value": 960,
          "unit": "px square ONNX input",
          "source": "heuristic - needs calibration"
        },
        "letterbox_value": {
          "value": 114,
          "unit": "uint8 channel value",
          "source": "heuristic - needs calibration"
        },
        "round_offset": {
          "value": 0.1,
          "unit": "px rounding offset for symmetric padding",
          "source": "heuristic - needs calibration"
        },
        "conf": {
          "value": 0.05,
          "unit": "detector score (cache producer cutoff)",
          "source": "heuristic - needs calibration"
        },
        "iou": {
          "value": 0.7,
          "unit": "NMS intersection over union (cache producer default)",
          "source": "heuristic - needs calibration"
        },
        "max_det": {
          "value": 10,
          "unit": "candidates per frame",
          "source": "heuristic - needs calibration"
        },
        "threads": {
          "value": 4,
          "unit": "CPU intra-op threads",
          "source": "heuristic - needs calibration"
        },
        "pixel_max": {
          "value": 255.0,
          "unit": "uint8 normalisation divisor",
          "source": "heuristic - needs calibration"
        },
        "equivalence_iou": {
          "value": 0.9,
          "unit": "IoU acceptance (requested verification criterion)",
          "source": "heuristic - needs calibration"
        },
        "equivalence_fraction": {
          "value": 0.9,
          "unit": "fraction of checked frames (requested verification criterion)",
          "source": "heuristic - needs calibration"
        }
      }
    }
  },
  "unchecked": [
    {
      "check": "prep_knees",
      "rule": "prep_knees",
      "tier": "P",
      "reason": "Knee flexion in depth unobservable in frontal/oblique view or missing legs",
      "textbook_lines": [
        487
      ]
    },
    {
      "check": "kinetic_chain",
      "rule": "kinetic_chain",
      "tier": "R",
      "reason": "Textbook E3 specifies simultaneous jump/arm motion, not rigid knee-hip-elbow peak ordering; force/ball timing unavailable",
      "textbook_lines": [
        488,
        499
      ]
    },
    {
      "check": "apex_timing",
      "rule": "apex_timing",
      "tier": "B",
      "reason": "Upright fixed-camera evidence not supplied; image-y is not established vertical",
      "textbook_lines": [
        488,
        493,
        496
      ]
    },
    {
      "check": "drift",
      "rule": "drift",
      "tier": "R",
      "reason": "No calibrated facing/basket axis: image-x drift cannot distinguish forward lunge, lateral travel or permitted fadeaway (503)",
      "textbook_lines": [
        494,
        503
      ]
    },
    {
      "check": "ball_set",
      "rule": "ball_set",
      "tier": "B",
      "reason": "Ball track supplied; full criterion also needs grip, ball-hand support and forehead distance calibration; partial positions are not full compliance",
      "textbook_lines": [
        487,
        488
      ]
    },
    {
      "check": "wrist_flexion_ball",
      "rule": "wrist_flexion_ball",
      "tier": "H",
      "reason": "COCO-17 has no hand/finger orientation: wrist flexion and finger roll unobserved",
      "textbook_lines": [
        488
      ]
    },
    {
      "check": "ball_release",
      "rule": "ball_release",
      "tier": "B",
      "reason": "Ball-wrist departure may be measured; spin, secure hold and finger contact are still unmeasured",
      "textbook_lines": [
        488,
        496
      ]
    },
    {
      "check": "foot_push",
      "rule": "foot_push",
      "tier": "R",
      "reason": "No foot-contact/force events: simultaneous two-foot takeoff and force unknown",
      "textbook_lines": [
        488
      ]
    },
    {
      "check": "guide_hand",
      "rule": "guide_hand",
      "tier": "B",
      "reason": "No ball-hand contact: guide-hand departure relative to extension unknown",
      "textbook_lines": [
        488
      ]
    },
    {
      "check": "preparation_speed",
      "rule": "preparation_speed",
      "tier": "R",
      "reason": "No defender, fake or readiness context: cannot assign a preparation time limit",
      "textbook_lines": [
        492,
        504
      ]
    },
    {
      "check": "balance",
      "rule": "balance",
      "tier": "R",
      "reason": "2D pose cannot establish dynamic balance in flight without depth/force context",
      "textbook_lines": [
        493
      ]
    },
    {
      "check": "takeoff_both",
      "rule": "takeoff_both",
      "tier": "P",
      "reason": "Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit",
      "textbook_lines": [
        488
      ]
    },
    {
      "check": "ball_lift",
      "rule": "ball_lift",
      "tier": "B",
      "reason": "Upright fixed-camera evidence not supplied; image-y is not established vertical",
      "textbook_lines": [
        487,
        488
      ]
    },
    {
      "check": "jump_apex",
      "rule": "jump_apex",
      "tier": "P",
      "reason": "Floor-line lower envelope unstable: camera motion, depth motion or poor feet fit",
      "textbook_lines": [
        488,
        493
      ]
    }
  ],
  "coverage": 0.5,
  "coverage_P": 0.5,
  "coverage_all": 0.13333333333333333,
  "evidence_level": "thap",
  "evidence_note_vi": "Chưa kiểm tra: bóng, bàn tay/ngón tay, bối cảnh hoặc thời điểm sự kiện; mức bằng chứng chỉ mô tả độ phủ của pose.",
  "message_vi": "ĐÚNG theo 2/4 tiêu chí đo được bằng khung xương đã đánh giá, chưa bảo đảm toàn bộ kỹ thuật; chưa kiểm tra: khung xương hoặc góc nhìn, bóng, bàn tay/ngón tay, bối cảnh hoặc thời điểm sự kiện."
}
