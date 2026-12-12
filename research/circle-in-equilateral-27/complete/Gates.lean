import LeapsInBounds.Proofs.Packing27.Dictionary
import LeapsInBounds.Proofs.Packing27.Pairs

/-! Part of the 27-disk proof. Prepared by OpenAI Codex. -/

/-! ## ResolveFast -/

namespace K27

/-- A refutation together with the occupied labels and the linear
    inequalities still required to invoke it. -/
structure State where
  active : ℕ
  needed : ℕ
  refute : Dead table active needed

def cert (n d : ℕ) (ok : reject (foldSum table n d) = true) : State :=
  ⟨0, uses n d, deadLeaf table n d ok⟩

def take1 {S i : ℕ} (p : Rule1 table S i) (a : State) : State :=
  ⟨S ||| a.active, clear a.needed i, resolve1 p a.refute⟩

def take2 {S i j : ℕ} (p : Rule2 table S i j) (a b : State) : State :=
  ⟨S ||| a.active ||| b.active, clear a.needed i ||| clear b.needed j,
    resolve2 p a.refute b.refute⟩

def take4 {S i j k l : ℕ} (p : Rule4 table S i j k l) (a b c d : State) : State :=
  ⟨S ||| a.active ||| b.active ||| c.active ||| d.active,
    clear a.needed i ||| clear b.needed j ||| clear c.needed k ||| clear d.needed l,
    resolve4 p a.refute b.refute c.refute d.refute⟩

theorem finalize (s : ℕ) (a : State) (h : a.active = s) (g : a.needed = 0) : Blocked s := by
  have ha := a.refute
  rw [h,g] at ha
  exact done ha

theorem checkpoint (s r : ℕ) (a : State) (h : a.active = s) (g : a.needed = r) :
    Dead table s r := by
  have ha := a.refute
  rw [h,g] at ha
  exact ha

end K27

/-! ## Combo -/

namespace K27

/-- A packed strict inequality and the dictionary entries needed to derive it. -/
structure Combo where
  z : ℕ
  demand : ℕ
  ok : ∀ x : ℕ → ℝ, Holds x table demand → Good x z

def single (i z : ℕ) (h : table i = z) : Combo :=
  ⟨z, 1 <<< i, fun x rows => h ▸ rows i (by
    simp [Nat.shiftLeft_eq])⟩

def mix (p : Combo) (k : ℕ) (q : Combo) : Combo where
  z := Nat.add (Nat.mul (Nat.succ k) p.z) q.z
  demand := Nat.lor p.demand q.demand
  ok := by
    intro x rows
    apply acc k
    · apply p.ok x
      intro i hi
      apply rows i
      change (p.demand ||| q.demand).testBit i = true
      simp [Nat.testBit_or, hi]
    · apply q.ok x
      intro i hi
      apply rows i
      change (p.demand ||| q.demand).testBit i = true
      simp [Nat.testBit_or, hi]

def finishCombo (p : Combo) (h : reject p.z = true) : State :=
  ⟨0, p.demand, fun m _ rows => close m.valid (p.ok m.x rows) h⟩

end K27

/-! ## Clauses -/

namespace K27

set_option maxRecDepth 4096
set_option maxHeartbeats 1500000

theorem clause0 : Rule2 table 2097216 0 1 :=
  fun model live => (p6_21 model (live 6 rfl) (live 21 rfl)).2

theorem clause2 : Rule2 table 4194432 2 3 :=
  fun model live => (p7_22 model (live 7 rfl) (live 22 rfl)).2

theorem clause4 : Rule2 table 8388864 4 5 :=
  fun model live => (p8_23 model (live 8 rfl) (live 23 rfl)).2

theorem clause6 : Rule2 table 16777728 6 7 :=
  fun model live => (p9_24 model (live 9 rfl) (live 24 rfl)).2

theorem clause8 : Rule2 table 33555456 8 9 :=
  fun model live => (p10_25 model (live 10 rfl) (live 25 rfl)).2

theorem clause10 : Rule2 table 67110912 10 11 :=
  fun model live => (p11_26 model (live 11 rfl) (live 26 rfl)).2

theorem clause12 : Rule2 table 134221824 12 13 :=
  fun model live => (p12_27 model (live 12 rfl) (live 27 rfl)).2

theorem clause14 : Rule2 table 268443648 14 15 :=
  fun model live => (p13_28 model (live 13 rfl) (live 28 rfl)).2

theorem clause16 : Rule2 table 536887296 16 17 :=
  fun model live => (p14_29 model (live 14 rfl) (live 29 rfl)).2

theorem clause18 : Rule2 table 1073774592 18 19 :=
  fun model live => (p15_30 model (live 15 rfl) (live 30 rfl)).2

theorem clause20 : Rule2 table 2147549184 20 21 :=
  fun model live => (p16_31 model (live 16 rfl) (live 31 rfl)).2

theorem clause22 : Rule2 table 4295098368 22 23 :=
  fun model live => (p17_32 model (live 17 rfl) (live 32 rfl)).2

theorem clause24 : Rule2 table 8590196736 24 25 :=
  fun model live => (p18_33 model (live 18 rfl) (live 33 rfl)).2

theorem clause26 : Rule2 table 17180393472 26 27 :=
  fun model live => (p19_34 model (live 19 rfl) (live 34 rfl)).2

theorem clause28 : Rule2 table 34360786944 28 29 :=
  fun model live => (p20_35 model (live 20 rfl) (live 35 rfl)).2

theorem clause30 : Rule2 table 2097154 30 31 :=
  fun model live => (p1_21 model (live 1 rfl) (live 21 rfl)).2

theorem clause32 : Rule2 table 4194308 32 33 :=
  fun model live => (p2_22 model (live 2 rfl) (live 22 rfl)).2

theorem clause34 : Rule2 table 8388616 34 35 :=
  fun model live => (p3_23 model (live 3 rfl) (live 23 rfl)).2

theorem clause36 : Rule2 table 16777232 36 37 :=
  fun model live => (p4_24 model (live 4 rfl) (live 24 rfl)).2

theorem clause38 : Rule2 table 33554464 38 39 :=
  fun model live => (p5_25 model (live 5 rfl) (live 25 rfl)).2

theorem clause40 : Rule2 table 67108992 40 41 :=
  fun model live => (p7_26 model (live 7 rfl) (live 26 rfl)).2

theorem clause42 : Rule2 table 134217984 42 43 :=
  fun model live => (p8_27 model (live 8 rfl) (live 27 rfl)).2

theorem clause44 : Rule2 table 268435968 44 45 :=
  fun model live => (p9_28 model (live 9 rfl) (live 28 rfl)).2

theorem clause46 : Rule2 table 536871936 46 47 :=
  fun model live => (p10_29 model (live 10 rfl) (live 29 rfl)).2

theorem clause48 : Rule2 table 1073745920 48 49 :=
  fun model live => (p12_30 model (live 12 rfl) (live 30 rfl)).2

theorem clause50 : Rule2 table 2147491840 50 51 :=
  fun model live => (p13_31 model (live 13 rfl) (live 31 rfl)).2

theorem clause52 : Rule2 table 4294983680 52 53 :=
  fun model live => (p14_32 model (live 14 rfl) (live 32 rfl)).2

theorem clause54 : Rule2 table 8590000128 54 55 :=
  fun model live => (p16_33 model (live 16 rfl) (live 33 rfl)).2

theorem clause56 : Rule2 table 17180000256 56 57 :=
  fun model live => (p17_34 model (live 17 rfl) (live 34 rfl)).2

theorem clause58 : Rule2 table 34360262656 58 59 :=
  fun model live => (p19_35 model (live 19 rfl) (live 35 rfl)).2

theorem clause60 : Rule2 table 2097153 60 61 :=
  fun model live => (p0_21 model (live 0 rfl) (live 21 rfl)).2

theorem clause62 : Rule2 table 4194306 62 63 :=
  fun model live => (p1_22 model (live 1 rfl) (live 22 rfl)).2

theorem clause64 : Rule2 table 8388612 64 65 :=
  fun model live => (p2_23 model (live 2 rfl) (live 23 rfl)).2

theorem clause66 : Rule2 table 16777224 66 67 :=
  fun model live => (p3_24 model (live 3 rfl) (live 24 rfl)).2

theorem clause68 : Rule2 table 33554448 68 69 :=
  fun model live => (p4_25 model (live 4 rfl) (live 25 rfl)).2

theorem clause70 : Rule2 table 67108928 70 71 :=
  fun model live => (p6_26 model (live 6 rfl) (live 26 rfl)).2

theorem clause72 : Rule2 table 134217856 72 73 :=
  fun model live => (p7_27 model (live 7 rfl) (live 27 rfl)).2

theorem clause74 : Rule2 table 268435712 74 75 :=
  fun model live => (p8_28 model (live 8 rfl) (live 28 rfl)).2

theorem clause76 : Rule2 table 536871424 76 77 :=
  fun model live => (p9_29 model (live 9 rfl) (live 29 rfl)).2

theorem clause78 : Rule2 table 1073743872 78 79 :=
  fun model live => (p11_30 model (live 11 rfl) (live 30 rfl)).2

theorem clause80 : Rule2 table 2147487744 80 81 :=
  fun model live => (p12_31 model (live 12 rfl) (live 31 rfl)).2

theorem clause82 : Rule2 table 4294975488 82 83 :=
  fun model live => (p13_32 model (live 13 rfl) (live 32 rfl)).2

theorem clause84 : Rule2 table 8589967360 84 85 :=
  fun model live => (p15_33 model (live 15 rfl) (live 33 rfl)).2

theorem clause86 : Rule2 table 17179934720 86 87 :=
  fun model live => (p16_34 model (live 16 rfl) (live 34 rfl)).2

theorem clause88 : Rule2 table 34360000512 88 89 :=
  fun model live => (p18_35 model (live 18 rfl) (live 35 rfl)).2

theorem clause136 : Rule2 table 66 136 90 :=
  fun model live => (p1_6 model (live 1 rfl) (live 6 rfl)).2

theorem clause138 : Rule2 table 132 138 92 :=
  fun model live => (p2_7 model (live 2 rfl) (live 7 rfl)).2

theorem clause140 : Rule2 table 264 140 94 :=
  fun model live => (p3_8 model (live 3 rfl) (live 8 rfl)).2

theorem clause142 : Rule2 table 528 142 96 :=
  fun model live => (p4_9 model (live 4 rfl) (live 9 rfl)).2

theorem clause145 : Rule2 table 2176 145 99 :=
  fun model live => (p7_11 model (live 7 rfl) (live 11 rfl)).2

theorem clause147 : Rule2 table 4352 147 101 :=
  fun model live => (p8_12 model (live 8 rfl) (live 12 rfl)).2

theorem clause149 : Rule2 table 8704 149 103 :=
  fun model live => (p9_13 model (live 9 rfl) (live 13 rfl)).2

theorem clause151 : Rule2 table 17408 151 105 :=
  fun model live => (p10_14 model (live 10 rfl) (live 14 rfl)).2

theorem clause153 : Rule2 table 36864 153 107 :=
  fun model live => (p12_15 model (live 12 rfl) (live 15 rfl)).2

theorem clause155 : Rule2 table 73728 155 109 :=
  fun model live => (p13_16 model (live 13 rfl) (live 16 rfl)).2

theorem clause157 : Rule2 table 147456 157 111 :=
  fun model live => (p14_17 model (live 14 rfl) (live 17 rfl)).2

theorem clause159 : Rule2 table 327680 159 113 :=
  fun model live => (p16_18 model (live 16 rfl) (live 18 rfl)).2

theorem clause161 : Rule2 table 655360 161 115 :=
  fun model live => (p17_19 model (live 17 rfl) (live 19 rfl)).2

theorem clause166 : Rule2 table 71303168 166 117 :=
  fun model live => (p22_26 model (live 22 rfl) (live 26 rfl)).2

theorem clause168 : Rule2 table 142606336 168 119 :=
  fun model live => (p23_27 model (live 23 rfl) (live 27 rfl)).2

theorem clause170 : Rule2 table 285212672 170 121 :=
  fun model live => (p24_28 model (live 24 rfl) (live 28 rfl)).2

theorem clause172 : Rule2 table 570425344 172 123 :=
  fun model live => (p25_29 model (live 25 rfl) (live 29 rfl)).2

theorem clause173 : Rule2 table 1207959552 173 125 :=
  fun model live => (p27_30 model (live 27 rfl) (live 30 rfl)).2

theorem clause175 : Rule2 table 2415919104 175 127 :=
  fun model live => (p28_31 model (live 28 rfl) (live 31 rfl)).2

