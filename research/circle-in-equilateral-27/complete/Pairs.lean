import LeapsInBounds.Proofs.Packing27.Logic

/-! Part of the 27-disk proof. Prepared by OpenAI Codex. -/

/-! ## Rules -/

namespace K27

set_option maxRecDepth 4096
set_option maxHeartbeats 1500000

theorem p0_1 (m : Model) (li : 0 ∉ m.absent) (lj : 1 ∉ m.absent) :
    Good m.x (turn 36 73) ∧ (Good m.x (dom 72 73) ∨ Good m.x (dom 37 36)) :=
  m.uprightPair 0 1 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p0_6 (m : Model) (li : 0 ∉ m.absent) (lj : 6 ∉ m.absent) :
    Good m.x (turn 0 78) ∧ (Good m.x (dom 72 78) ∨ Good m.x (dom 6 0)) :=
  m.uprightPair 0 6 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p0_21 (m : Model) (li : 0 ∉ m.absent) (lj : 21 ∉ m.absent) :
    Good m.x (edge 72 93) ∧ (Good m.x (cut 72 93 0 21) ∨ Good m.x (cut 72 93 36 57)) :=
  m.edgePair 0 21 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q0_21 (m : Model) (li : 0 ∉ m.absent) (lj : 21 ∉ m.absent) :
    Good m.x (edge 72 93) ∧ (Good m.x (sharp 72 93 0 21) ∨ Good m.x (sharp 72 93 36 57)) :=
  m.sharpPair 0 21 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p1_2 (m : Model) (li : 1 ∉ m.absent) (lj : 2 ∉ m.absent) :
    Good m.x (turn 37 74) ∧ (Good m.x (dom 73 74) ∨ Good m.x (dom 38 37)) :=
  m.uprightPair 1 2 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p1_6 (m : Model) (li : 1 ∉ m.absent) (lj : 6 ∉ m.absent) :
    Good m.x (turn 1 42) ∧ (Good m.x (dom 37 42) ∨ Good m.x (dom 6 1)) :=
  m.uprightPair 1 6 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p1_7 (m : Model) (li : 1 ∉ m.absent) (lj : 7 ∉ m.absent) :
    Good m.x (turn 1 79) ∧ (Good m.x (dom 73 79) ∨ Good m.x (dom 7 1)) :=
  m.uprightPair 1 7 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p1_21 (m : Model) (li : 1 ∉ m.absent) (lj : 21 ∉ m.absent) :
    Good m.x (edge 37 57) ∧ (Good m.x (cut 37 57 1 21) ∨ Good m.x (cut 37 57 73 93)) :=
  m.edgePair 1 21 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q1_21 (m : Model) (li : 1 ∉ m.absent) (lj : 21 ∉ m.absent) :
    Good m.x (edge 37 57) ∧ (Good m.x (sharp 37 57 1 21) ∨ Good m.x (sharp 37 57 73 93)) :=
  m.sharpPair 1 21 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p1_22 (m : Model) (li : 1 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (edge 73 94) ∧ (Good m.x (cut 73 94 1 22) ∨ Good m.x (cut 73 94 37 58)) :=
  m.edgePair 1 22 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q1_22 (m : Model) (li : 1 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (edge 73 94) ∧ (Good m.x (sharp 73 94 1 22) ∨ Good m.x (sharp 73 94 37 58)) :=
  m.sharpPair 1 22 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p1_26 (m : Model) (li : 1 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (turn 1 26) :=
  m.vertexPair 1 26 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p2_3 (m : Model) (li : 2 ∉ m.absent) (lj : 3 ∉ m.absent) :
    Good m.x (turn 38 75) ∧ (Good m.x (dom 74 75) ∨ Good m.x (dom 39 38)) :=
  m.uprightPair 2 3 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p2_7 (m : Model) (li : 2 ∉ m.absent) (lj : 7 ∉ m.absent) :
    Good m.x (turn 2 43) ∧ (Good m.x (dom 38 43) ∨ Good m.x (dom 7 2)) :=
  m.uprightPair 2 7 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p2_8 (m : Model) (li : 2 ∉ m.absent) (lj : 8 ∉ m.absent) :
    Good m.x (turn 2 80) ∧ (Good m.x (dom 74 80) ∨ Good m.x (dom 8 2)) :=
  m.uprightPair 2 8 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p2_22 (m : Model) (li : 2 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (edge 38 58) ∧ (Good m.x (cut 38 58 2 22) ∨ Good m.x (cut 38 58 74 94)) :=
  m.edgePair 2 22 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q2_22 (m : Model) (li : 2 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (edge 38 58) ∧ (Good m.x (sharp 38 58 2 22) ∨ Good m.x (sharp 38 58 74 94)) :=
  m.sharpPair 2 22 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p2_23 (m : Model) (li : 2 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (edge 74 95) ∧ (Good m.x (cut 74 95 2 23) ∨ Good m.x (cut 74 95 38 59)) :=
  m.edgePair 2 23 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q2_23 (m : Model) (li : 2 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (edge 74 95) ∧ (Good m.x (sharp 74 95 2 23) ∨ Good m.x (sharp 74 95 38 59)) :=
  m.sharpPair 2 23 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p2_27 (m : Model) (li : 2 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (turn 2 27) :=
  m.vertexPair 2 27 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p3_4 (m : Model) (li : 3 ∉ m.absent) (lj : 4 ∉ m.absent) :
    Good m.x (turn 39 76) ∧ (Good m.x (dom 75 76) ∨ Good m.x (dom 40 39)) :=
  m.uprightPair 3 4 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p3_8 (m : Model) (li : 3 ∉ m.absent) (lj : 8 ∉ m.absent) :
    Good m.x (turn 3 44) ∧ (Good m.x (dom 39 44) ∨ Good m.x (dom 8 3)) :=
  m.uprightPair 3 8 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p3_9 (m : Model) (li : 3 ∉ m.absent) (lj : 9 ∉ m.absent) :
    Good m.x (turn 3 81) ∧ (Good m.x (dom 75 81) ∨ Good m.x (dom 9 3)) :=
  m.uprightPair 3 9 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p3_23 (m : Model) (li : 3 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (edge 39 59) ∧ (Good m.x (cut 39 59 3 23) ∨ Good m.x (cut 39 59 75 95)) :=
  m.edgePair 3 23 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q3_23 (m : Model) (li : 3 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (edge 39 59) ∧ (Good m.x (sharp 39 59 3 23) ∨ Good m.x (sharp 39 59 75 95)) :=
  m.sharpPair 3 23 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p3_24 (m : Model) (li : 3 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (edge 75 96) ∧ (Good m.x (cut 75 96 3 24) ∨ Good m.x (cut 75 96 39 60)) :=
  m.edgePair 3 24 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q3_24 (m : Model) (li : 3 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (edge 75 96) ∧ (Good m.x (sharp 75 96 3 24) ∨ Good m.x (sharp 75 96 39 60)) :=
  m.sharpPair 3 24 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p3_28 (m : Model) (li : 3 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (turn 3 28) :=
  m.vertexPair 3 28 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p4_5 (m : Model) (li : 4 ∉ m.absent) (lj : 5 ∉ m.absent) :
    Good m.x (turn 40 77) ∧ (Good m.x (dom 76 77) ∨ Good m.x (dom 41 40)) :=
  m.uprightPair 4 5 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p4_9 (m : Model) (li : 4 ∉ m.absent) (lj : 9 ∉ m.absent) :
    Good m.x (turn 4 45) ∧ (Good m.x (dom 40 45) ∨ Good m.x (dom 9 4)) :=
  m.uprightPair 4 9 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p4_10 (m : Model) (li : 4 ∉ m.absent) (lj : 10 ∉ m.absent) :
    Good m.x (turn 4 82) ∧ (Good m.x (dom 76 82) ∨ Good m.x (dom 10 4)) :=
  m.uprightPair 4 10 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p4_24 (m : Model) (li : 4 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (edge 40 60) ∧ (Good m.x (cut 40 60 4 24) ∨ Good m.x (cut 40 60 76 96)) :=
  m.edgePair 4 24 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q4_24 (m : Model) (li : 4 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (edge 40 60) ∧ (Good m.x (sharp 40 60 4 24) ∨ Good m.x (sharp 40 60 76 96)) :=
  m.sharpPair 4 24 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p4_25 (m : Model) (li : 4 ∉ m.absent) (lj : 25 ∉ m.absent) :
    Good m.x (edge 76 97) ∧ (Good m.x (cut 76 97 4 25) ∨ Good m.x (cut 76 97 40 61)) :=
  m.edgePair 4 25 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q4_25 (m : Model) (li : 4 ∉ m.absent) (lj : 25 ∉ m.absent) :
    Good m.x (edge 76 97) ∧ (Good m.x (sharp 76 97 4 25) ∨ Good m.x (sharp 76 97 40 61)) :=
  m.sharpPair 4 25 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p4_29 (m : Model) (li : 4 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (turn 4 29) :=
  m.vertexPair 4 29 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p5_10 (m : Model) (li : 5 ∉ m.absent) (lj : 10 ∉ m.absent) :
    Good m.x (turn 5 46) ∧ (Good m.x (dom 41 46) ∨ Good m.x (dom 10 5)) :=
  m.uprightPair 5 10 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p5_25 (m : Model) (li : 5 ∉ m.absent) (lj : 25 ∉ m.absent) :
    Good m.x (edge 41 61) ∧ (Good m.x (cut 41 61 5 25) ∨ Good m.x (cut 41 61 77 97)) :=
  m.edgePair 5 25 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q5_25 (m : Model) (li : 5 ∉ m.absent) (lj : 25 ∉ m.absent) :
    Good m.x (edge 41 61) ∧ (Good m.x (sharp 41 61 5 25) ∨ Good m.x (sharp 41 61 77 97)) :=
  m.sharpPair 5 25 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p6_7 (m : Model) (li : 6 ∉ m.absent) (lj : 7 ∉ m.absent) :
    Good m.x (turn 42 79) ∧ (Good m.x (dom 78 79) ∨ Good m.x (dom 43 42)) :=
  m.uprightPair 6 7 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p6_11 (m : Model) (li : 6 ∉ m.absent) (lj : 11 ∉ m.absent) :
    Good m.x (turn 6 83) ∧ (Good m.x (dom 78 83) ∨ Good m.x (dom 11 6)) :=
  m.uprightPair 6 11 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p6_21 (m : Model) (li : 6 ∉ m.absent) (lj : 21 ∉ m.absent) :
    Good m.x (edge 6 21) ∧ (Good m.x (cut 6 21 42 57) ∨ Good m.x (cut 6 21 78 93)) :=
  m.edgePair 6 21 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q6_21 (m : Model) (li : 6 ∉ m.absent) (lj : 21 ∉ m.absent) :
    Good m.x (edge 6 21) ∧ (Good m.x (sharp 6 21 42 57) ∨ Good m.x (sharp 6 21 78 93)) :=
  m.sharpPair 6 21 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p6_22 (m : Model) (li : 6 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (turn 42 58) :=
  m.vertexPair 6 22 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p6_26 (m : Model) (li : 6 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (edge 78 98) ∧ (Good m.x (cut 78 98 6 26) ∨ Good m.x (cut 78 98 42 62)) :=
  m.edgePair 6 26 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q6_26 (m : Model) (li : 6 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (edge 78 98) ∧ (Good m.x (sharp 78 98 6 26) ∨ Good m.x (sharp 78 98 42 62)) :=
  m.sharpPair 6 26 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p7_8 (m : Model) (li : 7 ∉ m.absent) (lj : 8 ∉ m.absent) :
    Good m.x (turn 43 80) ∧ (Good m.x (dom 79 80) ∨ Good m.x (dom 44 43)) :=
  m.uprightPair 7 8 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p7_11 (m : Model) (li : 7 ∉ m.absent) (lj : 11 ∉ m.absent) :
    Good m.x (turn 7 47) ∧ (Good m.x (dom 43 47) ∨ Good m.x (dom 11 7)) :=
  m.uprightPair 7 11 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p7_12 (m : Model) (li : 7 ∉ m.absent) (lj : 12 ∉ m.absent) :
    Good m.x (turn 7 84) ∧ (Good m.x (dom 79 84) ∨ Good m.x (dom 12 7)) :=
  m.uprightPair 7 12 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p7_21 (m : Model) (li : 7 ∉ m.absent) (lj : 21 ∉ m.absent) :
    Good m.x (turn 79 93) :=
  m.vertexPair 7 21 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p7_22 (m : Model) (li : 7 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (edge 7 22) ∧ (Good m.x (cut 7 22 43 58) ∨ Good m.x (cut 7 22 79 94)) :=
  m.edgePair 7 22 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q7_22 (m : Model) (li : 7 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (edge 7 22) ∧ (Good m.x (sharp 7 22 43 58) ∨ Good m.x (sharp 7 22 79 94)) :=
  m.sharpPair 7 22 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p7_23 (m : Model) (li : 7 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (turn 43 59) :=
  m.vertexPair 7 23 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p7_26 (m : Model) (li : 7 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (edge 43 62) ∧ (Good m.x (cut 43 62 7 26) ∨ Good m.x (cut 43 62 79 98)) :=
  m.edgePair 7 26 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q7_26 (m : Model) (li : 7 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (edge 43 62) ∧ (Good m.x (sharp 43 62 7 26) ∨ Good m.x (sharp 43 62 79 98)) :=
  m.sharpPair 7 26 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p7_27 (m : Model) (li : 7 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (edge 79 99) ∧ (Good m.x (cut 79 99 7 27) ∨ Good m.x (cut 79 99 43 63)) :=
  m.edgePair 7 27 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q7_27 (m : Model) (li : 7 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (edge 79 99) ∧ (Good m.x (sharp 79 99 7 27) ∨ Good m.x (sharp 79 99 43 63)) :=
  m.sharpPair 7 27 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p7_30 (m : Model) (li : 7 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (turn 7 30) :=
  m.vertexPair 7 30 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p8_9 (m : Model) (li : 8 ∉ m.absent) (lj : 9 ∉ m.absent) :
    Good m.x (turn 44 81) ∧ (Good m.x (dom 80 81) ∨ Good m.x (dom 45 44)) :=
  m.uprightPair 8 9 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p8_12 (m : Model) (li : 8 ∉ m.absent) (lj : 12 ∉ m.absent) :
    Good m.x (turn 8 48) ∧ (Good m.x (dom 44 48) ∨ Good m.x (dom 12 8)) :=
  m.uprightPair 8 12 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p8_13 (m : Model) (li : 8 ∉ m.absent) (lj : 13 ∉ m.absent) :
    Good m.x (turn 8 85) ∧ (Good m.x (dom 80 85) ∨ Good m.x (dom 13 8)) :=
  m.uprightPair 8 13 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p8_22 (m : Model) (li : 8 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (turn 80 94) :=
  m.vertexPair 8 22 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p8_23 (m : Model) (li : 8 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (edge 8 23) ∧ (Good m.x (cut 8 23 44 59) ∨ Good m.x (cut 8 23 80 95)) :=
  m.edgePair 8 23 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q8_23 (m : Model) (li : 8 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (edge 8 23) ∧ (Good m.x (sharp 8 23 44 59) ∨ Good m.x (sharp 8 23 80 95)) :=
  m.sharpPair 8 23 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p8_24 (m : Model) (li : 8 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (turn 44 60) :=
  m.vertexPair 8 24 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p8_27 (m : Model) (li : 8 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (edge 44 63) ∧ (Good m.x (cut 44 63 8 27) ∨ Good m.x (cut 44 63 80 99)) :=
  m.edgePair 8 27 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q8_27 (m : Model) (li : 8 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (edge 44 63) ∧ (Good m.x (sharp 44 63 8 27) ∨ Good m.x (sharp 44 63 80 99)) :=
  m.sharpPair 8 27 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p8_28 (m : Model) (li : 8 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (edge 80 100) ∧ (Good m.x (cut 80 100 8 28) ∨ Good m.x (cut 80 100 44 64)) :=
  m.edgePair 8 28 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q8_28 (m : Model) (li : 8 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (edge 80 100) ∧ (Good m.x (sharp 80 100 8 28) ∨ Good m.x (sharp 80 100 44 64)) :=
  m.sharpPair 8 28 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p8_31 (m : Model) (li : 8 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (turn 8 31) :=
  m.vertexPair 8 31 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p9_10 (m : Model) (li : 9 ∉ m.absent) (lj : 10 ∉ m.absent) :
    Good m.x (turn 45 82) ∧ (Good m.x (dom 81 82) ∨ Good m.x (dom 46 45)) :=
  m.uprightPair 9 10 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p9_13 (m : Model) (li : 9 ∉ m.absent) (lj : 13 ∉ m.absent) :
    Good m.x (turn 9 49) ∧ (Good m.x (dom 45 49) ∨ Good m.x (dom 13 9)) :=
  m.uprightPair 9 13 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p9_14 (m : Model) (li : 9 ∉ m.absent) (lj : 14 ∉ m.absent) :
    Good m.x (turn 9 86) ∧ (Good m.x (dom 81 86) ∨ Good m.x (dom 14 9)) :=
  m.uprightPair 9 14 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p9_23 (m : Model) (li : 9 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (turn 81 95) :=
  m.vertexPair 9 23 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p9_24 (m : Model) (li : 9 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (edge 9 24) ∧ (Good m.x (cut 9 24 45 60) ∨ Good m.x (cut 9 24 81 96)) :=
  m.edgePair 9 24 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q9_24 (m : Model) (li : 9 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (edge 9 24) ∧ (Good m.x (sharp 9 24 45 60) ∨ Good m.x (sharp 9 24 81 96)) :=
  m.sharpPair 9 24 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p9_25 (m : Model) (li : 9 ∉ m.absent) (lj : 25 ∉ m.absent) :
    Good m.x (turn 45 61) :=
  m.vertexPair 9 25 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p9_28 (m : Model) (li : 9 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (edge 45 64) ∧ (Good m.x (cut 45 64 9 28) ∨ Good m.x (cut 45 64 81 100)) :=
  m.edgePair 9 28 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q9_28 (m : Model) (li : 9 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (edge 45 64) ∧ (Good m.x (sharp 45 64 9 28) ∨ Good m.x (sharp 45 64 81 100)) :=
  m.sharpPair 9 28 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p9_29 (m : Model) (li : 9 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (edge 81 101) ∧ (Good m.x (cut 81 101 9 29) ∨ Good m.x (cut 81 101 45 65)) :=
  m.edgePair 9 29 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q9_29 (m : Model) (li : 9 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (edge 81 101) ∧ (Good m.x (sharp 81 101 9 29) ∨ Good m.x (sharp 81 101 45 65)) :=
  m.sharpPair 9 29 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p9_32 (m : Model) (li : 9 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (turn 9 32) :=
  m.vertexPair 9 32 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p10_14 (m : Model) (li : 10 ∉ m.absent) (lj : 14 ∉ m.absent) :
    Good m.x (turn 10 50) ∧ (Good m.x (dom 46 50) ∨ Good m.x (dom 14 10)) :=
  m.uprightPair 10 14 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p10_24 (m : Model) (li : 10 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (turn 82 96) :=
  m.vertexPair 10 24 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p10_25 (m : Model) (li : 10 ∉ m.absent) (lj : 25 ∉ m.absent) :
    Good m.x (edge 10 25) ∧ (Good m.x (cut 10 25 46 61) ∨ Good m.x (cut 10 25 82 97)) :=
  m.edgePair 10 25 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q10_25 (m : Model) (li : 10 ∉ m.absent) (lj : 25 ∉ m.absent) :
    Good m.x (edge 10 25) ∧ (Good m.x (sharp 10 25 46 61) ∨ Good m.x (sharp 10 25 82 97)) :=
  m.sharpPair 10 25 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p10_29 (m : Model) (li : 10 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (edge 46 65) ∧ (Good m.x (cut 46 65 10 29) ∨ Good m.x (cut 46 65 82 101)) :=
  m.edgePair 10 29 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q10_29 (m : Model) (li : 10 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (edge 46 65) ∧ (Good m.x (sharp 46 65 10 29) ∨ Good m.x (sharp 46 65 82 101)) :=
  m.sharpPair 10 29 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p11_12 (m : Model) (li : 11 ∉ m.absent) (lj : 12 ∉ m.absent) :
    Good m.x (turn 47 84) ∧ (Good m.x (dom 83 84) ∨ Good m.x (dom 48 47)) :=
  m.uprightPair 11 12 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p11_15 (m : Model) (li : 11 ∉ m.absent) (lj : 15 ∉ m.absent) :
    Good m.x (turn 11 87) ∧ (Good m.x (dom 83 87) ∨ Good m.x (dom 15 11)) :=
  m.uprightPair 11 15 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p11_26 (m : Model) (li : 11 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (edge 11 26) ∧ (Good m.x (cut 11 26 47 62) ∨ Good m.x (cut 11 26 83 98)) :=
  m.edgePair 11 26 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q11_26 (m : Model) (li : 11 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (edge 11 26) ∧ (Good m.x (sharp 11 26 47 62) ∨ Good m.x (sharp 11 26 83 98)) :=
  m.sharpPair 11 26 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p11_27 (m : Model) (li : 11 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (turn 47 63) :=
  m.vertexPair 11 27 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p11_30 (m : Model) (li : 11 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (edge 83 102) ∧ (Good m.x (cut 83 102 11 30) ∨ Good m.x (cut 83 102 47 66)) :=
  m.edgePair 11 30 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q11_30 (m : Model) (li : 11 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (edge 83 102) ∧ (Good m.x (sharp 83 102 11 30) ∨ Good m.x (sharp 83 102 47 66)) :=
  m.sharpPair 11 30 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p12_13 (m : Model) (li : 12 ∉ m.absent) (lj : 13 ∉ m.absent) :
    Good m.x (turn 48 85) ∧ (Good m.x (dom 84 85) ∨ Good m.x (dom 49 48)) :=
  m.uprightPair 12 13 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p12_15 (m : Model) (li : 12 ∉ m.absent) (lj : 15 ∉ m.absent) :
    Good m.x (turn 12 51) ∧ (Good m.x (dom 48 51) ∨ Good m.x (dom 15 12)) :=
  m.uprightPair 12 15 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p12_16 (m : Model) (li : 12 ∉ m.absent) (lj : 16 ∉ m.absent) :
    Good m.x (turn 12 88) ∧ (Good m.x (dom 84 88) ∨ Good m.x (dom 16 12)) :=
  m.uprightPair 12 16 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p12_26 (m : Model) (li : 12 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (turn 84 98) :=
  m.vertexPair 12 26 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p12_27 (m : Model) (li : 12 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (edge 12 27) ∧ (Good m.x (cut 12 27 48 63) ∨ Good m.x (cut 12 27 84 99)) :=
  m.edgePair 12 27 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q12_27 (m : Model) (li : 12 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (edge 12 27) ∧ (Good m.x (sharp 12 27 48 63) ∨ Good m.x (sharp 12 27 84 99)) :=
  m.sharpPair 12 27 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p12_28 (m : Model) (li : 12 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (turn 48 64) :=
  m.vertexPair 12 28 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p12_30 (m : Model) (li : 12 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (edge 48 66) ∧ (Good m.x (cut 48 66 12 30) ∨ Good m.x (cut 48 66 84 102)) :=
  m.edgePair 12 30 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q12_30 (m : Model) (li : 12 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (edge 48 66) ∧ (Good m.x (sharp 48 66 12 30) ∨ Good m.x (sharp 48 66 84 102)) :=
  m.sharpPair 12 30 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p12_31 (m : Model) (li : 12 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (edge 84 103) ∧ (Good m.x (cut 84 103 12 31) ∨ Good m.x (cut 84 103 48 67)) :=
  m.edgePair 12 31 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q12_31 (m : Model) (li : 12 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (edge 84 103) ∧ (Good m.x (sharp 84 103 12 31) ∨ Good m.x (sharp 84 103 48 67)) :=
  m.sharpPair 12 31 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p12_33 (m : Model) (li : 12 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (turn 12 33) :=
  m.vertexPair 12 33 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p13_14 (m : Model) (li : 13 ∉ m.absent) (lj : 14 ∉ m.absent) :
    Good m.x (turn 49 86) ∧ (Good m.x (dom 85 86) ∨ Good m.x (dom 50 49)) :=
  m.uprightPair 13 14 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p13_16 (m : Model) (li : 13 ∉ m.absent) (lj : 16 ∉ m.absent) :
    Good m.x (turn 13 52) ∧ (Good m.x (dom 49 52) ∨ Good m.x (dom 16 13)) :=
  m.uprightPair 13 16 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p13_17 (m : Model) (li : 13 ∉ m.absent) (lj : 17 ∉ m.absent) :
    Good m.x (turn 13 89) ∧ (Good m.x (dom 85 89) ∨ Good m.x (dom 17 13)) :=
  m.uprightPair 13 17 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p13_27 (m : Model) (li : 13 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (turn 85 99) :=
  m.vertexPair 13 27 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p13_28 (m : Model) (li : 13 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (edge 13 28) ∧ (Good m.x (cut 13 28 49 64) ∨ Good m.x (cut 13 28 85 100)) :=
  m.edgePair 13 28 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q13_28 (m : Model) (li : 13 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (edge 13 28) ∧ (Good m.x (sharp 13 28 49 64) ∨ Good m.x (sharp 13 28 85 100)) :=
  m.sharpPair 13 28 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p13_29 (m : Model) (li : 13 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (turn 49 65) :=
  m.vertexPair 13 29 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p13_31 (m : Model) (li : 13 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (edge 49 67) ∧ (Good m.x (cut 49 67 13 31) ∨ Good m.x (cut 49 67 85 103)) :=
  m.edgePair 13 31 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q13_31 (m : Model) (li : 13 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (edge 49 67) ∧ (Good m.x (sharp 49 67 13 31) ∨ Good m.x (sharp 49 67 85 103)) :=
  m.sharpPair 13 31 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p13_32 (m : Model) (li : 13 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (edge 85 104) ∧ (Good m.x (cut 85 104 13 32) ∨ Good m.x (cut 85 104 49 68)) :=
  m.edgePair 13 32 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q13_32 (m : Model) (li : 13 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (edge 85 104) ∧ (Good m.x (sharp 85 104 13 32) ∨ Good m.x (sharp 85 104 49 68)) :=
  m.sharpPair 13 32 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p13_34 (m : Model) (li : 13 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (turn 13 34) :=
  m.vertexPair 13 34 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p14_17 (m : Model) (li : 14 ∉ m.absent) (lj : 17 ∉ m.absent) :
    Good m.x (turn 14 53) ∧ (Good m.x (dom 50 53) ∨ Good m.x (dom 17 14)) :=
  m.uprightPair 14 17 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p14_28 (m : Model) (li : 14 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (turn 86 100) :=
  m.vertexPair 14 28 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p14_29 (m : Model) (li : 14 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (edge 14 29) ∧ (Good m.x (cut 14 29 50 65) ∨ Good m.x (cut 14 29 86 101)) :=
  m.edgePair 14 29 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q14_29 (m : Model) (li : 14 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (edge 14 29) ∧ (Good m.x (sharp 14 29 50 65) ∨ Good m.x (sharp 14 29 86 101)) :=
  m.sharpPair 14 29 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p14_32 (m : Model) (li : 14 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (edge 50 68) ∧ (Good m.x (cut 50 68 14 32) ∨ Good m.x (cut 50 68 86 104)) :=
  m.edgePair 14 32 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q14_32 (m : Model) (li : 14 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (edge 50 68) ∧ (Good m.x (sharp 50 68 14 32) ∨ Good m.x (sharp 50 68 86 104)) :=
  m.sharpPair 14 32 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p15_16 (m : Model) (li : 15 ∉ m.absent) (lj : 16 ∉ m.absent) :
    Good m.x (turn 51 88) ∧ (Good m.x (dom 87 88) ∨ Good m.x (dom 52 51)) :=
  m.uprightPair 15 16 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p15_18 (m : Model) (li : 15 ∉ m.absent) (lj : 18 ∉ m.absent) :
    Good m.x (turn 15 90) ∧ (Good m.x (dom 87 90) ∨ Good m.x (dom 18 15)) :=
  m.uprightPair 15 18 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p15_30 (m : Model) (li : 15 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (edge 15 30) ∧ (Good m.x (cut 15 30 51 66) ∨ Good m.x (cut 15 30 87 102)) :=
  m.edgePair 15 30 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q15_30 (m : Model) (li : 15 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (edge 15 30) ∧ (Good m.x (sharp 15 30 51 66) ∨ Good m.x (sharp 15 30 87 102)) :=
  m.sharpPair 15 30 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p15_31 (m : Model) (li : 15 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (turn 51 67) :=
  m.vertexPair 15 31 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p15_33 (m : Model) (li : 15 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (edge 87 105) ∧ (Good m.x (cut 87 105 15 33) ∨ Good m.x (cut 87 105 51 69)) :=
  m.edgePair 15 33 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q15_33 (m : Model) (li : 15 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (edge 87 105) ∧ (Good m.x (sharp 87 105 15 33) ∨ Good m.x (sharp 87 105 51 69)) :=
  m.sharpPair 15 33 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p16_17 (m : Model) (li : 16 ∉ m.absent) (lj : 17 ∉ m.absent) :
    Good m.x (turn 52 89) ∧ (Good m.x (dom 88 89) ∨ Good m.x (dom 53 52)) :=
  m.uprightPair 16 17 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p16_18 (m : Model) (li : 16 ∉ m.absent) (lj : 18 ∉ m.absent) :
    Good m.x (turn 16 54) ∧ (Good m.x (dom 52 54) ∨ Good m.x (dom 18 16)) :=
  m.uprightPair 16 18 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p16_19 (m : Model) (li : 16 ∉ m.absent) (lj : 19 ∉ m.absent) :
    Good m.x (turn 16 91) ∧ (Good m.x (dom 88 91) ∨ Good m.x (dom 19 16)) :=
  m.uprightPair 16 19 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p16_30 (m : Model) (li : 16 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (turn 88 102) :=
  m.vertexPair 16 30 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p16_31 (m : Model) (li : 16 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (edge 16 31) ∧ (Good m.x (cut 16 31 52 67) ∨ Good m.x (cut 16 31 88 103)) :=
  m.edgePair 16 31 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q16_31 (m : Model) (li : 16 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (edge 16 31) ∧ (Good m.x (sharp 16 31 52 67) ∨ Good m.x (sharp 16 31 88 103)) :=
  m.sharpPair 16 31 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p16_32 (m : Model) (li : 16 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (turn 52 68) :=
  m.vertexPair 16 32 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p16_33 (m : Model) (li : 16 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (edge 52 69) ∧ (Good m.x (cut 52 69 16 33) ∨ Good m.x (cut 52 69 88 105)) :=
  m.edgePair 16 33 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q16_33 (m : Model) (li : 16 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (edge 52 69) ∧ (Good m.x (sharp 52 69 16 33) ∨ Good m.x (sharp 52 69 88 105)) :=
  m.sharpPair 16 33 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p16_34 (m : Model) (li : 16 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (edge 88 106) ∧ (Good m.x (cut 88 106 16 34) ∨ Good m.x (cut 88 106 52 70)) :=
  m.edgePair 16 34 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q16_34 (m : Model) (li : 16 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (edge 88 106) ∧ (Good m.x (sharp 88 106 16 34) ∨ Good m.x (sharp 88 106 52 70)) :=
  m.sharpPair 16 34 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p16_35 (m : Model) (li : 16 ∉ m.absent) (lj : 35 ∉ m.absent) :
    Good m.x (turn 16 35) :=
  m.vertexPair 16 35 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p17_19 (m : Model) (li : 17 ∉ m.absent) (lj : 19 ∉ m.absent) :
    Good m.x (turn 17 55) ∧ (Good m.x (dom 53 55) ∨ Good m.x (dom 19 17)) :=
  m.uprightPair 17 19 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p17_31 (m : Model) (li : 17 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (turn 89 103) :=
  m.vertexPair 17 31 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p17_32 (m : Model) (li : 17 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (edge 17 32) ∧ (Good m.x (cut 17 32 53 68) ∨ Good m.x (cut 17 32 89 104)) :=
  m.edgePair 17 32 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q17_32 (m : Model) (li : 17 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (edge 17 32) ∧ (Good m.x (sharp 17 32 53 68) ∨ Good m.x (sharp 17 32 89 104)) :=
  m.sharpPair 17 32 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p17_34 (m : Model) (li : 17 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (edge 53 70) ∧ (Good m.x (cut 53 70 17 34) ∨ Good m.x (cut 53 70 89 106)) :=
  m.edgePair 17 34 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q17_34 (m : Model) (li : 17 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (edge 53 70) ∧ (Good m.x (sharp 53 70 17 34) ∨ Good m.x (sharp 53 70 89 106)) :=
  m.sharpPair 17 34 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p18_19 (m : Model) (li : 18 ∉ m.absent) (lj : 19 ∉ m.absent) :
    Good m.x (turn 54 91) ∧ (Good m.x (dom 90 91) ∨ Good m.x (dom 55 54)) :=
  m.uprightPair 18 19 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p18_20 (m : Model) (li : 18 ∉ m.absent) (lj : 20 ∉ m.absent) :
    Good m.x (turn 18 92) ∧ (Good m.x (dom 90 92) ∨ Good m.x (dom 20 18)) :=
  m.uprightPair 18 20 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p18_33 (m : Model) (li : 18 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (edge 18 33) ∧ (Good m.x (cut 18 33 54 69) ∨ Good m.x (cut 18 33 90 105)) :=
  m.edgePair 18 33 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q18_33 (m : Model) (li : 18 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (edge 18 33) ∧ (Good m.x (sharp 18 33 54 69) ∨ Good m.x (sharp 18 33 90 105)) :=
  m.sharpPair 18 33 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p18_34 (m : Model) (li : 18 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (turn 54 70) :=
  m.vertexPair 18 34 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p18_35 (m : Model) (li : 18 ∉ m.absent) (lj : 35 ∉ m.absent) :
    Good m.x (edge 90 107) ∧ (Good m.x (cut 90 107 18 35) ∨ Good m.x (cut 90 107 54 71)) :=
  m.edgePair 18 35 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q18_35 (m : Model) (li : 18 ∉ m.absent) (lj : 35 ∉ m.absent) :
    Good m.x (edge 90 107) ∧ (Good m.x (sharp 90 107 18 35) ∨ Good m.x (sharp 90 107 54 71)) :=
  m.sharpPair 18 35 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p19_20 (m : Model) (li : 19 ∉ m.absent) (lj : 20 ∉ m.absent) :
    Good m.x (turn 19 56) ∧ (Good m.x (dom 55 56) ∨ Good m.x (dom 20 19)) :=
  m.uprightPair 19 20 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p19_33 (m : Model) (li : 19 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (turn 91 105) :=
  m.vertexPair 19 33 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p19_34 (m : Model) (li : 19 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (edge 19 34) ∧ (Good m.x (cut 19 34 55 70) ∨ Good m.x (cut 19 34 91 106)) :=
  m.edgePair 19 34 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q19_34 (m : Model) (li : 19 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (edge 19 34) ∧ (Good m.x (sharp 19 34 55 70) ∨ Good m.x (sharp 19 34 91 106)) :=
  m.sharpPair 19 34 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p19_35 (m : Model) (li : 19 ∉ m.absent) (lj : 35 ∉ m.absent) :
    Good m.x (edge 55 71) ∧ (Good m.x (cut 55 71 19 35) ∨ Good m.x (cut 55 71 91 107)) :=
  m.edgePair 19 35 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q19_35 (m : Model) (li : 19 ∉ m.absent) (lj : 35 ∉ m.absent) :
    Good m.x (edge 55 71) ∧ (Good m.x (sharp 55 71 19 35) ∨ Good m.x (sharp 55 71 91 107)) :=
  m.sharpPair 19 35 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p20_35 (m : Model) (li : 20 ∉ m.absent) (lj : 35 ∉ m.absent) :
    Good m.x (edge 20 35) ∧ (Good m.x (cut 20 35 56 71) ∨ Good m.x (cut 20 35 92 107)) :=
  m.edgePair 20 35 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem q20_35 (m : Model) (li : 20 ∉ m.absent) (lj : 35 ∉ m.absent) :
    Good m.x (edge 20 35) ∧ (Good m.x (sharp 20 35 56 71) ∨ Good m.x (sharp 20 35 92 107)) :=
  m.sharpPair 20 35 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p21_22 (m : Model) (li : 21 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (turn 93 58) ∧ (Good m.x (dom 94 93) ∨ Good m.x (dom 57 58)) :=
  m.invertedPair 21 22 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p21_26 (m : Model) (li : 21 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (turn 93 26) ∧ (Good m.x (dom 98 93) ∨ Good m.x (dom 21 26)) :=
  m.invertedPair 21 26 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p22_23 (m : Model) (li : 22 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (turn 94 59) ∧ (Good m.x (dom 95 94) ∨ Good m.x (dom 58 59)) :=
  m.invertedPair 22 23 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p22_26 (m : Model) (li : 22 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (turn 58 26) ∧ (Good m.x (dom 62 58) ∨ Good m.x (dom 22 26)) :=
  m.invertedPair 22 26 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p22_27 (m : Model) (li : 22 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (turn 94 27) ∧ (Good m.x (dom 99 94) ∨ Good m.x (dom 22 27)) :=
  m.invertedPair 22 27 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p23_24 (m : Model) (li : 23 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (turn 95 60) ∧ (Good m.x (dom 96 95) ∨ Good m.x (dom 59 60)) :=
  m.invertedPair 23 24 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p23_27 (m : Model) (li : 23 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (turn 59 27) ∧ (Good m.x (dom 63 59) ∨ Good m.x (dom 23 27)) :=
  m.invertedPair 23 27 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p23_28 (m : Model) (li : 23 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (turn 95 28) ∧ (Good m.x (dom 100 95) ∨ Good m.x (dom 23 28)) :=
  m.invertedPair 23 28 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p24_25 (m : Model) (li : 24 ∉ m.absent) (lj : 25 ∉ m.absent) :
    Good m.x (turn 96 61) ∧ (Good m.x (dom 97 96) ∨ Good m.x (dom 60 61)) :=
  m.invertedPair 24 25 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p24_28 (m : Model) (li : 24 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (turn 60 28) ∧ (Good m.x (dom 64 60) ∨ Good m.x (dom 24 28)) :=
  m.invertedPair 24 28 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p24_29 (m : Model) (li : 24 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (turn 96 29) ∧ (Good m.x (dom 101 96) ∨ Good m.x (dom 24 29)) :=
  m.invertedPair 24 29 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p25_29 (m : Model) (li : 25 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (turn 61 29) ∧ (Good m.x (dom 65 61) ∨ Good m.x (dom 25 29)) :=
  m.invertedPair 25 29 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p26_27 (m : Model) (li : 26 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (turn 98 63) ∧ (Good m.x (dom 99 98) ∨ Good m.x (dom 62 63)) :=
  m.invertedPair 26 27 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p26_30 (m : Model) (li : 26 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (turn 98 30) ∧ (Good m.x (dom 102 98) ∨ Good m.x (dom 26 30)) :=
  m.invertedPair 26 30 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p27_28 (m : Model) (li : 27 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (turn 99 64) ∧ (Good m.x (dom 100 99) ∨ Good m.x (dom 63 64)) :=
  m.invertedPair 27 28 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p27_30 (m : Model) (li : 27 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (turn 63 30) ∧ (Good m.x (dom 66 63) ∨ Good m.x (dom 27 30)) :=
  m.invertedPair 27 30 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p27_31 (m : Model) (li : 27 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (turn 99 31) ∧ (Good m.x (dom 103 99) ∨ Good m.x (dom 27 31)) :=
  m.invertedPair 27 31 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p28_29 (m : Model) (li : 28 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (turn 100 65) ∧ (Good m.x (dom 101 100) ∨ Good m.x (dom 64 65)) :=
  m.invertedPair 28 29 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p28_31 (m : Model) (li : 28 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (turn 64 31) ∧ (Good m.x (dom 67 64) ∨ Good m.x (dom 28 31)) :=
  m.invertedPair 28 31 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p28_32 (m : Model) (li : 28 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (turn 100 32) ∧ (Good m.x (dom 104 100) ∨ Good m.x (dom 28 32)) :=
  m.invertedPair 28 32 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p29_32 (m : Model) (li : 29 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (turn 65 32) ∧ (Good m.x (dom 68 65) ∨ Good m.x (dom 29 32)) :=
  m.invertedPair 29 32 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p30_31 (m : Model) (li : 30 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (turn 102 67) ∧ (Good m.x (dom 103 102) ∨ Good m.x (dom 66 67)) :=
  m.invertedPair 30 31 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p30_33 (m : Model) (li : 30 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (turn 102 33) ∧ (Good m.x (dom 105 102) ∨ Good m.x (dom 30 33)) :=
  m.invertedPair 30 33 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p31_32 (m : Model) (li : 31 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (turn 103 68) ∧ (Good m.x (dom 104 103) ∨ Good m.x (dom 67 68)) :=
  m.invertedPair 31 32 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p31_33 (m : Model) (li : 31 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (turn 67 33) ∧ (Good m.x (dom 69 67) ∨ Good m.x (dom 31 33)) :=
  m.invertedPair 31 33 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p31_34 (m : Model) (li : 31 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (turn 103 34) ∧ (Good m.x (dom 106 103) ∨ Good m.x (dom 31 34)) :=
  m.invertedPair 31 34 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p32_34 (m : Model) (li : 32 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (turn 68 34) ∧ (Good m.x (dom 70 68) ∨ Good m.x (dom 32 34)) :=
  m.invertedPair 32 34 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p33_34 (m : Model) (li : 33 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (turn 105 70) ∧ (Good m.x (dom 106 105) ∨ Good m.x (dom 69 70)) :=
  m.invertedPair 33 34 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p33_35 (m : Model) (li : 33 ∉ m.absent) (lj : 35 ∉ m.absent) :
    Good m.x (turn 105 35) ∧ (Good m.x (dom 107 105) ∨ Good m.x (dom 33 35)) :=
  m.invertedPair 33 35 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem p34_35 (m : Model) (li : 34 ∉ m.absent) (lj : 35 ∉ m.absent) :
    Good m.x (turn 70 35) ∧ (Good m.x (dom 71 70) ∨ Good m.x (dom 34 35)) :=
  m.invertedPair 34 35 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

end K27

/-! ## ExtraRules -/

namespace K27

set_option maxRecDepth 4096
set_option maxHeartbeats 1500000

theorem r0_1 (m : Model) (li : 0 ∉ m.absent) (lj : 1 ∉ m.absent) :
    EitherDirection m.x 4 1 72 73 37 36 ∧ EitherDirection m.x 15 4 72 73 37 36 :=
  m.upChoices 0 1 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r0_6 (m : Model) (li : 0 ∉ m.absent) (lj : 6 ∉ m.absent) :
    EitherDirection m.x 4 1 72 78 6 0 ∧ EitherDirection m.x 15 4 72 78 6 0 :=
  m.upChoices 0 6 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r1_2 (m : Model) (li : 1 ∉ m.absent) (lj : 2 ∉ m.absent) :
    EitherDirection m.x 4 1 73 74 38 37 ∧ EitherDirection m.x 15 4 73 74 38 37 :=
  m.upChoices 1 2 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r1_6 (m : Model) (li : 1 ∉ m.absent) (lj : 6 ∉ m.absent) :
    EitherDirection m.x 4 1 37 42 6 1 ∧ EitherDirection m.x 15 4 37 42 6 1 :=
  m.upChoices 1 6 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r1_7 (m : Model) (li : 1 ∉ m.absent) (lj : 7 ∉ m.absent) :
    EitherDirection m.x 4 1 73 79 7 1 ∧ EitherDirection m.x 15 4 73 79 7 1 :=
  m.upChoices 1 7 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r1_26 (m : Model) (li : 1 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (reverseCut 1 26 37 62) ∨ Good m.x (reverseCut 1 26 73 98) :=
  m.reversePair 1 26 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r2_3 (m : Model) (li : 2 ∉ m.absent) (lj : 3 ∉ m.absent) :
    EitherDirection m.x 4 1 74 75 39 38 ∧ EitherDirection m.x 15 4 74 75 39 38 :=
  m.upChoices 2 3 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r2_7 (m : Model) (li : 2 ∉ m.absent) (lj : 7 ∉ m.absent) :
    EitherDirection m.x 4 1 38 43 7 2 ∧ EitherDirection m.x 15 4 38 43 7 2 :=
  m.upChoices 2 7 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r2_8 (m : Model) (li : 2 ∉ m.absent) (lj : 8 ∉ m.absent) :
    EitherDirection m.x 4 1 74 80 8 2 ∧ EitherDirection m.x 15 4 74 80 8 2 :=
  m.upChoices 2 8 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r2_27 (m : Model) (li : 2 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (reverseCut 2 27 38 63) ∨ Good m.x (reverseCut 2 27 74 99) :=
  m.reversePair 2 27 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r3_4 (m : Model) (li : 3 ∉ m.absent) (lj : 4 ∉ m.absent) :
    EitherDirection m.x 4 1 75 76 40 39 ∧ EitherDirection m.x 15 4 75 76 40 39 :=
  m.upChoices 3 4 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r3_8 (m : Model) (li : 3 ∉ m.absent) (lj : 8 ∉ m.absent) :
    EitherDirection m.x 4 1 39 44 8 3 ∧ EitherDirection m.x 15 4 39 44 8 3 :=
  m.upChoices 3 8 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r3_9 (m : Model) (li : 3 ∉ m.absent) (lj : 9 ∉ m.absent) :
    EitherDirection m.x 4 1 75 81 9 3 ∧ EitherDirection m.x 15 4 75 81 9 3 :=
  m.upChoices 3 9 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r3_28 (m : Model) (li : 3 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (reverseCut 3 28 39 64) ∨ Good m.x (reverseCut 3 28 75 100) :=
  m.reversePair 3 28 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r4_5 (m : Model) (li : 4 ∉ m.absent) (lj : 5 ∉ m.absent) :
    EitherDirection m.x 4 1 76 77 41 40 ∧ EitherDirection m.x 15 4 76 77 41 40 :=
  m.upChoices 4 5 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r4_9 (m : Model) (li : 4 ∉ m.absent) (lj : 9 ∉ m.absent) :
    EitherDirection m.x 4 1 40 45 9 4 ∧ EitherDirection m.x 15 4 40 45 9 4 :=
  m.upChoices 4 9 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r4_10 (m : Model) (li : 4 ∉ m.absent) (lj : 10 ∉ m.absent) :
    EitherDirection m.x 4 1 76 82 10 4 ∧ EitherDirection m.x 15 4 76 82 10 4 :=
  m.upChoices 4 10 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r4_29 (m : Model) (li : 4 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (reverseCut 4 29 40 65) ∨ Good m.x (reverseCut 4 29 76 101) :=
  m.reversePair 4 29 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r5_10 (m : Model) (li : 5 ∉ m.absent) (lj : 10 ∉ m.absent) :
    EitherDirection m.x 4 1 41 46 10 5 ∧ EitherDirection m.x 15 4 41 46 10 5 :=
  m.upChoices 5 10 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r6_7 (m : Model) (li : 6 ∉ m.absent) (lj : 7 ∉ m.absent) :
    EitherDirection m.x 4 1 78 79 43 42 ∧ EitherDirection m.x 15 4 78 79 43 42 :=
  m.upChoices 6 7 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r6_11 (m : Model) (li : 6 ∉ m.absent) (lj : 11 ∉ m.absent) :
    EitherDirection m.x 4 1 78 83 11 6 ∧ EitherDirection m.x 15 4 78 83 11 6 :=
  m.upChoices 6 11 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r6_22 (m : Model) (li : 6 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (reverseCut 42 58 6 22) ∨ Good m.x (reverseCut 42 58 78 94) :=
  m.reversePair 6 22 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r7_8 (m : Model) (li : 7 ∉ m.absent) (lj : 8 ∉ m.absent) :
    EitherDirection m.x 4 1 79 80 44 43 ∧ EitherDirection m.x 15 4 79 80 44 43 :=
  m.upChoices 7 8 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r7_11 (m : Model) (li : 7 ∉ m.absent) (lj : 11 ∉ m.absent) :
    EitherDirection m.x 4 1 43 47 11 7 ∧ EitherDirection m.x 15 4 43 47 11 7 :=
  m.upChoices 7 11 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r7_12 (m : Model) (li : 7 ∉ m.absent) (lj : 12 ∉ m.absent) :
    EitherDirection m.x 4 1 79 84 12 7 ∧ EitherDirection m.x 15 4 79 84 12 7 :=
  m.upChoices 7 12 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r7_21 (m : Model) (li : 7 ∉ m.absent) (lj : 21 ∉ m.absent) :
    Good m.x (reverseCut 79 93 7 21) ∨ Good m.x (reverseCut 79 93 43 57) :=
  m.reversePair 7 21 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r7_23 (m : Model) (li : 7 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (reverseCut 43 59 7 23) ∨ Good m.x (reverseCut 43 59 79 95) :=
  m.reversePair 7 23 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r7_30 (m : Model) (li : 7 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (reverseCut 7 30 43 66) ∨ Good m.x (reverseCut 7 30 79 102) :=
  m.reversePair 7 30 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r8_9 (m : Model) (li : 8 ∉ m.absent) (lj : 9 ∉ m.absent) :
    EitherDirection m.x 4 1 80 81 45 44 ∧ EitherDirection m.x 15 4 80 81 45 44 :=
  m.upChoices 8 9 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r8_12 (m : Model) (li : 8 ∉ m.absent) (lj : 12 ∉ m.absent) :
    EitherDirection m.x 4 1 44 48 12 8 ∧ EitherDirection m.x 15 4 44 48 12 8 :=
  m.upChoices 8 12 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r8_13 (m : Model) (li : 8 ∉ m.absent) (lj : 13 ∉ m.absent) :
    EitherDirection m.x 4 1 80 85 13 8 ∧ EitherDirection m.x 15 4 80 85 13 8 :=
  m.upChoices 8 13 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r8_22 (m : Model) (li : 8 ∉ m.absent) (lj : 22 ∉ m.absent) :
    Good m.x (reverseCut 80 94 8 22) ∨ Good m.x (reverseCut 80 94 44 58) :=
  m.reversePair 8 22 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r8_24 (m : Model) (li : 8 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (reverseCut 44 60 8 24) ∨ Good m.x (reverseCut 44 60 80 96) :=
  m.reversePair 8 24 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r8_31 (m : Model) (li : 8 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (reverseCut 8 31 44 67) ∨ Good m.x (reverseCut 8 31 80 103) :=
  m.reversePair 8 31 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r9_10 (m : Model) (li : 9 ∉ m.absent) (lj : 10 ∉ m.absent) :
    EitherDirection m.x 4 1 81 82 46 45 ∧ EitherDirection m.x 15 4 81 82 46 45 :=
  m.upChoices 9 10 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r9_13 (m : Model) (li : 9 ∉ m.absent) (lj : 13 ∉ m.absent) :
    EitherDirection m.x 4 1 45 49 13 9 ∧ EitherDirection m.x 15 4 45 49 13 9 :=
  m.upChoices 9 13 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r9_14 (m : Model) (li : 9 ∉ m.absent) (lj : 14 ∉ m.absent) :
    EitherDirection m.x 4 1 81 86 14 9 ∧ EitherDirection m.x 15 4 81 86 14 9 :=
  m.upChoices 9 14 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r9_23 (m : Model) (li : 9 ∉ m.absent) (lj : 23 ∉ m.absent) :
    Good m.x (reverseCut 81 95 9 23) ∨ Good m.x (reverseCut 81 95 45 59) :=
  m.reversePair 9 23 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r9_25 (m : Model) (li : 9 ∉ m.absent) (lj : 25 ∉ m.absent) :
    Good m.x (reverseCut 45 61 9 25) ∨ Good m.x (reverseCut 45 61 81 97) :=
  m.reversePair 9 25 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r9_32 (m : Model) (li : 9 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (reverseCut 9 32 45 68) ∨ Good m.x (reverseCut 9 32 81 104) :=
  m.reversePair 9 32 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r10_14 (m : Model) (li : 10 ∉ m.absent) (lj : 14 ∉ m.absent) :
    EitherDirection m.x 4 1 46 50 14 10 ∧ EitherDirection m.x 15 4 46 50 14 10 :=
  m.upChoices 10 14 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r10_24 (m : Model) (li : 10 ∉ m.absent) (lj : 24 ∉ m.absent) :
    Good m.x (reverseCut 82 96 10 24) ∨ Good m.x (reverseCut 82 96 46 60) :=
  m.reversePair 10 24 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r11_12 (m : Model) (li : 11 ∉ m.absent) (lj : 12 ∉ m.absent) :
    EitherDirection m.x 4 1 83 84 48 47 ∧ EitherDirection m.x 15 4 83 84 48 47 :=
  m.upChoices 11 12 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r11_15 (m : Model) (li : 11 ∉ m.absent) (lj : 15 ∉ m.absent) :
    EitherDirection m.x 4 1 83 87 15 11 ∧ EitherDirection m.x 15 4 83 87 15 11 :=
  m.upChoices 11 15 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r11_27 (m : Model) (li : 11 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (reverseCut 47 63 11 27) ∨ Good m.x (reverseCut 47 63 83 99) :=
  m.reversePair 11 27 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r12_13 (m : Model) (li : 12 ∉ m.absent) (lj : 13 ∉ m.absent) :
    EitherDirection m.x 4 1 84 85 49 48 ∧ EitherDirection m.x 15 4 84 85 49 48 :=
  m.upChoices 12 13 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r12_15 (m : Model) (li : 12 ∉ m.absent) (lj : 15 ∉ m.absent) :
    EitherDirection m.x 4 1 48 51 15 12 ∧ EitherDirection m.x 15 4 48 51 15 12 :=
  m.upChoices 12 15 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r12_16 (m : Model) (li : 12 ∉ m.absent) (lj : 16 ∉ m.absent) :
    EitherDirection m.x 4 1 84 88 16 12 ∧ EitherDirection m.x 15 4 84 88 16 12 :=
  m.upChoices 12 16 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r12_26 (m : Model) (li : 12 ∉ m.absent) (lj : 26 ∉ m.absent) :
    Good m.x (reverseCut 84 98 12 26) ∨ Good m.x (reverseCut 84 98 48 62) :=
  m.reversePair 12 26 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r12_28 (m : Model) (li : 12 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (reverseCut 48 64 12 28) ∨ Good m.x (reverseCut 48 64 84 100) :=
  m.reversePair 12 28 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r12_33 (m : Model) (li : 12 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (reverseCut 12 33 48 69) ∨ Good m.x (reverseCut 12 33 84 105) :=
  m.reversePair 12 33 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r13_14 (m : Model) (li : 13 ∉ m.absent) (lj : 14 ∉ m.absent) :
    EitherDirection m.x 4 1 85 86 50 49 ∧ EitherDirection m.x 15 4 85 86 50 49 :=
  m.upChoices 13 14 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r13_16 (m : Model) (li : 13 ∉ m.absent) (lj : 16 ∉ m.absent) :
    EitherDirection m.x 4 1 49 52 16 13 ∧ EitherDirection m.x 15 4 49 52 16 13 :=
  m.upChoices 13 16 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r13_17 (m : Model) (li : 13 ∉ m.absent) (lj : 17 ∉ m.absent) :
    EitherDirection m.x 4 1 85 89 17 13 ∧ EitherDirection m.x 15 4 85 89 17 13 :=
  m.upChoices 13 17 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r13_27 (m : Model) (li : 13 ∉ m.absent) (lj : 27 ∉ m.absent) :
    Good m.x (reverseCut 85 99 13 27) ∨ Good m.x (reverseCut 85 99 49 63) :=
  m.reversePair 13 27 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r13_29 (m : Model) (li : 13 ∉ m.absent) (lj : 29 ∉ m.absent) :
    Good m.x (reverseCut 49 65 13 29) ∨ Good m.x (reverseCut 49 65 85 101) :=
  m.reversePair 13 29 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r13_34 (m : Model) (li : 13 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (reverseCut 13 34 49 70) ∨ Good m.x (reverseCut 13 34 85 106) :=
  m.reversePair 13 34 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r14_17 (m : Model) (li : 14 ∉ m.absent) (lj : 17 ∉ m.absent) :
    EitherDirection m.x 4 1 50 53 17 14 ∧ EitherDirection m.x 15 4 50 53 17 14 :=
  m.upChoices 14 17 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r14_28 (m : Model) (li : 14 ∉ m.absent) (lj : 28 ∉ m.absent) :
    Good m.x (reverseCut 86 100 14 28) ∨ Good m.x (reverseCut 86 100 50 64) :=
  m.reversePair 14 28 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r15_16 (m : Model) (li : 15 ∉ m.absent) (lj : 16 ∉ m.absent) :
    EitherDirection m.x 4 1 87 88 52 51 ∧ EitherDirection m.x 15 4 87 88 52 51 :=
  m.upChoices 15 16 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r15_18 (m : Model) (li : 15 ∉ m.absent) (lj : 18 ∉ m.absent) :
    EitherDirection m.x 4 1 87 90 18 15 ∧ EitherDirection m.x 15 4 87 90 18 15 :=
  m.upChoices 15 18 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r15_31 (m : Model) (li : 15 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (reverseCut 51 67 15 31) ∨ Good m.x (reverseCut 51 67 87 103) :=
  m.reversePair 15 31 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r16_17 (m : Model) (li : 16 ∉ m.absent) (lj : 17 ∉ m.absent) :
    EitherDirection m.x 4 1 88 89 53 52 ∧ EitherDirection m.x 15 4 88 89 53 52 :=
  m.upChoices 16 17 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r16_18 (m : Model) (li : 16 ∉ m.absent) (lj : 18 ∉ m.absent) :
    EitherDirection m.x 4 1 52 54 18 16 ∧ EitherDirection m.x 15 4 52 54 18 16 :=
  m.upChoices 16 18 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r16_19 (m : Model) (li : 16 ∉ m.absent) (lj : 19 ∉ m.absent) :
    EitherDirection m.x 4 1 88 91 19 16 ∧ EitherDirection m.x 15 4 88 91 19 16 :=
  m.upChoices 16 19 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r16_30 (m : Model) (li : 16 ∉ m.absent) (lj : 30 ∉ m.absent) :
    Good m.x (reverseCut 88 102 16 30) ∨ Good m.x (reverseCut 88 102 52 66) :=
  m.reversePair 16 30 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r16_32 (m : Model) (li : 16 ∉ m.absent) (lj : 32 ∉ m.absent) :
    Good m.x (reverseCut 52 68 16 32) ∨ Good m.x (reverseCut 52 68 88 104) :=
  m.reversePair 16 32 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r16_35 (m : Model) (li : 16 ∉ m.absent) (lj : 35 ∉ m.absent) :
    Good m.x (reverseCut 16 35 52 71) ∨ Good m.x (reverseCut 16 35 88 107) :=
  m.reversePair 16 35 1 2 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r17_19 (m : Model) (li : 17 ∉ m.absent) (lj : 19 ∉ m.absent) :
    EitherDirection m.x 4 1 53 55 19 17 ∧ EitherDirection m.x 15 4 53 55 19 17 :=
  m.upChoices 17 19 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r17_31 (m : Model) (li : 17 ∉ m.absent) (lj : 31 ∉ m.absent) :
    Good m.x (reverseCut 89 103 17 31) ∨ Good m.x (reverseCut 89 103 53 67) :=
  m.reversePair 17 31 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r18_19 (m : Model) (li : 18 ∉ m.absent) (lj : 19 ∉ m.absent) :
    EitherDirection m.x 4 1 90 91 55 54 ∧ EitherDirection m.x 15 4 90 91 55 54 :=
  m.upChoices 18 19 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r18_20 (m : Model) (li : 18 ∉ m.absent) (lj : 20 ∉ m.absent) :
    EitherDirection m.x 4 1 90 92 20 18 ∧ EitherDirection m.x 15 4 90 92 20 18 :=
  m.upChoices 18 20 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r18_34 (m : Model) (li : 18 ∉ m.absent) (lj : 34 ∉ m.absent) :
    Good m.x (reverseCut 54 70 18 34) ∨ Good m.x (reverseCut 54 70 90 106) :=
  m.reversePair 18 34 0 2 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r19_20 (m : Model) (li : 19 ∉ m.absent) (lj : 20 ∉ m.absent) :
    EitherDirection m.x 4 1 55 56 20 19 ∧ EitherDirection m.x 15 4 55 56 20 19 :=
  m.upChoices 19 20 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r19_33 (m : Model) (li : 19 ∉ m.absent) (lj : 33 ∉ m.absent) :
    Good m.x (reverseCut 91 105 19 33) ∨ Good m.x (reverseCut 91 105 55 69) :=
  m.reversePair 19 33 0 1 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r21_22 (m : Model) (li : 21 ∉ m.absent) (lj : 22 ∉ m.absent) :
    EitherDirection m.x 4 1 94 93 57 58 ∧ EitherDirection m.x 15 4 94 93 57 58 :=
  m.downChoices 21 22 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r21_26 (m : Model) (li : 21 ∉ m.absent) (lj : 26 ∉ m.absent) :
    EitherDirection m.x 4 1 98 93 21 26 ∧ EitherDirection m.x 15 4 98 93 21 26 :=
  m.downChoices 21 26 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r22_23 (m : Model) (li : 22 ∉ m.absent) (lj : 23 ∉ m.absent) :
    EitherDirection m.x 4 1 95 94 58 59 ∧ EitherDirection m.x 15 4 95 94 58 59 :=
  m.downChoices 22 23 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r22_26 (m : Model) (li : 22 ∉ m.absent) (lj : 26 ∉ m.absent) :
    EitherDirection m.x 4 1 62 58 22 26 ∧ EitherDirection m.x 15 4 62 58 22 26 :=
  m.downChoices 22 26 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r22_27 (m : Model) (li : 22 ∉ m.absent) (lj : 27 ∉ m.absent) :
    EitherDirection m.x 4 1 99 94 22 27 ∧ EitherDirection m.x 15 4 99 94 22 27 :=
  m.downChoices 22 27 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r23_24 (m : Model) (li : 23 ∉ m.absent) (lj : 24 ∉ m.absent) :
    EitherDirection m.x 4 1 96 95 59 60 ∧ EitherDirection m.x 15 4 96 95 59 60 :=
  m.downChoices 23 24 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r23_27 (m : Model) (li : 23 ∉ m.absent) (lj : 27 ∉ m.absent) :
    EitherDirection m.x 4 1 63 59 23 27 ∧ EitherDirection m.x 15 4 63 59 23 27 :=
  m.downChoices 23 27 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r23_28 (m : Model) (li : 23 ∉ m.absent) (lj : 28 ∉ m.absent) :
    EitherDirection m.x 4 1 100 95 23 28 ∧ EitherDirection m.x 15 4 100 95 23 28 :=
  m.downChoices 23 28 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r24_25 (m : Model) (li : 24 ∉ m.absent) (lj : 25 ∉ m.absent) :
    EitherDirection m.x 4 1 97 96 60 61 ∧ EitherDirection m.x 15 4 97 96 60 61 :=
  m.downChoices 24 25 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r24_28 (m : Model) (li : 24 ∉ m.absent) (lj : 28 ∉ m.absent) :
    EitherDirection m.x 4 1 64 60 24 28 ∧ EitherDirection m.x 15 4 64 60 24 28 :=
  m.downChoices 24 28 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r24_29 (m : Model) (li : 24 ∉ m.absent) (lj : 29 ∉ m.absent) :
    EitherDirection m.x 4 1 101 96 24 29 ∧ EitherDirection m.x 15 4 101 96 24 29 :=
  m.downChoices 24 29 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r25_29 (m : Model) (li : 25 ∉ m.absent) (lj : 29 ∉ m.absent) :
    EitherDirection m.x 4 1 65 61 25 29 ∧ EitherDirection m.x 15 4 65 61 25 29 :=
  m.downChoices 25 29 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r26_27 (m : Model) (li : 26 ∉ m.absent) (lj : 27 ∉ m.absent) :
    EitherDirection m.x 4 1 99 98 62 63 ∧ EitherDirection m.x 15 4 99 98 62 63 :=
  m.downChoices 26 27 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r26_30 (m : Model) (li : 26 ∉ m.absent) (lj : 30 ∉ m.absent) :
    EitherDirection m.x 4 1 102 98 26 30 ∧ EitherDirection m.x 15 4 102 98 26 30 :=
  m.downChoices 26 30 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r27_28 (m : Model) (li : 27 ∉ m.absent) (lj : 28 ∉ m.absent) :
    EitherDirection m.x 4 1 100 99 63 64 ∧ EitherDirection m.x 15 4 100 99 63 64 :=
  m.downChoices 27 28 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r27_30 (m : Model) (li : 27 ∉ m.absent) (lj : 30 ∉ m.absent) :
    EitherDirection m.x 4 1 66 63 27 30 ∧ EitherDirection m.x 15 4 66 63 27 30 :=
  m.downChoices 27 30 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r27_31 (m : Model) (li : 27 ∉ m.absent) (lj : 31 ∉ m.absent) :
    EitherDirection m.x 4 1 103 99 27 31 ∧ EitherDirection m.x 15 4 103 99 27 31 :=
  m.downChoices 27 31 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r28_29 (m : Model) (li : 28 ∉ m.absent) (lj : 29 ∉ m.absent) :
    EitherDirection m.x 4 1 101 100 64 65 ∧ EitherDirection m.x 15 4 101 100 64 65 :=
  m.downChoices 28 29 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r28_31 (m : Model) (li : 28 ∉ m.absent) (lj : 31 ∉ m.absent) :
    EitherDirection m.x 4 1 67 64 28 31 ∧ EitherDirection m.x 15 4 67 64 28 31 :=
  m.downChoices 28 31 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r28_32 (m : Model) (li : 28 ∉ m.absent) (lj : 32 ∉ m.absent) :
    EitherDirection m.x 4 1 104 100 28 32 ∧ EitherDirection m.x 15 4 104 100 28 32 :=
  m.downChoices 28 32 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r29_32 (m : Model) (li : 29 ∉ m.absent) (lj : 32 ∉ m.absent) :
    EitherDirection m.x 4 1 68 65 29 32 ∧ EitherDirection m.x 15 4 68 65 29 32 :=
  m.downChoices 29 32 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r30_31 (m : Model) (li : 30 ∉ m.absent) (lj : 31 ∉ m.absent) :
    EitherDirection m.x 4 1 103 102 66 67 ∧ EitherDirection m.x 15 4 103 102 66 67 :=
  m.downChoices 30 31 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r30_33 (m : Model) (li : 30 ∉ m.absent) (lj : 33 ∉ m.absent) :
    EitherDirection m.x 4 1 105 102 30 33 ∧ EitherDirection m.x 15 4 105 102 30 33 :=
  m.downChoices 30 33 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r31_32 (m : Model) (li : 31 ∉ m.absent) (lj : 32 ∉ m.absent) :
    EitherDirection m.x 4 1 104 103 67 68 ∧ EitherDirection m.x 15 4 104 103 67 68 :=
  m.downChoices 31 32 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r31_33 (m : Model) (li : 31 ∉ m.absent) (lj : 33 ∉ m.absent) :
    EitherDirection m.x 4 1 69 67 31 33 ∧ EitherDirection m.x 15 4 69 67 31 33 :=
  m.downChoices 31 33 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r31_34 (m : Model) (li : 31 ∉ m.absent) (lj : 34 ∉ m.absent) :
    EitherDirection m.x 4 1 106 103 31 34 ∧ EitherDirection m.x 15 4 106 103 31 34 :=
  m.downChoices 31 34 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r32_34 (m : Model) (li : 32 ∉ m.absent) (lj : 34 ∉ m.absent) :
    EitherDirection m.x 4 1 70 68 32 34 ∧ EitherDirection m.x 15 4 70 68 32 34 :=
  m.downChoices 32 34 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r33_34 (m : Model) (li : 33 ∉ m.absent) (lj : 34 ∉ m.absent) :
    EitherDirection m.x 4 1 106 105 69 70 ∧ EitherDirection m.x 15 4 106 105 69 70 :=
  m.downChoices 33 34 2 1 0
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r33_35 (m : Model) (li : 33 ∉ m.absent) (lj : 35 ∉ m.absent) :
    EitherDirection m.x 4 1 107 105 33 35 ∧ EitherDirection m.x 15 4 107 105 33 35 :=
  m.downChoices 33 35 2 0 1
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

theorem r34_35 (m : Model) (li : 34 ∉ m.absent) (lj : 35 ∉ m.absent) :
    EitherDirection m.x 4 1 71 70 34 35 ∧ EitherDirection m.x 15 4 71 70 34 35 :=
  m.downChoices 34 35 1 0 2
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) li lj

end K27
