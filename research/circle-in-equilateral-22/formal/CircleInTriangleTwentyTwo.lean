import LeapsInBounds.Proofs.CircleInTriangleBasic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-!
# A packing of 22 unit disks in an equilateral triangle

The symmetric construction t22a in Graham and Lubachevsky, Fig. 3.1,
has the following explicit realization. For a container of side
`8 + (44√3 + 4√33)/15` we check all three walls and all pairs of disks.
Coordinates are specified in units of 1/30. The integer calculations
take place in the basis 1, √3, √11, √33, so exact contacts give zero
slack before sign checking.

Prepared by OpenAI Codex for Leaps in Bounds.
-/

namespace LeapsInBounds.Proofs.CircleInTriangleTwentyTwo

open CircleInTriangle
open LeapsInBounds.Proofs.CircleInTriangleBasic (sqrt3_mul_self)

private structure Surd where
  a : ℤ
  b : ℤ
  c : ℤ
  d : ℤ

private def num (a : ℤ) : Surd := ⟨a,0,0,0⟩
private def rt3 : Surd := ⟨0,1,0,0⟩
private def plus (p q : Surd) : Surd :=
  ⟨p.a+q.a,p.b+q.b,p.c+q.c,p.d+q.d⟩
private def minus (p q : Surd) : Surd :=
  ⟨p.a-q.a,p.b-q.b,p.c-q.c,p.d-q.d⟩
private def times (p q : Surd) : Surd :=
  ⟨p.a*q.a+3*p.b*q.b+11*p.c*q.c+33*p.d*q.d,
   p.a*q.b+p.b*q.a+11*(p.c*q.d+p.d*q.c),
   p.a*q.c+p.c*q.a+3*(p.b*q.d+p.d*q.b),
   p.a*q.d+p.d*q.a+p.b*q.c+p.c*q.b⟩

private noncomputable def val (p : Surd) : ℝ :=
  p.a+p.b*√3+p.c*√11+p.d*√33

private theorem num_val (n : ℤ) : val (num n) = n := by simp [val,num]
private theorem rt3_val : val rt3 = √3 := by simp [val,rt3]
private theorem plus_val (p q : Surd) : val (plus p q) = val p + val q := by
  simp only [val,plus,Int.cast_add]; ring
private theorem minus_val (p q : Surd) : val (minus p q) = val p - val q := by
  simp only [val,minus,Int.cast_sub]; ring
private theorem times_val (p q : Surd) : val (times p q) = val p * val q := by
  have hr : √(33 : ℝ) = √3 * √11 := by
    rw [← Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 3)]
    norm_num
  unfold val times
  push_cast
  rw [hr]
  ring_nf <;> simp only [Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 3),
    Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 11)] <;> ring

/-- Multiply by a rational lower or upper endpoint according to the sign of
the coefficient. The returned integer is in units of one millionth. -/
private def lowerTerm (k n : ℤ) := if 0 ≤ k then k*n else k*(n+1)
private def lower (p : Surd) : ℤ :=
  1000000*p.a + lowerTerm p.b 1732050 + lowerTerm p.c 3316624 + lowerTerm p.d 5744562

private theorem lowerTerm_le (k n : ℤ) (r : ℝ)
    (h : (n : ℝ) ≤ 1000000*r ∧ 1000000*r ≤ (n : ℝ)+1) :
    (lowerTerm k n : ℝ) ≤ 1000000*((k : ℝ)*r) := by
  unfold lowerTerm
  split
  next hk =>
    have hkr : (0 : ℝ) ≤ k := by exact_mod_cast hk
    push_cast
    nlinarith only [mul_le_mul_of_nonneg_left h.1 hkr]
  next hk =>
    have hki : k ≤ 0 := by omega
    have hkr : (k : ℝ) ≤ 0 := by exact_mod_cast hki
    push_cast
    nlinarith only [mul_le_mul_of_nonpos_left h.2 hkr]