theorem clause177 : Rule2 table 4831838208 177 129 :=
  fun model live => (p29_32 model (live 29 rfl) (live 32 rfl)).2

theorem clause178 : Rule2 table 10737418240 178 131 :=
  fun model live => (p31_33 model (live 31 rfl) (live 33 rfl)).2

theorem clause180 : Rule2 table 21474836480 180 133 :=
  fun model live => (p32_34 model (live 32 rfl) (live 34 rfl)).2

theorem clause181 : Rule2 table 51539607552 181 135 :=
  fun model live => (p34_35 model (live 34 rfl) (live 35 rfl)).2

theorem clause182 : Rule2 table 6 182 137 :=
  fun model live => (p1_2 model (live 1 rfl) (live 2 rfl)).2

theorem clause183 : Rule2 table 130 183 91 :=
  fun model live => (p1_7 model (live 1 rfl) (live 7 rfl)).2

theorem clause184 : Rule2 table 12 184 139 :=
  fun model live => (p2_3 model (live 2 rfl) (live 3 rfl)).2

theorem clause185 : Rule2 table 260 185 93 :=
  fun model live => (p2_8 model (live 2 rfl) (live 8 rfl)).2

theorem clause186 : Rule2 table 24 186 141 :=
  fun model live => (p3_4 model (live 3 rfl) (live 4 rfl)).2

theorem clause187 : Rule2 table 520 187 95 :=
  fun model live => (p3_9 model (live 3 rfl) (live 9 rfl)).2

theorem clause188 : Rule2 table 48 188 143 :=
  fun model live => (p4_5 model (live 4 rfl) (live 5 rfl)).2

theorem clause189 : Rule2 table 1040 189 97 :=
  fun model live => (p4_10 model (live 4 rfl) (live 10 rfl)).2

theorem clause190 : Rule2 table 192 190 144 :=
  fun model live => (p6_7 model (live 6 rfl) (live 7 rfl)).2

theorem clause191 : Rule2 table 2112 191 98 :=
  fun model live => (p6_11 model (live 6 rfl) (live 11 rfl)).2

theorem clause192 : Rule2 table 384 192 146 :=
  fun model live => (p7_8 model (live 7 rfl) (live 8 rfl)).2

theorem clause193 : Rule2 table 4224 193 100 :=
  fun model live => (p7_12 model (live 7 rfl) (live 12 rfl)).2

theorem clause194 : Rule2 table 768 194 148 :=
  fun model live => (p8_9 model (live 8 rfl) (live 9 rfl)).2

theorem clause195 : Rule2 table 8448 195 102 :=
  fun model live => (p8_13 model (live 8 rfl) (live 13 rfl)).2

theorem clause196 : Rule2 table 1536 196 150 :=
  fun model live => (p9_10 model (live 9 rfl) (live 10 rfl)).2

theorem clause197 : Rule2 table 16896 197 104 :=
  fun model live => (p9_14 model (live 9 rfl) (live 14 rfl)).2

theorem clause198 : Rule2 table 6144 198 152 :=
  fun model live => (p11_12 model (live 11 rfl) (live 12 rfl)).2

theorem clause199 : Rule2 table 34816 199 106 :=
  fun model live => (p11_15 model (live 11 rfl) (live 15 rfl)).2

theorem clause200 : Rule2 table 12288 200 154 :=
  fun model live => (p12_13 model (live 12 rfl) (live 13 rfl)).2

theorem clause201 : Rule2 table 69632 201 108 :=
  fun model live => (p12_16 model (live 12 rfl) (live 16 rfl)).2

theorem clause202 : Rule2 table 24576 202 156 :=
  fun model live => (p13_14 model (live 13 rfl) (live 14 rfl)).2

theorem clause203 : Rule2 table 139264 203 110 :=
  fun model live => (p13_17 model (live 13 rfl) (live 17 rfl)).2

theorem clause204 : Rule2 table 98304 204 158 :=
  fun model live => (p15_16 model (live 15 rfl) (live 16 rfl)).2

theorem clause205 : Rule2 table 294912 205 112 :=
  fun model live => (p15_18 model (live 15 rfl) (live 18 rfl)).2

theorem clause206 : Rule2 table 196608 206 160 :=
  fun model live => (p16_17 model (live 16 rfl) (live 17 rfl)).2

theorem clause207 : Rule2 table 589824 207 114 :=
  fun model live => (p16_19 model (live 16 rfl) (live 19 rfl)).2

theorem clause208 : Rule2 table 6291456 208 162 :=
  fun model live => (p21_22 model (live 21 rfl) (live 22 rfl)).2

theorem clause209 : Rule2 table 12582912 209 163 :=
  fun model live => (p22_23 model (live 22 rfl) (live 23 rfl)).2

theorem clause210 : Rule2 table 25165824 210 164 :=
  fun model live => (p23_24 model (live 23 rfl) (live 24 rfl)).2

theorem clause211 : Rule2 table 50331648 211 165 :=
  fun model live => (p24_25 model (live 24 rfl) (live 25 rfl)).2

theorem clause212 : Rule2 table 69206016 212 116 :=
  fun model live => (p21_26 model (live 21 rfl) (live 26 rfl)).2

theorem clause213 : Rule2 table 138412032 213 118 :=
  fun model live => (p22_27 model (live 22 rfl) (live 27 rfl)).2

theorem clause214 : Rule2 table 201326592 214 167 :=
  fun model live => (p26_27 model (live 26 rfl) (live 27 rfl)).2

theorem clause215 : Rule2 table 276824064 215 120 :=
  fun model live => (p23_28 model (live 23 rfl) (live 28 rfl)).2

theorem clause216 : Rule2 table 402653184 216 169 :=
  fun model live => (p27_28 model (live 27 rfl) (live 28 rfl)).2

theorem clause217 : Rule2 table 553648128 217 122 :=
  fun model live => (p24_29 model (live 24 rfl) (live 29 rfl)).2

theorem clause218 : Rule2 table 805306368 218 171 :=
  fun model live => (p28_29 model (live 28 rfl) (live 29 rfl)).2

theorem clause219 : Rule2 table 1140850688 219 124 :=
  fun model live => (p26_30 model (live 26 rfl) (live 30 rfl)).2

theorem clause220 : Rule2 table 2281701376 220 126 :=
  fun model live => (p27_31 model (live 27 rfl) (live 31 rfl)).2

theorem clause221 : Rule2 table 3221225472 221 174 :=
  fun model live => (p30_31 model (live 30 rfl) (live 31 rfl)).2

theorem clause222 : Rule2 table 4563402752 222 128 :=
  fun model live => (p28_32 model (live 28 rfl) (live 32 rfl)).2

theorem clause223 : Rule2 table 6442450944 223 176 :=
  fun model live => (p31_32 model (live 31 rfl) (live 32 rfl)).2

theorem clause224 : Rule2 table 9663676416 224 130 :=
  fun model live => (p30_33 model (live 30 rfl) (live 33 rfl)).2

theorem clause225 : Rule2 table 19327352832 225 132 :=
  fun model live => (p31_34 model (live 31 rfl) (live 34 rfl)).2

theorem clause226 : Rule2 table 25769803776 226 179 :=
  fun model live => (p33_34 model (live 33 rfl) (live 34 rfl)).2

theorem clause227 : Rule2 table 42949672960 227 134 :=
  fun model live => (p33_35 model (live 33 rfl) (live 35 rfl)).2

theorem clause228 : Rule1 table 2097216 228 :=
  fun model live => (p6_21 model (live 6 rfl) (live 21 rfl)).1

theorem clause229 : Rule1 table 4194432 229 :=
  fun model live => (p7_22 model (live 7 rfl) (live 22 rfl)).1

theorem clause230 : Rule1 table 8388864 230 :=
  fun model live => (p8_23 model (live 8 rfl) (live 23 rfl)).1

theorem clause231 : Rule1 table 16777728 231 :=
  fun model live => (p9_24 model (live 9 rfl) (live 24 rfl)).1

theorem clause232 : Rule1 table 33555456 232 :=
  fun model live => (p10_25 model (live 10 rfl) (live 25 rfl)).1

theorem clause233 : Rule1 table 67110912 233 :=
  fun model live => (p11_26 model (live 11 rfl) (live 26 rfl)).1

theorem clause234 : Rule1 table 134221824 234 :=
  fun model live => (p12_27 model (live 12 rfl) (live 27 rfl)).1

theorem clause235 : Rule1 table 268443648 235 :=
  fun model live => (p13_28 model (live 13 rfl) (live 28 rfl)).1

theorem clause236 : Rule1 table 536887296 236 :=
  fun model live => (p14_29 model (live 14 rfl) (live 29 rfl)).1

theorem clause237 : Rule1 table 1073774592 237 :=
  fun model live => (p15_30 model (live 15 rfl) (live 30 rfl)).1

theorem clause238 : Rule1 table 2147549184 238 :=
  fun model live => (p16_31 model (live 16 rfl) (live 31 rfl)).1

theorem clause239 : Rule1 table 4295098368 239 :=
  fun model live => (p17_32 model (live 17 rfl) (live 32 rfl)).1

theorem clause240 : Rule1 table 8590196736 240 :=
  fun model live => (p18_33 model (live 18 rfl) (live 33 rfl)).1

theorem clause241 : Rule1 table 17180393472 241 :=
  fun model live => (p19_34 model (live 19 rfl) (live 34 rfl)).1

theorem clause242 : Rule1 table 34360786944 242 :=
  fun model live => (p20_35 model (live 20 rfl) (live 35 rfl)).1

theorem clause243 : Rule1 table 2097154 243 :=
  fun model live => (p1_21 model (live 1 rfl) (live 21 rfl)).1

theorem clause244 : Rule1 table 4194308 244 :=
  fun model live => (p2_22 model (live 2 rfl) (live 22 rfl)).1

theorem clause245 : Rule1 table 8388616 245 :=
  fun model live => (p3_23 model (live 3 rfl) (live 23 rfl)).1

theorem clause246 : Rule1 table 16777232 246 :=
  fun model live => (p4_24 model (live 4 rfl) (live 24 rfl)).1

theorem clause247 : Rule1 table 33554464 247 :=
  fun model live => (p5_25 model (live 5 rfl) (live 25 rfl)).1

theorem clause248 : Rule1 table 67108992 248 :=
  fun model live => (p7_26 model (live 7 rfl) (live 26 rfl)).1

theorem clause249 : Rule1 table 134217984 249 :=
  fun model live => (p8_27 model (live 8 rfl) (live 27 rfl)).1

theorem clause250 : Rule1 table 268435968 250 :=
  fun model live => (p9_28 model (live 9 rfl) (live 28 rfl)).1

theorem clause251 : Rule1 table 536871936 251 :=
  fun model live => (p10_29 model (live 10 rfl) (live 29 rfl)).1

theorem clause252 : Rule1 table 1073745920 252 :=
  fun model live => (p12_30 model (live 12 rfl) (live 30 rfl)).1

theorem clause253 : Rule1 table 2147491840 253 :=
  fun model live => (p13_31 model (live 13 rfl) (live 31 rfl)).1

theorem clause254 : Rule1 table 4294983680 254 :=
  fun model live => (p14_32 model (live 14 rfl) (live 32 rfl)).1

theorem clause255 : Rule1 table 8590000128 255 :=
  fun model live => (p16_33 model (live 16 rfl) (live 33 rfl)).1

theorem clause256 : Rule1 table 17180000256 256 :=
  fun model live => (p17_34 model (live 17 rfl) (live 34 rfl)).1

theorem clause257 : Rule1 table 34360262656 257 :=
  fun model live => (p19_35 model (live 19 rfl) (live 35 rfl)).1

theorem clause258 : Rule1 table 2097153 258 :=
  fun model live => (p0_21 model (live 0 rfl) (live 21 rfl)).1

theorem clause259 : Rule1 table 4194306 259 :=
  fun model live => (p1_22 model (live 1 rfl) (live 22 rfl)).1

theorem clause260 : Rule1 table 8388612 260 :=
  fun model live => (p2_23 model (live 2 rfl) (live 23 rfl)).1

theorem clause261 : Rule1 table 16777224 261 :=
  fun model live => (p3_24 model (live 3 rfl) (live 24 rfl)).1

theorem clause262 : Rule1 table 33554448 262 :=
  fun model live => (p4_25 model (live 4 rfl) (live 25 rfl)).1

theorem clause263 : Rule1 table 67108928 263 :=
  fun model live => (p6_26 model (live 6 rfl) (live 26 rfl)).1

theorem clause264 : Rule1 table 134217856 264 :=
  fun model live => (p7_27 model (live 7 rfl) (live 27 rfl)).1

