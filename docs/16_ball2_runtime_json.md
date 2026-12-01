{
  "action": "E3",
  "verdict": "KHONG_DU_DU_LIEU",
  "errors": [],
  "metrics": {
    "foot_events": {
      "feet": {
        "left": {
          "contact_intervals": [
            {
              "start": 0,
              "end": 10,
              "reliability": 0.7173263847827911
            }
          ],
          "toe_off": [],
          "heel_strike": [],
          "reliability": 1.0,
          "reason": null
        },
        "right": {
          "contact_intervals": [
            {
              "start": 0,
              "end": 10,
              "reliability": 0.8241847813129425
            }
          ],
          "toe_off": [],
          "heel_strike": [],
          "reliability": 1.0,
          "reason": null
        }
      },
      "airborne": [],
      "hip_apex_frame": null,
      "primary_jump": null,
      "reliability": 1.0,
      "reason": "No supported bilateral airborne interval; absence is not proof of no jump",
      "floor": {
        "slope": 0.09981686481919008,
        "intercept_px": 708.8212733869665,
        "residual_torso": 0.0767826086912029
      },
      "assumptions": [
        "Fixed camera and locally planar floor; smooth camera pan cannot be excluded from a single skeleton"
      ],
      "torso_px": 69.68686449354051
    },
    "ball_events": {
      "held_intervals": [
        {
          "start": 0,
          "end": 9,
          "hand": "left",
          "confidence": 0.8000129461288452,
          "contact_verified": false
        },
        {
          "start": 0,
          "end": 10,
          "hand": "right",
          "confidence": 0.7925810813903809,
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
        "detected_fraction": 1.0,
        "torso_px": 69.68894732752342,
        "contact_verified": false,
        "kind": "shot"
      }
    },
    "ball_detected_fraction": 1.0
  },
  "quality": {
    "valid_frac": 0.9411764705882353,
    "checks": {
      "prep_knees": {
        "status": "unknown",
        "reason": "Prerequisite unavailable: Clip too short",
        "textbook_lines": [
          487
        ],
        "tier": "P",
        "core": true
      },
      "stance_width": {
        "status": "unknown",
        "reason": "Prerequisite unavailable: Clip too short",
        "textbook_lines": [
          487
        ],
        "tier": "P",
        "core": true
      },
      "arm_raise": {
        "status": "unknown",
        "reason": "Prerequisite unavailable: Clip too short",
        "textbook_lines": [
          488
        ],
        "tier": "P",
        "core": true
      },
      "kinetic_chain": {
        "status": "unknown",
        "reason": "Prerequisite unavailable: Clip too short",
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
        "reason": "Prerequisite unavailable: Clip too short",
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
        "reason": "Prerequisite unavailable: Clip too short",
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
        "reason": "Prerequisite unavailable: Clip too short",
        "textbook_lines": [
          488
        ],
        "tier": "R",
        "core": true
      },
      "guide_hand": {
        "status": "unknown",
        "reason": "Prerequisite unavailable: Clip too short",
        "textbook_lines": [
          488
        ],
        "tier": "B",
        "core": true
      },
      "preparation_speed": {
        "status": "unknown",
        "reason": "Prerequisite unavailable: Clip too short",
        "textbook_lines": [
          492,
          504
        ],
        "tier": "R",
        "core": true
      },
      "balance": {
        "status": "unknown",
        "reason": "Prerequisite unavailable: Clip too short",
        "textbook_lines": [
          493
        ],
        "tier": "R",
        "core": true
      },
      "takeoff_both": {
        "status": "unknown",
        "reason": "No supported bilateral airborne interval; absence is not proof of no jump",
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
      "duration": {
        "status": "unknown",
        "reason": "Clip too short",
        "textbook_lines": [],
        "tier": "P",
        "core": false
      },
      "jump_apex": {
        "status": "unknown",
        "reason": "No supported bilateral airborne interval; absence is not proof of no jump",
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
      "stance_width",
      "arm_raise",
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
      "duration",
      "jump_apex"
    ],
    "release_is_proxy": true,
    "ball_event_cache_recomputed": true,
    "ball_identity_verified": false,
    "core_evaluated": 0,
    "core_total": 15,
    "evaluable_P": 0,
    "total_P": 4,
    "min_evaluable_P": 2,
    "coverage_threshold": 0.5,
    "coverage_P_threshold": 0.5,
    "quality_gate_passed": false,
    "quality_gate_reason": "Prerequisites unavailable: Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Prerequisite unavailable: Clip too short; Clip too short",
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
      "fps": 29.97,
      "n_frames": 10,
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
      "reason": "Prerequisite unavailable: Clip too short",
      "textbook_lines": [
        487
      ]
    },
    {
      "check": "stance_width",
      "rule": "stance_width",
      "tier": "P",
      "reason": "Prerequisite unavailable: Clip too short",
      "textbook_lines": [
        487
      ]
    },
    {
      "check": "arm_raise",
      "rule": "arm_raise",
      "tier": "P",
      "reason": "Prerequisite unavailable: Clip too short",
      "textbook_lines": [
        488
      ]
    },
    {
      "check": "kinetic_chain",
      "rule": "kinetic_chain",
      "tier": "R",
      "reason": "Prerequisite unavailable: Clip too short",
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
      "reason": "Prerequisite unavailable: Clip too short",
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
      "reason": "Prerequisite unavailable: Clip too short",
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
      "reason": "Prerequisite unavailable: Clip too short",
      "textbook_lines": [
        488
      ]
    },
    {
      "check": "guide_hand",
      "rule": "guide_hand",
      "tier": "B",
      "reason": "Prerequisite unavailable: Clip too short",
      "textbook_lines": [
        488
      ]
    },
    {
      "check": "preparation_speed",
      "rule": "preparation_speed",
      "tier": "R",
      "reason": "Prerequisite unavailable: Clip too short",
      "textbook_lines": [
        492,
        504
      ]
    },
    {
      "check": "balance",
      "rule": "balance",
      "tier": "R",
      "reason": "Prerequisite unavailable: Clip too short",
      "textbook_lines": [
        493
      ]
    },
    {
      "check": "takeoff_both",
      "rule": "takeoff_both",
      "tier": "P",
      "reason": "No supported bilateral airborne interval; absence is not proof of no jump",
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
      "check": "duration",
      "rule": "duration",
      "tier": "P",
      "reason": "Clip too short",
      "textbook_lines": []
    },
    {
      "check": "jump_apex",
      "rule": "jump_apex",
      "tier": "P",
      "reason": "No supported bilateral airborne interval; absence is not proof of no jump",
      "textbook_lines": [
        488,
        493
      ]
    }
  ],
  "coverage": 0.0,
  "coverage_P": 0.0,
  "coverage_all": 0.0,
  "evidence_level": "thap",
  "evidence_note_vi": "Chưa kiểm tra: bóng, bàn tay/ngón tay, bối cảnh hoặc thời điểm sự kiện; mức bằng chứng chỉ mô tả độ phủ của pose.",
  "message_vi": "CHƯA ĐỦ DỮ LIỆU với 0/4 tiêu chí đo được bằng khung xương đã đánh giá vì chất lượng hoặc sự kiện hành động chưa đủ tin cậy; chưa kiểm tra: khung xương hoặc góc nhìn, bóng, bàn tay/ngón tay, bối cảnh hoặc thời điểm sự kiện."
}