private theorem interval (n : ℤ) (N : ℝ) (hn : 0 ≤ (n : ℝ)+1)
    (lo : ((n : ℝ)/1000000)^2 ≤ N) (hi : N ≤ (((n : ℝ)+1)/1000000)^2) :
    (n : ℝ) ≤ 1000000*√N ∧ 1000000*√N ≤ (n : ℝ)+1 := by
  have h1 := Real.le_sqrt_of_sq_le lo
  have h2 : √N ≤ ((n : ℝ)+1)/1000000 :=
    Real.sqrt_le_iff.mpr ⟨div_nonneg hn (by norm_num),hi⟩
  constructor <;> linarith only [h1,h2]

private theorem sign_sound (p : Surd) (ok : 0 ≤ lower p) : 0 ≤ val p := by
  have h3 := lowerTerm_le p.b 1732050 (√3) (interval 1732050 3 (by norm_num) (by norm_num) (by norm_num))
  have h11 := lowerTerm_le p.c 3316624 (√11) (interval 3316624 11 (by norm_num) (by norm_num) (by norm_num))
  have h33 := lowerTerm_le p.d 5744562 (√33) (interval 5744562 33 (by norm_num) (by norm_num) (by norm_num))
  have h : (0 : ℝ) ≤ (lower p : ℝ) := by exact_mod_cast ok
  unfold lower at h
  push_cast at h
  unfold val
  linarith only [h,h3,h11,h33]

/-! In coordinates with minimum center separation one, the center triangle
has width 4+2a. Its fifth lattice row starts at (a,H). The raised lower-left
site is (u,v). The entries below give 60 times these normalized coordinates.
The final translation (30√3,30) accounts for wall clearance in the physical
container when the coordinates are divided by 30. -/

private def A : Surd := ⟨0,14,0,4⟩
private def H : Surd := ⟨42,0,12,0⟩
private def U : Surd := ⟨42,7,-3,2⟩
private def V : Surd := ⟨21,-14,6,1⟩
private def middle : Surd := plus A (num 120)
private def width : Surd := ⟨240,28,0,8⟩
private def side30 : Surd := ⟨240,88,0,8⟩

private def rowSite (h v : ℤ) : Surd × Surd :=
  (plus A (num (30*h)), plus H ⟨0,30*v,0,0⟩)

private def sites : Fin 22 → Surd × Surd := ![
  (num 0,num 0), (U,V), (plus U U,num 0), (middle,minus H (num 60)),
  (minus width (plus U U),num 0), (minus width U,V), (width,num 0),
  rowSite 0 0, (plus A (num 60),minus H (num 15)), rowSite 4 0,
  (plus A (num 180),minus H (num 15)), rowSite 8 0,
  rowSite 1 1,rowSite 3 1,rowSite 5 1,rowSite 7 1,
  rowSite 2 2,rowSite 4 2,rowSite 6 2,
  rowSite 3 3,rowSite 5 3,rowSite 4 4]

private def X (i : Fin 22) : Surd := plus (sites i).1 ⟨0,30,0,0⟩
private def Y (i : Fin 22) : Surd := plus (sites i).2 (num 30)

private noncomputable def center (i : Fin 22) : Plane := !₂[val (X i)/30,val (Y i)/30]

-- Integer-only checks. Zero slack is accepted for tangent closed disks.
private def wallGaps (i : Fin 22) : Surd × Surd × Surd :=
  (minus (Y i) (num 30), minus (minus (times rt3 (X i)) (Y i)) (num 60),
   minus (minus (times rt3 (minus side30 (X i))) (Y i)) (num 60))

private def pairGap (i j : Fin 22) : Surd :=
  let dx := minus (X i) (X j)
  let dy := minus (Y i) (Y j)
  minus (plus (times dx dx) (times dy dy)) (num 3600)

private theorem walls_checked : ∀ i : Fin 22,
    0 ≤ lower (wallGaps i).1 ∧ 0 ≤ lower (wallGaps i).2.1 ∧ 0 ≤ lower (wallGaps i).2.2 := by
  decide +kernel