theorem clause265 : Rule1 table 268435712 265 :=
  fun model live => (p8_28 model (live 8 rfl) (live 28 rfl)).1

theorem clause266 : Rule1 table 536871424 266 :=
  fun model live => (p9_29 model (live 9 rfl) (live 29 rfl)).1

theorem clause267 : Rule1 table 1073743872 267 :=
  fun model live => (p11_30 model (live 11 rfl) (live 30 rfl)).1

theorem clause268 : Rule1 table 2147487744 268 :=
  fun model live => (p12_31 model (live 12 rfl) (live 31 rfl)).1

theorem clause269 : Rule1 table 4294975488 269 :=
  fun model live => (p13_32 model (live 13 rfl) (live 32 rfl)).1

theorem clause270 : Rule1 table 8589967360 270 :=
  fun model live => (p15_33 model (live 15 rfl) (live 33 rfl)).1

theorem clause271 : Rule1 table 17179934720 271 :=
  fun model live => (p16_34 model (live 16 rfl) (live 34 rfl)).1

theorem clause272 : Rule1 table 34360000512 272 :=
  fun model live => (p18_35 model (live 18 rfl) (live 35 rfl)).1

theorem clause273 : Rule2 table 67108866 273 274 :=
  fun model live => (r1_26 model (live 1 rfl) (live 26 rfl))

theorem clause275 : Rule2 table 134217732 275 276 :=
  fun model live => (r2_27 model (live 2 rfl) (live 27 rfl))

theorem clause277 : Rule2 table 268435464 277 278 :=
  fun model live => (r3_28 model (live 3 rfl) (live 28 rfl))

theorem clause279 : Rule2 table 536870928 279 280 :=
  fun model live => (r4_29 model (live 4 rfl) (live 29 rfl))

theorem clause281 : Rule2 table 1073741952 281 282 :=
  fun model live => (r7_30 model (live 7 rfl) (live 30 rfl))

theorem clause283 : Rule2 table 2147483904 283 284 :=
  fun model live => (r8_31 model (live 8 rfl) (live 31 rfl))

theorem clause285 : Rule2 table 4294967808 285 286 :=
  fun model live => (r9_32 model (live 9 rfl) (live 32 rfl))

theorem clause287 : Rule2 table 8589938688 287 288 :=
  fun model live => (r12_33 model (live 12 rfl) (live 33 rfl))

theorem clause289 : Rule2 table 17179877376 289 290 :=
  fun model live => (r13_34 model (live 13 rfl) (live 34 rfl))

theorem clause291 : Rule2 table 34359803904 291 292 :=
  fun model live => (r16_35 model (live 16 rfl) (live 35 rfl))

theorem clause293 : Rule2 table 4194368 293 294 :=
  fun model live => (r6_22 model (live 6 rfl) (live 22 rfl))

theorem clause295 : Rule2 table 8388736 295 296 :=
  fun model live => (r7_23 model (live 7 rfl) (live 23 rfl))

theorem clause297 : Rule2 table 16777472 297 298 :=
  fun model live => (r8_24 model (live 8 rfl) (live 24 rfl))

theorem clause299 : Rule2 table 33554944 299 300 :=
  fun model live => (r9_25 model (live 9 rfl) (live 25 rfl))

theorem clause301 : Rule2 table 134219776 301 302 :=
  fun model live => (r11_27 model (live 11 rfl) (live 27 rfl))

theorem clause303 : Rule2 table 268439552 303 304 :=
  fun model live => (r12_28 model (live 12 rfl) (live 28 rfl))

theorem clause305 : Rule2 table 536879104 305 306 :=
  fun model live => (r13_29 model (live 13 rfl) (live 29 rfl))

theorem clause307 : Rule2 table 2147516416 307 308 :=
  fun model live => (r15_31 model (live 15 rfl) (live 31 rfl))

theorem clause309 : Rule2 table 4295032832 309 310 :=
  fun model live => (r16_32 model (live 16 rfl) (live 32 rfl))

theorem clause311 : Rule2 table 17180131328 311 312 :=
  fun model live => (r18_34 model (live 18 rfl) (live 34 rfl))

theorem clause313 : Rule2 table 2097280 313 314 :=
  fun model live => (r7_21 model (live 7 rfl) (live 21 rfl))

theorem clause315 : Rule2 table 4194560 315 316 :=
  fun model live => (r8_22 model (live 8 rfl) (live 22 rfl))

theorem clause317 : Rule2 table 8389120 317 318 :=
  fun model live => (r9_23 model (live 9 rfl) (live 23 rfl))

theorem clause319 : Rule2 table 16778240 319 320 :=
  fun model live => (r10_24 model (live 10 rfl) (live 24 rfl))

theorem clause321 : Rule2 table 67112960 321 322 :=
  fun model live => (r12_26 model (live 12 rfl) (live 26 rfl))

theorem clause323 : Rule2 table 134225920 323 324 :=
  fun model live => (r13_27 model (live 13 rfl) (live 27 rfl))

theorem clause325 : Rule2 table 268451840 325 326 :=
  fun model live => (r14_28 model (live 14 rfl) (live 28 rfl))

theorem clause327 : Rule2 table 1073807360 327 328 :=
  fun model live => (r16_30 model (live 16 rfl) (live 30 rfl))

theorem clause329 : Rule2 table 2147614720 329 330 :=
  fun model live => (r17_31 model (live 17 rfl) (live 31 rfl))

theorem clause331 : Rule2 table 8590458880 331 332 :=
  fun model live => (r19_33 model (live 19 rfl) (live 33 rfl))

theorem clause333 : Rule2 table 268443648 333 334 :=
  fun model live => (q13_28 model (live 13 rfl) (live 28 rfl)).2

theorem clause335 : Rule2 table 134217984 335 336 :=
  fun model live => (q8_27 model (live 8 rfl) (live 27 rfl)).2

theorem clause337 : Rule2 table 1073745920 337 338 :=
  fun model live => (q12_30 model (live 12 rfl) (live 30 rfl)).2

theorem clause339 : Rule2 table 2147491840 339 340 :=
  fun model live => (q13_31 model (live 13 rfl) (live 31 rfl)).2

theorem clause341 : Rule2 table 268435712 341 342 :=
  fun model live => (q8_28 model (live 8 rfl) (live 28 rfl)).2

theorem clause343 : Rule2 table 17179934720 343 344 :=
  fun model live => (q16_34 model (live 16 rfl) (live 34 rfl)).2

theorem clause359 : Rule4 table 73728 359 505 348 494 :=
  fun model live => (r13_16 model (live 13 rfl) (live 16 rfl)).1

theorem clause362 : Rule4 table 51539607552 362 508 352 498 :=
  fun model live => (r34_35 model (live 34 rfl) (live 35 rfl)).1

theorem clause363 : Rule4 table 6 363 509 353 499 :=
  fun model live => (r1_2 model (live 1 rfl) (live 2 rfl)).1

theorem clause364 : Rule4 table 12 364 510 354 500 :=
  fun model live => (r2_3 model (live 2 rfl) (live 3 rfl)).1

theorem clause365 : Rule4 table 24 365 511 355 501 :=
  fun model live => (r3_4 model (live 3 rfl) (live 4 rfl)).1

theorem clause366 : Rule4 table 2112 366 512 345 491 :=
  fun model live => (r6_11 model (live 6 rfl) (live 11 rfl)).1

theorem clause367 : Rule4 table 384 367 513 356 502 :=
  fun model live => (r7_8 model (live 7 rfl) (live 8 rfl)).1

theorem clause368 : Rule4 table 4224 368 514 346 492 :=
  fun model live => (r7_12 model (live 7 rfl) (live 12 rfl)).1

theorem clause369 : Rule4 table 6144 369 515 357 503 :=
  fun model live => (r11_12 model (live 11 rfl) (live 12 rfl)).1

theorem clause370 : Rule4 table 12288 370 516 358 504 :=
  fun model live => (r12_13 model (live 12 rfl) (live 13 rfl)).1

theorem clause371 : Rule4 table 69632 371 517 347 493 :=
  fun model live => (r12_16 model (live 12 rfl) (live 16 rfl)).1

theorem clause372 : Rule4 table 24576 372 518 360 506 :=
  fun model live => (r13_14 model (live 13 rfl) (live 14 rfl)).1

theorem clause373 : Rule4 table 69206016 373 519 349 495 :=
  fun model live => (r21_26 model (live 21 rfl) (live 26 rfl)).1

theorem clause374 : Rule4 table 805306368 374 520 361 507 :=
  fun model live => (r28_29 model (live 28 rfl) (live 29 rfl)).1

theorem clause375 : Rule4 table 2281701376 375 521 350 496 :=
  fun model live => (r27_31 model (live 27 rfl) (live 31 rfl)).1

theorem clause376 : Rule4 table 42949672960 376 522 351 497 :=
  fun model live => (r33_35 model (live 33 rfl) (live 35 rfl)).1

theorem clause416 : Rule4 table 132 416 562 378 524 :=
  fun model live => (r2_7 model (live 2 rfl) (live 7 rfl)).2

theorem clause418 : Rule4 table 264 418 564 380 526 :=
  fun model live => (r3_8 model (live 3 rfl) (live 8 rfl)).2

theorem clause420 : Rule4 table 528 420 566 382 528 :=
  fun model live => (r4_9 model (live 4 rfl) (live 9 rfl)).2

theorem clause422 : Rule4 table 2176 422 568 384 530 :=
  fun model live => (r7_11 model (live 7 rfl) (live 11 rfl)).2

theorem clause424 : Rule4 table 4352 424 570 386 532 :=
  fun model live => (r8_12 model (live 8 rfl) (live 12 rfl)).2

theorem clause426 : Rule4 table 8704 426 572 388 534 :=
  fun model live => (r9_13 model (live 9 rfl) (live 13 rfl)).2

theorem clause428 : Rule4 table 17408 428 574 390 536 :=
  fun model live => (r10_14 model (live 10 rfl) (live 14 rfl)).2

theorem clause430 : Rule4 table 36864 430 576 392 538 :=
  fun model live => (r12_15 model (live 12 rfl) (live 15 rfl)).2

theorem clause432 : Rule4 table 73728 432 578 394 540 :=
  fun model live => (r13_16 model (live 13 rfl) (live 16 rfl)).2

theorem clause434 : Rule4 table 147456 434 580 395 541 :=
  fun model live => (r14_17 model (live 14 rfl) (live 17 rfl)).2

theorem clause436 : Rule4 table 327680 436 582 397 543 :=
  fun model live => (r16_18 model (live 16 rfl) (live 18 rfl)).2

theorem clause439 : Rule4 table 71303168 439 585 398 544 :=
  fun model live => (r22_26 model (live 22 rfl) (live 26 rfl)).2

theorem clause441 : Rule4 table 142606336 441 587 400 546 :=
  fun model live => (r23_27 model (live 23 rfl) (live 27 rfl)).2

theorem clause443 : Rule4 table 285212672 443 589 402 548 :=
  fun model live => (r24_28 model (live 24 rfl) (live 28 rfl)).2

theorem clause445 : Rule4 table 1207959552 445 591 405 551 :=
  fun model live => (r27_30 model (live 27 rfl) (live 30 rfl)).2

theorem clause447 : Rule4 table 2415919104 447 593 407 553 :=
  fun model live => (r28_31 model (live 28 rfl) (live 31 rfl)).2

theorem clause449 : Rule4 table 4831838208 449 595 409 555 :=
  fun model live => (r29_32 model (live 29 rfl) (live 32 rfl)).2

theorem clause450 : Rule4 table 10737418240 450 596 411 557 :=
  fun model live => (r31_33 model (live 31 rfl) (live 33 rfl)).2

theorem clause452 : Rule4 table 21474836480 452 598 413 559 :=
  fun model live => (r32_34 model (live 32 rfl) (live 34 rfl)).2

theorem clause453 : Rule4 table 51539607552 453 599 414 560 :=
  fun model live => (r34_35 model (live 34 rfl) (live 35 rfl)).2

theorem clause454 : Rule4 table 6 454 600 415 561 :=
  fun model live => (r1_2 model (live 1 rfl) (live 2 rfl)).2

theorem clause455 : Rule4 table 130 455 601 377 523 :=
  fun model live => (r1_7 model (live 1 rfl) (live 7 rfl)).2

theorem clause456 : Rule4 table 12 456 602 417 563 :=
  fun model live => (r2_3 model (live 2 rfl) (live 3 rfl)).2

theorem clause457 : Rule4 table 260 457 603 379 525 :=
  fun model live => (r2_8 model (live 2 rfl) (live 8 rfl)).2

theorem clause458 : Rule4 table 24 458 604 419 565 :=
  fun model live => (r3_4 model (live 3 rfl) (live 4 rfl)).2

theorem clause459 : Rule4 table 520 459 605 381 527 :=
  fun model live => (r3_9 model (live 3 rfl) (live 9 rfl)).2

theorem clause460 : Rule4 table 192 460 606 421 567 :=
  fun model live => (r6_7 model (live 6 rfl) (live 7 rfl)).2

theorem clause461 : Rule4 table 2112 461 607 383 529 :=
  fun model live => (r6_11 model (live 6 rfl) (live 11 rfl)).2

theorem clause462 : Rule4 table 384 462 608 423 569 :=
  fun model live => (r7_8 model (live 7 rfl) (live 8 rfl)).2

theorem clause463 : Rule4 table 4224 463 609 385 531 :=
  fun model live => (r7_12 model (live 7 rfl) (live 12 rfl)).2

theorem clause464 : Rule4 table 768 464 610 425 571 :=
  fun model live => (r8_9 model (live 8 rfl) (live 9 rfl)).2

theorem clause465 : Rule4 table 8448 465 611 387 533 :=
  fun model live => (r8_13 model (live 8 rfl) (live 13 rfl)).2

theorem clause466 : Rule4 table 1536 466 612 427 573 :=
  fun model live => (r9_10 model (live 9 rfl) (live 10 rfl)).2

theorem clause467 : Rule4 table 16896 467 613 389 535 :=
  fun model live => (r9_14 model (live 9 rfl) (live 14 rfl)).2

theorem clause468 : Rule4 table 6144 468 614 429 575 :=
  fun model live => (r11_12 model (live 11 rfl) (live 12 rfl)).2

theorem clause469 : Rule4 table 34816 469 615 391 537 :=
  fun model live => (r11_15 model (live 11 rfl) (live 15 rfl)).2

theorem clause470 : Rule4 table 12288 470 616 431 577 :=
  fun model live => (r12_13 model (live 12 rfl) (live 13 rfl)).2

theorem clause471 : Rule4 table 69632 471 617 393 539 :=
  fun model live => (r12_16 model (live 12 rfl) (live 16 rfl)).2

theorem clause472 : Rule4 table 24576 472 618 433 579 :=
  fun model live => (r13_14 model (live 13 rfl) (live 14 rfl)).2

theorem clause473 : Rule4 table 98304 473 619 435 581 :=
  fun model live => (r15_16 model (live 15 rfl) (live 16 rfl)).2

theorem clause474 : Rule4 table 294912 474 620 396 542 :=
  fun model live => (r15_18 model (live 15 rfl) (live 18 rfl)).2

theorem clause475 : Rule4 table 12582912 475 621 437 583 :=
  fun model live => (r22_23 model (live 22 rfl) (live 23 rfl)).2

theorem clause476 : Rule4 table 25165824 476 622 438 584 :=
  fun model live => (r23_24 model (live 23 rfl) (live 24 rfl)).2

theorem clause477 : Rule4 table 138412032 477 623 399 545 :=
  fun model live => (r22_27 model (live 22 rfl) (live 27 rfl)).2

theorem clause478 : Rule4 table 201326592 478 624 440 586 :=
  fun model live => (r26_27 model (live 26 rfl) (live 27 rfl)).2

theorem clause479 : Rule4 table 276824064 479 625 401 547 :=
  fun model live => (r23_28 model (live 23 rfl) (live 28 rfl)).2

theorem clause480 : Rule4 table 402653184 480 626 442 588 :=
  fun model live => (r27_28 model (live 27 rfl) (live 28 rfl)).2

theorem clause481 : Rule4 table 553648128 481 627 403 549 :=
  fun model live => (r24_29 model (live 24 rfl) (live 29 rfl)).2

theorem clause482 : Rule4 table 805306368 482 628 444 590 :=
  fun model live => (r28_29 model (live 28 rfl) (live 29 rfl)).2

theorem clause483 : Rule4 table 1140850688 483 629 404 550 :=
  fun model live => (r26_30 model (live 26 rfl) (live 30 rfl)).2

theorem clause484 : Rule4 table 2281701376 484 630 406 552 :=
  fun model live => (r27_31 model (live 27 rfl) (live 31 rfl)).2

theorem clause485 : Rule4 table 3221225472 485 631 446 592 :=
  fun model live => (r30_31 model (live 30 rfl) (live 31 rfl)).2

theorem clause486 : Rule4 table 4563402752 486 632 408 554 :=
  fun model live => (r28_32 model (live 28 rfl) (live 32 rfl)).2

theorem clause487 : Rule4 table 6442450944 487 633 448 594 :=
  fun model live => (r31_32 model (live 31 rfl) (live 32 rfl)).2

theorem clause488 : Rule4 table 9663676416 488 634 410 556 :=
  fun model live => (r30_33 model (live 30 rfl) (live 33 rfl)).2

theorem clause489 : Rule4 table 19327352832 489 635 412 558 :=
  fun model live => (r31_34 model (live 31 rfl) (live 34 rfl)).2

theorem clause490 : Rule4 table 25769803776 490 636 451 597 :=
  fun model live => (r33_34 model (live 33 rfl) (live 34 rfl)).2

theorem clause637 : Rule1 table 65 637 :=
  fun model live => (p0_6 model (live 0 rfl) (live 6 rfl)).1

theorem clause638 : Rule1 table 67108866 638 :=
  fun model live => (p1_26 model (live 1 rfl) (live 26 rfl))

theorem clause639 : Rule1 table 66 639 :=
  fun model live => (p1_6 model (live 1 rfl) (live 6 rfl)).1

theorem clause640 : Rule1 table 130 640 :=
  fun model live => (p1_7 model (live 1 rfl) (live 7 rfl)).1

theorem clause641 : Rule1 table 134217732 641 :=
  fun model live => (p2_27 model (live 2 rfl) (live 27 rfl))

theorem clause642 : Rule1 table 132 642 :=
  fun model live => (p2_7 model (live 2 rfl) (live 7 rfl)).1

theorem clause643 : Rule1 table 260 643 :=
  fun model live => (p2_8 model (live 2 rfl) (live 8 rfl)).1

theorem clause644 : Rule1 table 268435464 644 :=
  fun model live => (p3_28 model (live 3 rfl) (live 28 rfl))

theorem clause645 : Rule1 table 264 645 :=
  fun model live => (p3_8 model (live 3 rfl) (live 8 rfl)).1

theorem clause646 : Rule1 table 520 646 :=
  fun model live => (p3_9 model (live 3 rfl) (live 9 rfl)).1

theorem clause647 : Rule1 table 536870928 647 :=
  fun model live => (p4_29 model (live 4 rfl) (live 29 rfl))

theorem clause648 : Rule1 table 528 648 :=
  fun model live => (p4_9 model (live 4 rfl) (live 9 rfl)).1

theorem clause649 : Rule1 table 1040 649 :=
  fun model live => (p4_10 model (live 4 rfl) (live 10 rfl)).1

theorem clause650 : Rule1 table 1056 650 :=
  fun model live => (p5_10 model (live 5 rfl) (live 10 rfl)).1

theorem clause651 : Rule1 table 2112 651 :=
  fun model live => (p6_11 model (live 6 rfl) (live 11 rfl)).1

theorem clause652 : Rule1 table 1073741952 652 :=
  fun model live => (p7_30 model (live 7 rfl) (live 30 rfl))

theorem clause653 : Rule1 table 2176 653 :=
  fun model live => (p7_11 model (live 7 rfl) (live 11 rfl)).1

theorem clause654 : Rule1 table 4224 654 :=
  fun model live => (p7_12 model (live 7 rfl) (live 12 rfl)).1

theorem clause655 : Rule1 table 2147483904 655 :=
  fun model live => (p8_31 model (live 8 rfl) (live 31 rfl))

theorem clause656 : Rule1 table 4352 656 :=
  fun model live => (p8_12 model (live 8 rfl) (live 12 rfl)).1

theorem clause657 : Rule1 table 8448 657 :=
  fun model live => (p8_13 model (live 8 rfl) (live 13 rfl)).1

theorem clause658 : Rule1 table 4294967808 658 :=
  fun model live => (p9_32 model (live 9 rfl) (live 32 rfl))

theorem clause659 : Rule1 table 8704 659 :=
  fun model live => (p9_13 model (live 9 rfl) (live 13 rfl)).1

theorem clause660 : Rule1 table 16896 660 :=
  fun model live => (p9_14 model (live 9 rfl) (live 14 rfl)).1

theorem clause661 : Rule1 table 17408 661 :=
  fun model live => (p10_14 model (live 10 rfl) (live 14 rfl)).1

theorem clause662 : Rule1 table 34816 662 :=
  fun model live => (p11_15 model (live 11 rfl) (live 15 rfl)).1

theorem clause663 : Rule1 table 8589938688 663 :=
  fun model live => (p12_33 model (live 12 rfl) (live 33 rfl))

theorem clause664 : Rule1 table 36864 664 :=
  fun model live => (p12_15 model (live 12 rfl) (live 15 rfl)).1

theorem clause665 : Rule1 table 69632 665 :=
  fun model live => (p12_16 model (live 12 rfl) (live 16 rfl)).1

theorem clause666 : Rule1 table 17179877376 666 :=
  fun model live => (p13_34 model (live 13 rfl) (live 34 rfl))

theorem clause667 : Rule1 table 73728 667 :=
  fun model live => (p13_16 model (live 13 rfl) (live 16 rfl)).1

theorem clause668 : Rule1 table 139264 668 :=
  fun model live => (p13_17 model (live 13 rfl) (live 17 rfl)).1

theorem clause669 : Rule1 table 147456 669 :=
  fun model live => (p14_17 model (live 14 rfl) (live 17 rfl)).1

theorem clause670 : Rule1 table 294912 670 :=
  fun model live => (p15_18 model (live 15 rfl) (live 18 rfl)).1

theorem clause671 : Rule1 table 34359803904 671 :=
  fun model live => (p16_35 model (live 16 rfl) (live 35 rfl))

theorem clause672 : Rule1 table 327680 672 :=
  fun model live => (p16_18 model (live 16 rfl) (live 18 rfl)).1

theorem clause673 : Rule1 table 589824 673 :=
  fun model live => (p16_19 model (live 16 rfl) (live 19 rfl)).1

theorem clause674 : Rule1 table 655360 674 :=
  fun model live => (p17_19 model (live 17 rfl) (live 19 rfl)).1

theorem clause675 : Rule1 table 1310720 675 :=
  fun model live => (p18_20 model (live 18 rfl) (live 20 rfl)).1

theorem clause676 : Rule1 table 1572864 676 :=
  fun model live => (p19_20 model (live 19 rfl) (live 20 rfl)).1

theorem clause677 : Rule1 table 3 677 :=
  fun model live => (p0_1 model (live 0 rfl) (live 1 rfl)).1

theorem clause678 : Rule1 table 6 678 :=
  fun model live => (p1_2 model (live 1 rfl) (live 2 rfl)).1

theorem clause679 : Rule1 table 12 679 :=
  fun model live => (p2_3 model (live 2 rfl) (live 3 rfl)).1

theorem clause680 : Rule1 table 24 680 :=
  fun model live => (p3_4 model (live 3 rfl) (live 4 rfl)).1

theorem clause681 : Rule1 table 48 681 :=
  fun model live => (p4_5 model (live 4 rfl) (live 5 rfl)).1

theorem clause682 : Rule1 table 4194368 682 :=
  fun model live => (p6_22 model (live 6 rfl) (live 22 rfl))

theorem clause683 : Rule1 table 192 683 :=
  fun model live => (p6_7 model (live 6 rfl) (live 7 rfl)).1

theorem clause684 : Rule1 table 8388736 684 :=
  fun model live => (p7_23 model (live 7 rfl) (live 23 rfl))

theorem clause685 : Rule1 table 384 685 :=
  fun model live => (p7_8 model (live 7 rfl) (live 8 rfl)).1

theorem clause686 : Rule1 table 16777472 686 :=
  fun model live => (p8_24 model (live 8 rfl) (live 24 rfl))

theorem clause687 : Rule1 table 768 687 :=
  fun model live => (p8_9 model (live 8 rfl) (live 9 rfl)).1

theorem clause688 : Rule1 table 33554944 688 :=
  fun model live => (p9_25 model (live 9 rfl) (live 25 rfl))

theorem clause689 : Rule1 table 1536 689 :=
  fun model live => (p9_10 model (live 9 rfl) (live 10 rfl)).1

theorem clause690 : Rule1 table 134219776 690 :=
  fun model live => (p11_27 model (live 11 rfl) (live 27 rfl))