set_option maxRecDepth 8192 in
set_option maxHeartbeats 1500000 in
private theorem pairs_checked : ∀ i j : Fin 22, i ≠ j → 0 ≤ lower (pairGap i j) := by
  decide +kernel

/-- Offset half-planes for a unit disk. The three support inequalities follow
from the nonnegative squared distance to each of the three unit normals. -/
private theorem disk_inside {s : ℝ} {p : Plane}
    (hb : 1 ≤ p 1) (hl : 2 ≤ √3 * p 0 - p 1)
    (hr : 2 ≤ √3 * (s - p 0) - p 1) :
    Metric.closedBall p 1 ⊆ triangle s := by
  intro q hq
  rw [Metric.mem_closedBall, EuclideanSpace.dist_eq, Fin.sum_univ_two] at hq
  simp only [Real.dist_eq, sq_abs] at hq
  let u := q 0 - p 0
  let v := q 1 - p 1
  have hnorm : u^2 + v^2 ≤ 1 := by
    change √(u^2 + v^2) ≤ 1 at hq
    have hn : 0 ≤ u^2 + v^2 := by positivity
    nlinarith [Real.sq_sqrt hn, Real.sqrt_nonneg (u^2 + v^2)]
  have hbottom : -1 ≤ v := by
    nlinarith only [hnorm, sq_nonneg u, sq_nonneg (v+1)]
  have hleft : v - √3*u ≤ 2 := by
    nlinarith only [hnorm, sqrt3_mul_self, sq_nonneg (u+√3/2), sq_nonneg (v-1/2)]
  have hright : v + √3*u ≤ 2 := by
    nlinarith only [hnorm, sqrt3_mul_self, sq_nonneg (u-√3/2), sq_nonneg (v-1/2)]
  dsimp [u,v] at hbottom hleft hright
  change 0 ≤ q 1 ∧ q 1 ≤ √3 * q 0 ∧ q 1 ≤ √3 * (s - q 0)
  exact ⟨by linarith, by nlinarith only [hl,hleft], by nlinarith only [hr,hright]⟩

theorem upper_twenty_two : RadicalUpperBound 22 [(120,1),(44,3),(4,33)] 15 := by
  have hs : radical [(120,1),(44,3),(4,33)] 15 = val side30 / 30 := by
    norm_num [radical,side30,val] <;> ring
  unfold RadicalUpperBound
  rw [hs]
  refine ⟨center, ?_, ?_, ?_⟩
  · norm_num [val,side30] <;> positivity
  · intro i
    obtain ⟨h0,h1,h2⟩ := walls_checked i
    have b := sign_sound _ h0
    have l := sign_sound _ h1
    have r := sign_sound _ h2
    simp only [wallGaps,minus_val,times_val,rt3_val,num_val,Int.cast_ofNat] at b l r
    apply disk_inside
    · change 1 ≤ val (Y i)/30
      linarith only [b]
    · change 2 ≤ √3*(val (X i)/30) - val (Y i)/30
      nlinarith only [l]
    · change 2 ≤ √3*(val side30/30 - val (X i)/30) - val (Y i)/30
      nlinarith only [r]
  · intro i j ne
    have h := sign_sound _ (pairs_checked i j ne)
    simp only [pairGap,minus_val,plus_val,times_val,num_val,Int.cast_ofNat] at h
    apply (disjoint_ball_ball_iff one_pos one_pos).2
    rw [EuclideanSpace.dist_eq,Fin.sum_univ_two]
    simp only [Real.dist_eq,sq_abs]
    change 1+1 ≤ √((val (X i)/30-val (X j)/30)^2 + (val (Y i)/30-val (Y j)/30)^2)
    calc
      (1 : ℝ)+1 = √4 := by
        rw [show (4 : ℝ) = (1+1)^2 by norm_num,Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 1+1)]
      _ ≤ _ := Real.sqrt_le_sqrt (by nlinarith only [h])

end LeapsInBounds.Proofs.CircleInTriangleTwentyTwo