theorem clause691 : Rule1 table 6144 691 :=
  fun model live => (p11_12 model (live 11 rfl) (live 12 rfl)).1

theorem clause692 : Rule1 table 268439552 692 :=
  fun model live => (p12_28 model (live 12 rfl) (live 28 rfl))

theorem clause693 : Rule1 table 12288 693 :=
  fun model live => (p12_13 model (live 12 rfl) (live 13 rfl)).1

theorem clause694 : Rule1 table 536879104 694 :=
  fun model live => (p13_29 model (live 13 rfl) (live 29 rfl))

theorem clause695 : Rule1 table 24576 695 :=
  fun model live => (p13_14 model (live 13 rfl) (live 14 rfl)).1

theorem clause696 : Rule1 table 2147516416 696 :=
  fun model live => (p15_31 model (live 15 rfl) (live 31 rfl))

theorem clause697 : Rule1 table 98304 697 :=
  fun model live => (p15_16 model (live 15 rfl) (live 16 rfl)).1

theorem clause698 : Rule1 table 4295032832 698 :=
  fun model live => (p16_32 model (live 16 rfl) (live 32 rfl))

theorem clause699 : Rule1 table 196608 699 :=
  fun model live => (p16_17 model (live 16 rfl) (live 17 rfl)).1

theorem clause700 : Rule1 table 17180131328 700 :=
  fun model live => (p18_34 model (live 18 rfl) (live 34 rfl))

theorem clause701 : Rule1 table 786432 701 :=
  fun model live => (p18_19 model (live 18 rfl) (live 19 rfl)).1

theorem clause702 : Rule1 table 71303168 702 :=
  fun model live => (p22_26 model (live 22 rfl) (live 26 rfl)).1

theorem clause703 : Rule1 table 142606336 703 :=
  fun model live => (p23_27 model (live 23 rfl) (live 27 rfl)).1

theorem clause704 : Rule1 table 285212672 704 :=
  fun model live => (p24_28 model (live 24 rfl) (live 28 rfl)).1

theorem clause705 : Rule1 table 570425344 705 :=
  fun model live => (p25_29 model (live 25 rfl) (live 29 rfl)).1

theorem clause706 : Rule1 table 1207959552 706 :=
  fun model live => (p27_30 model (live 27 rfl) (live 30 rfl)).1

theorem clause707 : Rule1 table 2415919104 707 :=
  fun model live => (p28_31 model (live 28 rfl) (live 31 rfl)).1

theorem clause708 : Rule1 table 4831838208 708 :=
  fun model live => (p29_32 model (live 29 rfl) (live 32 rfl)).1

theorem clause709 : Rule1 table 10737418240 709 :=
  fun model live => (p31_33 model (live 31 rfl) (live 33 rfl)).1

theorem clause710 : Rule1 table 21474836480 710 :=
  fun model live => (p32_34 model (live 32 rfl) (live 34 rfl)).1

theorem clause711 : Rule1 table 51539607552 711 :=
  fun model live => (p34_35 model (live 34 rfl) (live 35 rfl)).1

theorem clause712 : Rule1 table 2097280 712 :=
  fun model live => (p7_21 model (live 7 rfl) (live 21 rfl))

theorem clause713 : Rule1 table 4194560 713 :=
  fun model live => (p8_22 model (live 8 rfl) (live 22 rfl))

theorem clause714 : Rule1 table 8389120 714 :=
  fun model live => (p9_23 model (live 9 rfl) (live 23 rfl))

theorem clause715 : Rule1 table 16778240 715 :=
  fun model live => (p10_24 model (live 10 rfl) (live 24 rfl))

theorem clause716 : Rule1 table 67112960 716 :=
  fun model live => (p12_26 model (live 12 rfl) (live 26 rfl))

theorem clause717 : Rule1 table 134225920 717 :=
  fun model live => (p13_27 model (live 13 rfl) (live 27 rfl))

theorem clause718 : Rule1 table 268451840 718 :=
  fun model live => (p14_28 model (live 14 rfl) (live 28 rfl))

theorem clause719 : Rule1 table 1073807360 719 :=
  fun model live => (p16_30 model (live 16 rfl) (live 30 rfl))

theorem clause720 : Rule1 table 2147614720 720 :=
  fun model live => (p17_31 model (live 17 rfl) (live 31 rfl))

theorem clause721 : Rule1 table 8590458880 721 :=
  fun model live => (p19_33 model (live 19 rfl) (live 33 rfl))

theorem clause722 : Rule1 table 69206016 722 :=
  fun model live => (p21_26 model (live 21 rfl) (live 26 rfl)).1

theorem clause723 : Rule1 table 6291456 723 :=
  fun model live => (p21_22 model (live 21 rfl) (live 22 rfl)).1

theorem clause724 : Rule1 table 138412032 724 :=
  fun model live => (p22_27 model (live 22 rfl) (live 27 rfl)).1

theorem clause725 : Rule1 table 12582912 725 :=
  fun model live => (p22_23 model (live 22 rfl) (live 23 rfl)).1

theorem clause726 : Rule1 table 276824064 726 :=
  fun model live => (p23_28 model (live 23 rfl) (live 28 rfl)).1

theorem clause727 : Rule1 table 25165824 727 :=
  fun model live => (p23_24 model (live 23 rfl) (live 24 rfl)).1

theorem clause728 : Rule1 table 553648128 728 :=
  fun model live => (p24_29 model (live 24 rfl) (live 29 rfl)).1

theorem clause729 : Rule1 table 50331648 729 :=
  fun model live => (p24_25 model (live 24 rfl) (live 25 rfl)).1

theorem clause730 : Rule1 table 1140850688 730 :=
  fun model live => (p26_30 model (live 26 rfl) (live 30 rfl)).1

theorem clause731 : Rule1 table 201326592 731 :=
  fun model live => (p26_27 model (live 26 rfl) (live 27 rfl)).1

theorem clause732 : Rule1 table 2281701376 732 :=
  fun model live => (p27_31 model (live 27 rfl) (live 31 rfl)).1

theorem clause733 : Rule1 table 402653184 733 :=
  fun model live => (p27_28 model (live 27 rfl) (live 28 rfl)).1

theorem clause734 : Rule1 table 4563402752 734 :=
  fun model live => (p28_32 model (live 28 rfl) (live 32 rfl)).1

theorem clause735 : Rule1 table 805306368 735 :=
  fun model live => (p28_29 model (live 28 rfl) (live 29 rfl)).1

theorem clause736 : Rule1 table 9663676416 736 :=
  fun model live => (p30_33 model (live 30 rfl) (live 33 rfl)).1

theorem clause737 : Rule1 table 3221225472 737 :=
  fun model live => (p30_31 model (live 30 rfl) (live 31 rfl)).1

theorem clause738 : Rule1 table 19327352832 738 :=
  fun model live => (p31_34 model (live 31 rfl) (live 34 rfl)).1

theorem clause739 : Rule1 table 6442450944 739 :=
  fun model live => (p31_32 model (live 31 rfl) (live 32 rfl)).1

theorem clause740 : Rule1 table 42949672960 740 :=
  fun model live => (p33_35 model (live 33 rfl) (live 35 rfl)).1

theorem clause741 : Rule1 table 25769803776 741 :=
  fun model live => (p33_34 model (live 33 rfl) (live 34 rfl)).1

end K27

/-! ## Gates -/

namespace K27

set_option maxRecDepth 4096
set_option maxHeartbeats 1500000

def gate0 := take2 clause0
def gate2 := take2 clause2
def gate4 := take2 clause4
def gate6 := take2 clause6
def gate8 := take2 clause8
def gate10 := take2 clause10
def gate12 := take2 clause12
def gate14 := take2 clause14
def gate16 := take2 clause16
def gate18 := take2 clause18
def gate20 := take2 clause20
def gate22 := take2 clause22
def gate24 := take2 clause24
def gate26 := take2 clause26
def gate28 := take2 clause28
def gate30 := take2 clause30
def gate32 := take2 clause32
def gate34 := take2 clause34
def gate36 := take2 clause36
def gate38 := take2 clause38
def gate40 := take2 clause40
def gate42 := take2 clause42
def gate44 := take2 clause44
def gate46 := take2 clause46
def gate48 := take2 clause48
def gate50 := take2 clause50
def gate52 := take2 clause52
def gate54 := take2 clause54
def gate56 := take2 clause56
def gate58 := take2 clause58
def gate60 := take2 clause60
def gate62 := take2 clause62
def gate64 := take2 clause64
def gate66 := take2 clause66
def gate68 := take2 clause68
def gate70 := take2 clause70
def gate72 := take2 clause72
def gate74 := take2 clause74
def gate76 := take2 clause76
def gate78 := take2 clause78
def gate80 := take2 clause80
def gate82 := take2 clause82
def gate84 := take2 clause84
def gate86 := take2 clause86
def gate88 := take2 clause88
def gate136 := take2 clause136
def gate138 := take2 clause138
def gate140 := take2 clause140
def gate142 := take2 clause142
def gate145 := take2 clause145
def gate147 := take2 clause147
def gate149 := take2 clause149
def gate151 := take2 clause151
def gate153 := take2 clause153
def gate155 := take2 clause155
def gate157 := take2 clause157
def gate159 := take2 clause159
def gate161 := take2 clause161
def gate166 := take2 clause166
def gate168 := take2 clause168
def gate170 := take2 clause170
def gate172 := take2 clause172
def gate173 := take2 clause173
def gate175 := take2 clause175
def gate177 := take2 clause177
def gate178 := take2 clause178
def gate180 := take2 clause180
def gate181 := take2 clause181
def gate182 := take2 clause182
def gate183 := take2 clause183
def gate184 := take2 clause184
def gate185 := take2 clause185
def gate186 := take2 clause186
def gate187 := take2 clause187
def gate188 := take2 clause188
def gate189 := take2 clause189
def gate190 := take2 clause190
def gate191 := take2 clause191
def gate192 := take2 clause192
def gate193 := take2 clause193
def gate194 := take2 clause194
def gate195 := take2 clause195
def gate196 := take2 clause196
def gate197 := take2 clause197
def gate198 := take2 clause198
def gate199 := take2 clause199
def gate200 := take2 clause200
def gate201 := take2 clause201
def gate202 := take2 clause202
def gate203 := take2 clause203
def gate204 := take2 clause204
def gate205 := take2 clause205
def gate206 := take2 clause206
def gate207 := take2 clause207
def gate208 := take2 clause208
def gate209 := take2 clause209
def gate210 := take2 clause210
def gate211 := take2 clause211
def gate212 := take2 clause212
def gate213 := take2 clause213
def gate214 := take2 clause214
def gate215 := take2 clause215
def gate216 := take2 clause216
def gate217 := take2 clause217
def gate218 := take2 clause218
def gate219 := take2 clause219
def gate220 := take2 clause220
def gate221 := take2 clause221
def gate222 := take2 clause222
def gate223 := take2 clause223
def gate224 := take2 clause224
def gate225 := take2 clause225
def gate226 := take2 clause226
def gate227 := take2 clause227
def gate228 := take1 clause228
def gate229 := take1 clause229
def gate230 := take1 clause230
def gate231 := take1 clause231
def gate232 := take1 clause232
def gate233 := take1 clause233
def gate234 := take1 clause234
def gate235 := take1 clause235
def gate236 := take1 clause236
def gate237 := take1 clause237
def gate238 := take1 clause238
def gate239 := take1 clause239
def gate240 := take1 clause240
def gate241 := take1 clause241
def gate242 := take1 clause242
def gate243 := take1 clause243
def gate244 := take1 clause244
def gate245 := take1 clause245
def gate246 := take1 clause246
def gate247 := take1 clause247
def gate248 := take1 clause248
def gate249 := take1 clause249
def gate250 := take1 clause250
def gate251 := take1 clause251
def gate252 := take1 clause252
def gate253 := take1 clause253
def gate254 := take1 clause254
def gate255 := take1 clause255
def gate256 := take1 clause256
def gate257 := take1 clause257
def gate258 := take1 clause258
def gate259 := take1 clause259
def gate260 := take1 clause260
def gate261 := take1 clause261
def gate262 := take1 clause262
def gate263 := take1 clause263
def gate264 := take1 clause264
def gate265 := take1 clause265
def gate266 := take1 clause266
def gate267 := take1 clause267
def gate268 := take1 clause268
def gate269 := take1 clause269
def gate270 := take1 clause270
def gate271 := take1 clause271
def gate272 := take1 clause272
def gate273 := take2 clause273
def gate275 := take2 clause275
def gate277 := take2 clause277
def gate279 := take2 clause279
def gate281 := take2 clause281
def gate283 := take2 clause283
def gate285 := take2 clause285
def gate287 := take2 clause287
def gate289 := take2 clause289
def gate291 := take2 clause291
def gate293 := take2 clause293
def gate295 := take2 clause295
def gate297 := take2 clause297
def gate299 := take2 clause299
def gate301 := take2 clause301
def gate303 := take2 clause303
def gate305 := take2 clause305
def gate307 := take2 clause307
def gate309 := take2 clause309
def gate311 := take2 clause311
def gate313 := take2 clause313
def gate315 := take2 clause315
def gate317 := take2 clause317
def gate319 := take2 clause319
def gate321 := take2 clause321
def gate323 := take2 clause323
def gate325 := take2 clause325
def gate327 := take2 clause327
def gate329 := take2 clause329
def gate331 := take2 clause331
def gate333 := take2 clause333
def gate335 := take2 clause335
def gate337 := take2 clause337
def gate339 := take2 clause339
def gate341 := take2 clause341
def gate343 := take2 clause343
def gate359 := take4 clause359
def gate362 := take4 clause362
def gate363 := take4 clause363
def gate364 := take4 clause364
def gate365 := take4 clause365
def gate366 := take4 clause366
def gate367 := take4 clause367
def gate368 := take4 clause368
def gate369 := take4 clause369
def gate370 := take4 clause370
def gate371 := take4 clause371
def gate372 := take4 clause372
def gate373 := take4 clause373
def gate374 := take4 clause374
def gate375 := take4 clause375
def gate376 := take4 clause376
def gate416 := take4 clause416
def gate418 := take4 clause418
def gate420 := take4 clause420
def gate422 := take4 clause422
def gate424 := take4 clause424
def gate426 := take4 clause426
def gate428 := take4 clause428
def gate430 := take4 clause430
def gate432 := take4 clause432
def gate434 := take4 clause434
def gate436 := take4 clause436
def gate439 := take4 clause439
def gate441 := take4 clause441
def gate443 := take4 clause443
def gate445 := take4 clause445
def gate447 := take4 clause447
def gate449 := take4 clause449
def gate450 := take4 clause450
def gate452 := take4 clause452
def gate453 := take4 clause453
def gate454 := take4 clause454
def gate455 := take4 clause455
def gate456 := take4 clause456
def gate457 := take4 clause457
def gate458 := take4 clause458
def gate459 := take4 clause459
def gate460 := take4 clause460
def gate461 := take4 clause461
def gate462 := take4 clause462
def gate463 := take4 clause463
def gate464 := take4 clause464
def gate465 := take4 clause465
def gate466 := take4 clause466
def gate467 := take4 clause467
def gate468 := take4 clause468
def gate469 := take4 clause469
def gate470 := take4 clause470
def gate471 := take4 clause471
def gate472 := take4 clause472
def gate473 := take4 clause473
def gate474 := take4 clause474
def gate475 := take4 clause475
def gate476 := take4 clause476
def gate477 := take4 clause477
def gate478 := take4 clause478
def gate479 := take4 clause479
def gate480 := take4 clause480
def gate481 := take4 clause481
def gate482 := take4 clause482
def gate483 := take4 clause483
def gate484 := take4 clause484
def gate485 := take4 clause485
def gate486 := take4 clause486
def gate487 := take4 clause487
def gate488 := take4 clause488
def gate489 := take4 clause489
def gate490 := take4 clause490
def gate637 := take1 clause637
def gate638 := take1 clause638
def gate639 := take1 clause639
def gate640 := take1 clause640
def gate641 := take1 clause641
def gate642 := take1 clause642
def gate643 := take1 clause643
def gate644 := take1 clause644
def gate645 := take1 clause645
def gate646 := take1 clause646
def gate647 := take1 clause647
def gate648 := take1 clause648
def gate649 := take1 clause649
def gate650 := take1 clause650
def gate651 := take1 clause651
def gate652 := take1 clause652
def gate653 := take1 clause653
def gate654 := take1 clause654
def gate655 := take1 clause655
def gate656 := take1 clause656
def gate657 := take1 clause657
def gate658 := take1 clause658
def gate659 := take1 clause659
def gate660 := take1 clause660
def gate661 := take1 clause661
def gate662 := take1 clause662
def gate663 := take1 clause663
def gate664 := take1 clause664
def gate665 := take1 clause665
def gate666 := take1 clause666
def gate667 := take1 clause667
def gate668 := take1 clause668
def gate669 := take1 clause669
def gate670 := take1 clause670
def gate671 := take1 clause671
def gate672 := take1 clause672
def gate673 := take1 clause673
def gate674 := take1 clause674
def gate675 := take1 clause675
def gate676 := take1 clause676
def gate677 := take1 clause677
def gate678 := take1 clause678
def gate679 := take1 clause679
def gate680 := take1 clause680
def gate681 := take1 clause681
def gate682 := take1 clause682
def gate683 := take1 clause683
def gate684 := take1 clause684
def gate685 := take1 clause685
def gate686 := take1 clause686
def gate687 := take1 clause687
def gate688 := take1 clause688
def gate689 := take1 clause689
def gate690 := take1 clause690
def gate691 := take1 clause691
def gate692 := take1 clause692
def gate693 := take1 clause693
def gate694 := take1 clause694
def gate695 := take1 clause695
def gate696 := take1 clause696
def gate697 := take1 clause697
def gate698 := take1 clause698
def gate699 := take1 clause699
def gate700 := take1 clause700
def gate701 := take1 clause701
def gate702 := take1 clause702
def gate703 := take1 clause703
def gate704 := take1 clause704
def gate705 := take1 clause705
def gate706 := take1 clause706
def gate707 := take1 clause707
def gate708 := take1 clause708
def gate709 := take1 clause709
def gate710 := take1 clause710
def gate711 := take1 clause711
def gate712 := take1 clause712
def gate713 := take1 clause713
def gate714 := take1 clause714
def gate715 := take1 clause715
def gate716 := take1 clause716
def gate717 := take1 clause717
def gate718 := take1 clause718
def gate719 := take1 clause719
def gate720 := take1 clause720
def gate721 := take1 clause721
def gate722 := take1 clause722
def gate723 := take1 clause723
def gate724 := take1 clause724
def gate725 := take1 clause725
def gate726 := take1 clause726
def gate727 := take1 clause727
def gate728 := take1 clause728
def gate729 := take1 clause729
def gate730 := take1 clause730
def gate731 := take1 clause731
def gate732 := take1 clause732
def gate733 := take1 clause733
def gate734 := take1 clause734
def gate735 := take1 clause735
def gate736 := take1 clause736
def gate737 := take1 clause737
def gate738 := take1 clause738
def gate739 := take1 clause739
def gate740 := take1 clause740
def gate741 := take1 clause741
end K27
namespace K27

def a0 := single 0 literal0 rfl
def a1 := single 1 literal1 rfl
def a2 := single 2 literal2 rfl
def a3 := single 3 literal3 rfl
def a4 := single 4 literal4 rfl
def a5 := single 5 literal5 rfl
def a6 := single 6 literal6 rfl
def a7 := single 7 literal7 rfl
def a8 := single 8 literal8 rfl
def a9 := single 9 literal9 rfl
def a10 := single 10 literal10 rfl
def a11 := single 11 literal11 rfl
def a12 := single 12 literal12 rfl
def a13 := single 13 literal13 rfl
def a14 := single 14 literal14 rfl
def a15 := single 15 literal15 rfl
def a16 := single 16 literal16 rfl
def a17 := single 17 literal17 rfl
def a18 := single 18 literal18 rfl
def a19 := single 19 literal19 rfl
def a20 := single 20 literal20 rfl
def a21 := single 21 literal21 rfl
def a22 := single 22 literal22 rfl
def a23 := single 23 literal23 rfl
def a24 := single 24 literal24 rfl
def a25 := single 25 literal25 rfl
def a26 := single 26 literal26 rfl
def a27 := single 27 literal27 rfl
def a28 := single 28 literal28 rfl
def a29 := single 29 literal29 rfl
def a30 := single 30 literal30 rfl
def a31 := single 31 literal31 rfl
def a32 := single 32 literal32 rfl
def a33 := single 33 literal33 rfl
def a34 := single 34 literal34 rfl
def a35 := single 35 literal35 rfl
def a36 := single 36 literal36 rfl
def a37 := single 37 literal37 rfl
def a38 := single 38 literal38 rfl
def a39 := single 39 literal39 rfl
def a40 := single 40 literal40 rfl
def a41 := single 41 literal41 rfl
def a42 := single 42 literal42 rfl
def a43 := single 43 literal43 rfl
def a44 := single 44 literal44 rfl
def a45 := single 45 literal45 rfl
def a46 := single 46 literal46 rfl
def a47 := single 47 literal47 rfl
def a48 := single 48 literal48 rfl
def a49 := single 49 literal49 rfl
def a50 := single 50 literal50 rfl
def a51 := single 51 literal51 rfl
def a52 := single 52 literal52 rfl
def a53 := single 53 literal53 rfl
def a54 := single 54 literal54 rfl
def a55 := single 55 literal55 rfl
def a56 := single 56 literal56 rfl
def a57 := single 57 literal57 rfl
def a58 := single 58 literal58 rfl
def a59 := single 59 literal59 rfl
def a60 := single 60 literal60 rfl
def a61 := single 61 literal61 rfl
def a62 := single 62 literal62 rfl
def a63 := single 63 literal63 rfl
def a64 := single 64 literal64 rfl
def a65 := single 65 literal65 rfl
def a66 := single 66 literal66 rfl
def a67 := single 67 literal67 rfl
def a68 := single 68 literal68 rfl
def a69 := single 69 literal69 rfl
def a70 := single 70 literal70 rfl
def a71 := single 71 literal71 rfl
def a72 := single 72 literal72 rfl
def a73 := single 73 literal73 rfl
def a74 := single 74 literal74 rfl
def a75 := single 75 literal75 rfl
def a76 := single 76 literal76 rfl
def a77 := single 77 literal77 rfl
def a78 := single 78 literal78 rfl
def a79 := single 79 literal79 rfl
def a80 := single 80 literal80 rfl
def a81 := single 81 literal81 rfl
def a82 := single 82 literal82 rfl
def a83 := single 83 literal83 rfl
def a84 := single 84 literal84 rfl
def a85 := single 85 literal85 rfl
def a86 := single 86 literal86 rfl
def a87 := single 87 literal87 rfl
def a88 := single 88 literal88 rfl
def a89 := single 89 literal89 rfl
def a90 := single 90 literal90 rfl
def a91 := single 91 literal91 rfl
def a92 := single 92 literal92 rfl
def a93 := single 93 literal93 rfl
def a94 := single 94 literal94 rfl
def a95 := single 95 literal95 rfl
def a96 := single 96 literal96 rfl
def a97 := single 97 literal97 rfl
def a98 := single 98 literal98 rfl
def a99 := single 99 literal99 rfl
def a100 := single 100 literal100 rfl
def a101 := single 101 literal101 rfl
def a102 := single 102 literal102 rfl
def a103 := single 103 literal103 rfl
def a104 := single 104 literal104 rfl
def a105 := single 105 literal105 rfl
def a106 := single 106 literal106 rfl
def a107 := single 107 literal107 rfl
def a108 := single 108 literal108 rfl
def a109 := single 109 literal109 rfl
def a110 := single 110 literal110 rfl
def a111 := single 111 literal111 rfl
def a112 := single 112 literal112 rfl
def a113 := single 113 literal113 rfl
def a114 := single 114 literal114 rfl
def a115 := single 115 literal115 rfl
def a116 := single 116 literal116 rfl
def a117 := single 117 literal117 rfl
def a118 := single 118 literal118 rfl
def a119 := single 119 literal119 rfl
def a120 := single 120 literal120 rfl
def a121 := single 121 literal121 rfl
def a122 := single 122 literal122 rfl
def a123 := single 123 literal123 rfl
def a124 := single 124 literal124 rfl
def a125 := single 125 literal125 rfl
def a126 := single 126 literal126 rfl
def a127 := single 127 literal127 rfl
def a128 := single 128 literal128 rfl
def a129 := single 129 literal129 rfl
def a130 := single 130 literal130 rfl
def a131 := single 131 literal131 rfl
def a132 := single 132 literal132 rfl
def a133 := single 133 literal133 rfl
def a134 := single 134 literal134 rfl
def a135 := single 135 literal135 rfl
def a136 := single 136 literal136 rfl
def a137 := single 137 literal137 rfl
def a138 := single 138 literal138 rfl
def a139 := single 139 literal139 rfl
def a140 := single 140 literal140 rfl
def a141 := single 141 literal141 rfl
def a142 := single 142 literal142 rfl
def a143 := single 143 literal143 rfl
def a144 := single 144 literal144 rfl
def a145 := single 145 literal145 rfl
def a146 := single 146 literal146 rfl
def a147 := single 147 literal147 rfl
def a148 := single 148 literal148 rfl
def a149 := single 149 literal149 rfl
def a150 := single 150 literal150 rfl
def a151 := single 151 literal151 rfl
def a152 := single 152 literal152 rfl
def a153 := single 153 literal153 rfl
def a154 := single 154 literal154 rfl
def a155 := single 155 literal155 rfl
def a156 := single 156 literal156 rfl
def a157 := single 157 literal157 rfl
def a158 := single 158 literal158 rfl
def a159 := single 159 literal159 rfl
def a160 := single 160 literal160 rfl
def a161 := single 161 literal161 rfl
def a162 := single 162 literal162 rfl
def a163 := single 163 literal163 rfl
def a164 := single 164 literal164 rfl
def a165 := single 165 literal165 rfl
def a166 := single 166 literal166 rfl
def a167 := single 167 literal167 rfl
def a168 := single 168 literal168 rfl
def a169 := single 169 literal169 rfl
def a170 := single 170 literal170 rfl
def a171 := single 171 literal171 rfl
def a172 := single 172 literal172 rfl
def a173 := single 173 literal173 rfl
def a174 := single 174 literal174 rfl
def a175 := single 175 literal175 rfl
def a176 := single 176 literal176 rfl
def a177 := single 177 literal177 rfl
def a178 := single 178 literal178 rfl
def a179 := single 179 literal179 rfl
def a180 := single 180 literal180 rfl
def a181 := single 181 literal181 rfl
def a182 := single 182 literal182 rfl
def a183 := single 183 literal183 rfl
def a184 := single 184 literal184 rfl
def a185 := single 185 literal185 rfl
def a186 := single 186 literal186 rfl
def a187 := single 187 literal187 rfl
def a188 := single 188 literal188 rfl
def a189 := single 189 literal189 rfl
def a190 := single 190 literal190 rfl
def a191 := single 191 literal191 rfl
def a192 := single 192 literal192 rfl
def a193 := single 193 literal193 rfl
def a194 := single 194 literal194 rfl
def a195 := single 195 literal195 rfl
def a196 := single 196 literal196 rfl
def a197 := single 197 literal197 rfl
def a198 := single 198 literal198 rfl
def a199 := single 199 literal199 rfl
def a200 := single 200 literal200 rfl
def a201 := single 201 literal201 rfl
def a202 := single 202 literal202 rfl
def a203 := single 203 literal203 rfl
def a204 := single 204 literal204 rfl
def a205 := single 205 literal205 rfl
def a206 := single 206 literal206 rfl
def a207 := single 207 literal207 rfl
def a208 := single 208 literal208 rfl
def a209 := single 209 literal209 rfl
def a210 := single 210 literal210 rfl
def a211 := single 211 literal211 rfl
def a212 := single 212 literal212 rfl
def a213 := single 213 literal213 rfl
def a214 := single 214 literal214 rfl
def a215 := single 215 literal215 rfl
def a216 := single 216 literal216 rfl
def a217 := single 217 literal217 rfl
def a218 := single 218 literal218 rfl
def a219 := single 219 literal219 rfl
def a220 := single 220 literal220 rfl
def a221 := single 221 literal221 rfl
def a222 := single 222 literal222 rfl
def a223 := single 223 literal223 rfl
def a224 := single 224 literal224 rfl
def a225 := single 225 literal225 rfl
def a226 := single 226 literal226 rfl
def a227 := single 227 literal227 rfl
def a228 := single 228 literal228 rfl
def a229 := single 229 literal229 rfl
def a230 := single 230 literal230 rfl
def a231 := single 231 literal231 rfl
def a232 := single 232 literal232 rfl
def a233 := single 233 literal233 rfl
def a234 := single 234 literal234 rfl
def a235 := single 235 literal235 rfl
def a236 := single 236 literal236 rfl
def a237 := single 237 literal237 rfl
def a238 := single 238 literal238 rfl
def a239 := single 239 literal239 rfl
def a240 := single 240 literal240 rfl
def a241 := single 241 literal241 rfl
def a242 := single 242 literal242 rfl
def a243 := single 243 literal243 rfl
def a244 := single 244 literal244 rfl
def a245 := single 245 literal245 rfl
def a246 := single 246 literal246 rfl
def a247 := single 247 literal247 rfl
def a248 := single 248 literal248 rfl
def a249 := single 249 literal249 rfl
def a250 := single 250 literal250 rfl
def a251 := single 251 literal251 rfl
def a252 := single 252 literal252 rfl
def a253 := single 253 literal253 rfl
def a254 := single 254 literal254 rfl
def a255 := single 255 literal255 rfl
def a256 := single 256 literal256 rfl
def a257 := single 257 literal257 rfl
def a258 := single 258 literal258 rfl
def a259 := single 259 literal259 rfl
def a260 := single 260 literal260 rfl
def a261 := single 261 literal261 rfl
def a262 := single 262 literal262 rfl
def a263 := single 263 literal263 rfl
def a264 := single 264 literal264 rfl
def a265 := single 265 literal265 rfl
def a266 := single 266 literal266 rfl
def a267 := single 267 literal267 rfl
def a268 := single 268 literal268 rfl
def a269 := single 269 literal269 rfl
def a270 := single 270 literal270 rfl
def a271 := single 271 literal271 rfl
def a272 := single 272 literal272 rfl
def a273 := single 273 literal273 rfl
def a274 := single 274 literal274 rfl
def a275 := single 275 literal275 rfl
def a276 := single 276 literal276 rfl
def a277 := single 277 literal277 rfl
def a278 := single 278 literal278 rfl
def a279 := single 279 literal279 rfl
def a280 := single 280 literal280 rfl
def a281 := single 281 literal281 rfl
def a282 := single 282 literal282 rfl
def a283 := single 283 literal283 rfl
def a284 := single 284 literal284 rfl
def a285 := single 285 literal285 rfl
def a286 := single 286 literal286 rfl
def a287 := single 287 literal287 rfl
def a288 := single 288 literal288 rfl
def a289 := single 289 literal289 rfl
def a290 := single 290 literal290 rfl
def a291 := single 291 literal291 rfl
def a292 := single 292 literal292 rfl
def a293 := single 293 literal293 rfl
def a294 := single 294 literal294 rfl
def a295 := single 295 literal295 rfl
def a296 := single 296 literal296 rfl
def a297 := single 297 literal297 rfl
def a298 := single 298 literal298 rfl
def a299 := single 299 literal299 rfl
def a300 := single 300 literal300 rfl
def a301 := single 301 literal301 rfl
def a302 := single 302 literal302 rfl
def a303 := single 303 literal303 rfl
def a304 := single 304 literal304 rfl
def a305 := single 305 literal305 rfl
def a306 := single 306 literal306 rfl
def a307 := single 307 literal307 rfl
def a308 := single 308 literal308 rfl
def a309 := single 309 literal309 rfl
def a310 := single 310 literal310 rfl
def a311 := single 311 literal311 rfl
def a312 := single 312 literal312 rfl
def a313 := single 313 literal313 rfl
def a314 := single 314 literal314 rfl
def a315 := single 315 literal315 rfl
def a316 := single 316 literal316 rfl
def a317 := single 317 literal317 rfl
def a318 := single 318 literal318 rfl
def a319 := single 319 literal319 rfl
def a320 := single 320 literal320 rfl
def a321 := single 321 literal321 rfl
def a322 := single 322 literal322 rfl
def a323 := single 323 literal323 rfl
def a324 := single 324 literal324 rfl
def a325 := single 325 literal325 rfl
def a326 := single 326 literal326 rfl
def a327 := single 327 literal327 rfl
def a328 := single 328 literal328 rfl
def a329 := single 329 literal329 rfl
def a330 := single 330 literal330 rfl
def a331 := single 331 literal331 rfl
def a332 := single 332 literal332 rfl
def a333 := single 333 literal333 rfl
def a334 := single 334 literal334 rfl
def a335 := single 335 literal335 rfl
def a336 := single 336 literal336 rfl
def a337 := single 337 literal337 rfl
def a338 := single 338 literal338 rfl
def a339 := single 339 literal339 rfl
def a340 := single 340 literal340 rfl
def a341 := single 341 literal341 rfl
def a342 := single 342 literal342 rfl
def a343 := single 343 literal343 rfl
def a344 := single 344 literal344 rfl
def a345 := single 345 literal345 rfl
def a346 := single 346 literal346 rfl
def a347 := single 347 literal347 rfl
def a348 := single 348 literal348 rfl
def a349 := single 349 literal349 rfl
def a350 := single 350 literal350 rfl
def a351 := single 351 literal351 rfl
def a352 := single 352 literal352 rfl
def a353 := single 353 literal353 rfl
def a354 := single 354 literal354 rfl
def a355 := single 355 literal355 rfl
def a356 := single 356 literal356 rfl
def a357 := single 357 literal357 rfl
def a358 := single 358 literal358 rfl
def a359 := single 359 literal359 rfl
def a360 := single 360 literal360 rfl
def a361 := single 361 literal361 rfl
def a362 := single 362 literal362 rfl
def a363 := single 363 literal363 rfl
def a364 := single 364 literal364 rfl
def a365 := single 365 literal365 rfl
def a366 := single 366 literal366 rfl
def a367 := single 367 literal367 rfl
def a368 := single 368 literal368 rfl
def a369 := single 369 literal369 rfl
def a370 := single 370 literal370 rfl
def a371 := single 371 literal371 rfl
def a372 := single 372 literal372 rfl
def a373 := single 373 literal373 rfl
def a374 := single 374 literal374 rfl
def a375 := single 375 literal375 rfl
def a376 := single 376 literal376 rfl
def a377 := single 377 literal377 rfl
def a378 := single 378 literal378 rfl
def a379 := single 379 literal379 rfl
def a380 := single 380 literal380 rfl
def a381 := single 381 literal381 rfl
def a382 := single 382 literal382 rfl
def a383 := single 383 literal383 rfl
def a384 := single 384 literal384 rfl
def a385 := single 385 literal385 rfl
def a386 := single 386 literal386 rfl
def a387 := single 387 literal387 rfl
def a388 := single 388 literal388 rfl
def a389 := single 389 literal389 rfl
def a390 := single 390 literal390 rfl
def a391 := single 391 literal391 rfl
def a392 := single 392 literal392 rfl
def a393 := single 393 literal393 rfl
def a394 := single 394 literal394 rfl
def a395 := single 395 literal395 rfl
def a396 := single 396 literal396 rfl
def a397 := single 397 literal397 rfl
def a398 := single 398 literal398 rfl
def a399 := single 399 literal399 rfl
def a400 := single 400 literal400 rfl
def a401 := single 401 literal401 rfl
def a402 := single 402 literal402 rfl
def a403 := single 403 literal403 rfl
def a404 := single 404 literal404 rfl
def a405 := single 405 literal405 rfl
def a406 := single 406 literal406 rfl
def a407 := single 407 literal407 rfl
def a408 := single 408 literal408 rfl
def a409 := single 409 literal409 rfl
def a410 := single 410 literal410 rfl
def a411 := single 411 literal411 rfl
def a412 := single 412 literal412 rfl
def a413 := single 413 literal413 rfl
def a414 := single 414 literal414 rfl
def a415 := single 415 literal415 rfl
def a416 := single 416 literal416 rfl
def a417 := single 417 literal417 rfl
def a418 := single 418 literal418 rfl
def a419 := single 419 literal419 rfl
def a420 := single 420 literal420 rfl
def a421 := single 421 literal421 rfl
def a422 := single 422 literal422 rfl
def a423 := single 423 literal423 rfl
def a424 := single 424 literal424 rfl
def a425 := single 425 literal425 rfl
def a426 := single 426 literal426 rfl
def a427 := single 427 literal427 rfl
def a428 := single 428 literal428 rfl
def a429 := single 429 literal429 rfl
def a430 := single 430 literal430 rfl
def a431 := single 431 literal431 rfl
def a432 := single 432 literal432 rfl
def a433 := single 433 literal433 rfl
def a434 := single 434 literal434 rfl
def a435 := single 435 literal435 rfl
def a436 := single 436 literal436 rfl
def a437 := single 437 literal437 rfl
def a438 := single 438 literal438 rfl
def a439 := single 439 literal439 rfl
def a440 := single 440 literal440 rfl
def a441 := single 441 literal441 rfl
def a442 := single 442 literal442 rfl
def a443 := single 443 literal443 rfl
def a444 := single 444 literal444 rfl
def a445 := single 445 literal445 rfl
def a446 := single 446 literal446 rfl
def a447 := single 447 literal447 rfl
def a448 := single 448 literal448 rfl
def a449 := single 449 literal449 rfl
def a450 := single 450 literal450 rfl
def a451 := single 451 literal451 rfl
def a452 := single 452 literal452 rfl
def a453 := single 453 literal453 rfl
def a454 := single 454 literal454 rfl
def a455 := single 455 literal455 rfl
def a456 := single 456 literal456 rfl
def a457 := single 457 literal457 rfl
def a458 := single 458 literal458 rfl
def a459 := single 459 literal459 rfl
def a460 := single 460 literal460 rfl
def a461 := single 461 literal461 rfl
def a462 := single 462 literal462 rfl
def a463 := single 463 literal463 rfl
def a464 := single 464 literal464 rfl
def a465 := single 465 literal465 rfl
def a466 := single 466 literal466 rfl
def a467 := single 467 literal467 rfl
def a468 := single 468 literal468 rfl
def a469 := single 469 literal469 rfl
def a470 := single 470 literal470 rfl
def a471 := single 471 literal471 rfl
def a472 := single 472 literal472 rfl
def a473 := single 473 literal473 rfl
def a474 := single 474 literal474 rfl
def a475 := single 475 literal475 rfl
def a476 := single 476 literal476 rfl
def a477 := single 477 literal477 rfl
def a478 := single 478 literal478 rfl
def a479 := single 479 literal479 rfl
def a480 := single 480 literal480 rfl
def a481 := single 481 literal481 rfl
def a482 := single 482 literal482 rfl
def a483 := single 483 literal483 rfl
def a484 := single 484 literal484 rfl
def a485 := single 485 literal485 rfl
def a486 := single 486 literal486 rfl
def a487 := single 487 literal487 rfl
def a488 := single 488 literal488 rfl
def a489 := single 489 literal489 rfl
def a490 := single 490 literal490 rfl
def a491 := single 491 literal491 rfl
def a492 := single 492 literal492 rfl
def a493 := single 493 literal493 rfl
def a494 := single 494 literal494 rfl
def a495 := single 495 literal495 rfl
def a496 := single 496 literal496 rfl
def a497 := single 497 literal497 rfl
def a498 := single 498 literal498 rfl
def a499 := single 499 literal499 rfl
def a500 := single 500 literal500 rfl
def a501 := single 501 literal501 rfl
def a502 := single 502 literal502 rfl
def a503 := single 503 literal503 rfl
def a504 := single 504 literal504 rfl
def a505 := single 505 literal505 rfl
def a506 := single 506 literal506 rfl
def a507 := single 507 literal507 rfl
def a508 := single 508 literal508 rfl
def a509 := single 509 literal509 rfl
def a510 := single 510 literal510 rfl
def a511 := single 511 literal511 rfl
def a512 := single 512 literal512 rfl
def a513 := single 513 literal513 rfl
def a514 := single 514 literal514 rfl
def a515 := single 515 literal515 rfl
def a516 := single 516 literal516 rfl
def a517 := single 517 literal517 rfl
def a518 := single 518 literal518 rfl
def a519 := single 519 literal519 rfl
def a520 := single 520 literal520 rfl
def a521 := single 521 literal521 rfl
def a522 := single 522 literal522 rfl
def a523 := single 523 literal523 rfl
def a524 := single 524 literal524 rfl
def a525 := single 525 literal525 rfl
def a526 := single 526 literal526 rfl
def a527 := single 527 literal527 rfl
def a528 := single 528 literal528 rfl
def a529 := single 529 literal529 rfl
def a530 := single 530 literal530 rfl
def a531 := single 531 literal531 rfl
def a532 := single 532 literal532 rfl
def a533 := single 533 literal533 rfl
def a534 := single 534 literal534 rfl
def a535 := single 535 literal535 rfl
def a536 := single 536 literal536 rfl
def a537 := single 537 literal537 rfl
def a538 := single 538 literal538 rfl
def a539 := single 539 literal539 rfl
def a540 := single 540 literal540 rfl
def a541 := single 541 literal541 rfl
def a542 := single 542 literal542 rfl
def a543 := single 543 literal543 rfl
def a544 := single 544 literal544 rfl
def a545 := single 545 literal545 rfl
def a546 := single 546 literal546 rfl
def a547 := single 547 literal547 rfl
def a548 := single 548 literal548 rfl
def a549 := single 549 literal549 rfl
def a550 := single 550 literal550 rfl
def a551 := single 551 literal551 rfl
def a552 := single 552 literal552 rfl
def a553 := single 553 literal553 rfl
def a554 := single 554 literal554 rfl
def a555 := single 555 literal555 rfl
def a556 := single 556 literal556 rfl
def a557 := single 557 literal557 rfl
def a558 := single 558 literal558 rfl
def a559 := single 559 literal559 rfl
def a560 := single 560 literal560 rfl
def a561 := single 561 literal561 rfl
def a562 := single 562 literal562 rfl
def a563 := single 563 literal563 rfl
def a564 := single 564 literal564 rfl
def a565 := single 565 literal565 rfl
def a566 := single 566 literal566 rfl
def a567 := single 567 literal567 rfl
def a568 := single 568 literal568 rfl
def a569 := single 569 literal569 rfl
def a570 := single 570 literal570 rfl
def a571 := single 571 literal571 rfl
def a572 := single 572 literal572 rfl
def a573 := single 573 literal573 rfl
def a574 := single 574 literal574 rfl
def a575 := single 575 literal575 rfl
def a576 := single 576 literal576 rfl
def a577 := single 577 literal577 rfl
def a578 := single 578 literal578 rfl
def a579 := single 579 literal579 rfl
def a580 := single 580 literal580 rfl
def a581 := single 581 literal581 rfl
def a582 := single 582 literal582 rfl
def a583 := single 583 literal583 rfl
def a584 := single 584 literal584 rfl
def a585 := single 585 literal585 rfl
def a586 := single 586 literal586 rfl
def a587 := single 587 literal587 rfl
def a588 := single 588 literal588 rfl
def a589 := single 589 literal589 rfl
def a590 := single 590 literal590 rfl
def a591 := single 591 literal591 rfl
def a592 := single 592 literal592 rfl
def a593 := single 593 literal593 rfl
def a594 := single 594 literal594 rfl
def a595 := single 595 literal595 rfl
def a596 := single 596 literal596 rfl
def a597 := single 597 literal597 rfl
def a598 := single 598 literal598 rfl
def a599 := single 599 literal599 rfl
def a600 := single 600 literal600 rfl
def a601 := single 601 literal601 rfl
def a602 := single 602 literal602 rfl
def a603 := single 603 literal603 rfl
def a604 := single 604 literal604 rfl
def a605 := single 605 literal605 rfl
def a606 := single 606 literal606 rfl
def a607 := single 607 literal607 rfl
def a608 := single 608 literal608 rfl
def a609 := single 609 literal609 rfl
def a610 := single 610 literal610 rfl
def a611 := single 611 literal611 rfl
def a612 := single 612 literal612 rfl
def a613 := single 613 literal613 rfl
def a614 := single 614 literal614 rfl
def a615 := single 615 literal615 rfl
def a616 := single 616 literal616 rfl
def a617 := single 617 literal617 rfl
def a618 := single 618 literal618 rfl
def a619 := single 619 literal619 rfl
def a620 := single 620 literal620 rfl
def a621 := single 621 literal621 rfl
def a622 := single 622 literal622 rfl
def a623 := single 623 literal623 rfl
def a624 := single 624 literal624 rfl
def a625 := single 625 literal625 rfl
def a626 := single 626 literal626 rfl
def a627 := single 627 literal627 rfl
def a628 := single 628 literal628 rfl
def a629 := single 629 literal629 rfl
def a630 := single 630 literal630 rfl
def a631 := single 631 literal631 rfl
def a632 := single 632 literal632 rfl
def a633 := single 633 literal633 rfl
def a634 := single 634 literal634 rfl
def a635 := single 635 literal635 rfl
def a636 := single 636 literal636 rfl
def a637 := single 637 literal637 rfl
def a638 := single 638 literal638 rfl
def a639 := single 639 literal639 rfl
def a640 := single 640 literal640 rfl
def a641 := single 641 literal641 rfl
def a642 := single 642 literal642 rfl
def a643 := single 643 literal643 rfl
def a644 := single 644 literal644 rfl
def a645 := single 645 literal645 rfl
def a646 := single 646 literal646 rfl
def a647 := single 647 literal647 rfl
def a648 := single 648 literal648 rfl
def a649 := single 649 literal649 rfl
def a650 := single 650 literal650 rfl
def a651 := single 651 literal651 rfl
def a652 := single 652 literal652 rfl
def a653 := single 653 literal653 rfl
def a654 := single 654 literal654 rfl
def a655 := single 655 literal655 rfl
def a656 := single 656 literal656 rfl
def a657 := single 657 literal657 rfl
def a658 := single 658 literal658 rfl
def a659 := single 659 literal659 rfl
def a660 := single 660 literal660 rfl
def a661 := single 661 literal661 rfl
def a662 := single 662 literal662 rfl
def a663 := single 663 literal663 rfl
def a664 := single 664 literal664 rfl
def a665 := single 665 literal665 rfl
def a666 := single 666 literal666 rfl
def a667 := single 667 literal667 rfl
def a668 := single 668 literal668 rfl
def a669 := single 669 literal669 rfl
def a670 := single 670 literal670 rfl
def a671 := single 671 literal671 rfl
def a672 := single 672 literal672 rfl
def a673 := single 673 literal673 rfl
def a674 := single 674 literal674 rfl
def a675 := single 675 literal675 rfl
def a676 := single 676 literal676 rfl
def a677 := single 677 literal677 rfl
def a678 := single 678 literal678 rfl
def a679 := single 679 literal679 rfl
def a680 := single 680 literal680 rfl
def a681 := single 681 literal681 rfl
def a682 := single 682 literal682 rfl
def a683 := single 683 literal683 rfl
def a684 := single 684 literal684 rfl
def a685 := single 685 literal685 rfl
def a686 := single 686 literal686 rfl
def a687 := single 687 literal687 rfl
def a688 := single 688 literal688 rfl
def a689 := single 689 literal689 rfl
def a690 := single 690 literal690 rfl
def a691 := single 691 literal691 rfl
def a692 := single 692 literal692 rfl
def a693 := single 693 literal693 rfl
def a694 := single 694 literal694 rfl
def a695 := single 695 literal695 rfl
def a696 := single 696 literal696 rfl
def a697 := single 697 literal697 rfl
def a698 := single 698 literal698 rfl
def a699 := single 699 literal699 rfl
def a700 := single 700 literal700 rfl
def a701 := single 701 literal701 rfl
def a702 := single 702 literal702 rfl
def a703 := single 703 literal703 rfl
def a704 := single 704 literal704 rfl
def a705 := single 705 literal705 rfl
def a706 := single 706 literal706 rfl
def a707 := single 707 literal707 rfl
def a708 := single 708 literal708 rfl
def a709 := single 709 literal709 rfl
def a710 := single 710 literal710 rfl
def a711 := single 711 literal711 rfl
def a712 := single 712 literal712 rfl
def a713 := single 713 literal713 rfl
def a714 := single 714 literal714 rfl
def a715 := single 715 literal715 rfl
def a716 := single 716 literal716 rfl
def a717 := single 717 literal717 rfl
def a718 := single 718 literal718 rfl
def a719 := single 719 literal719 rfl
def a720 := single 720 literal720 rfl
def a721 := single 721 literal721 rfl
def a722 := single 722 literal722 rfl
def a723 := single 723 literal723 rfl
def a724 := single 724 literal724 rfl
def a725 := single 725 literal725 rfl
def a726 := single 726 literal726 rfl
def a727 := single 727 literal727 rfl
def a728 := single 728 literal728 rfl
def a729 := single 729 literal729 rfl
def a730 := single 730 literal730 rfl
def a731 := single 731 literal731 rfl
def a732 := single 732 literal732 rfl
def a733 := single 733 literal733 rfl
def a734 := single 734 literal734 rfl
def a735 := single 735 literal735 rfl
def a736 := single 736 literal736 rfl
def a737 := single 737 literal737 rfl
def a738 := single 738 literal738 rfl
def a739 := single 739 literal739 rfl
def a740 := single 740 literal740 rfl
def a741 := single 741 literal741 rfl

end K27
