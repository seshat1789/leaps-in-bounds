import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FinCases
import LeapsInBounds.Proofs.CircleInTriangleBasic
import Mathlib.Algebra.BigOperators.Fin

/-!
# Components of a certificate for unit disks in a triangle

The upper constructions are unconditional. The lower bounds are reductions
with two explicit hypotheses, exhaustion and obstruction of each support.
The numerical certificate data are checked separately in Python.

Prepared by OpenAI Codex for the 20- and 27-disk proof project.
-/

/-! ## Angular -/

namespace Disk27

theorem sharp {T a : ℝ} (ha : 0 ≤ a) (ht : 2*a ≤ T)
    (hsep : 2 < T^2 + a^2 + (T-a)^2) : 15*T - 4*a > 15 := by
  by_contra! h
  have hp : 0 ≤ 15 + (15*T - 4*a) := by linarith
  have hm : 0 ≤ 15 - (15*T - 4*a) := by linarith
  -- The difference of the two squared forms is 105*a*(T-2*a) + a^2.
  nlinarith only [hsep, mul_nonneg hm hp, mul_nonneg ha (sub_nonneg.mpr ht),
    sq_nonneg a]

theorem cut {T a : ℝ} (ha : 0 ≤ a) (ht : 2*a ≤ T)
    (hsep : 2 < T^2 + a^2 + (T-a)^2) : 4*T - a > 4 := by
  linarith only [sharp ha ht hsep, ha]

theorem one_lt_extent {T a : ℝ} (ha : 0 ≤ a) (ht : 2*a ≤ T)
    (hsep : 2 < T^2 + a^2 + (T-a)^2) : 1 < T := by
  linarith only [sharp ha ht hsep, ha]

/-- Sorting three entries requires only these six permutations. -/
private theorem sort_three (x y z : ℝ) :
    ∃ l m h : ℝ, l ≤ m ∧ m ≤ h ∧
      (l, m, h) ∈ [(x,y,z), (x,z,y), (y,x,z), (y,z,x), (z,x,y), (z,y,x)] := by
  rcases le_total x y with hxy | hyx
  · rcases le_total y z with hyz | hzy
    · exact ⟨x,y,z,hxy,hyz,by simp⟩
    · rcases le_total x z with hxz | hzx
      · exact ⟨x,z,y,hxz,hzy,by simp⟩
      · exact ⟨z,x,y,hzx,hxy,by simp⟩
  · rcases le_total x z with hxz | hzx
    · exact ⟨y,x,z,hyx,hxz,by simp⟩
    · rcases le_total y z with hyz | hzy
      · exact ⟨y,z,x,hyz,hzx,by simp⟩
      · exact ⟨z,y,x,hzy,hyx,by simp⟩

/-- Every zero-sum triple admits the angular coordinates after permuting its
entries and, if its middle entry is positive, reversing all signs. -/
theorem normalized_orientation {x y z : ℝ} (hsum : x + y + z = 0) :
    ∃ T a l m h : ℝ, 0 ≤ a ∧ 2*a ≤ T ∧
      (l, m, h) ∈ [(x,y,z), (x,z,y), (y,x,z), (y,z,x), (z,x,y), (z,y,x)] ∧
      ((T = h ∧ -a = m ∧ a-T = l) ∨ (T = -l ∧ -a = -m ∧ a-T = -h)) := by
  obtain ⟨l,m,h,hlm,hmh,hperm⟩ := sort_three x y z
  have hzero : l + m + h = 0 := by
    have hp := hperm
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hp
    rcases hp with he | he | he | he | he | he <;> cases he <;> linarith
  rcases le_total m 0 with hm | hm
  · exact ⟨h,-m,l,m,h,by linarith,by linarith,hperm,
      Or.inl ⟨rfl,by ring,by linarith⟩⟩
  · exact ⟨-l,m,l,m,h,hm,by linarith,hperm,
      Or.inr ⟨rfl,rfl,by linarith⟩⟩

end Disk27

/-! ## Branches -/

namespace Disk27

/-- The extent, linear cut, and sharper cut for the same ordered pair of
points and the same two coordinate indices. -/
def SeparationAt (u v : Fin 3 → ℝ) (t s : Fin 3) : Prop :=
  1 < u t - v t ∧
  4 < 4*(u t - v t) + (u s - v s) ∧
  15 < 15*(u t - v t) + 4*(u s - v s)

theorem separation_branches (x y : Fin 3 → ℝ)
    (hsum : x 0 + x 1 + x 2 = y 0 + y 1 + y 2)
    (hsep : 2 < (x 0-y 0)^2 + (x 1-y 1)^2 + (x 2-y 2)^2) :
    ∃ t s : Fin 3, t ≠ s ∧ (SeparationAt x y t s ∨ SeparationAt y x t s) := by
  let d (i : Fin 3) := x i - y i
  have hz : d 0 + d 1 + d 2 = 0 := by dsimp [d]; linarith only [hsum]
  obtain ⟨T,a,l,m,h,ha,ht,hperm,hor⟩ := normalized_orientation hz
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hperm
  have hnorm : 2 < l^2 + m^2 + h^2 := by
    change 2 < (d 0)^2 + (d 1)^2 + (d 2)^2 at hsep
    rcases hperm with he | he | he | he | he | he <;> cases he <;> linarith only [hsep]
  have hidx : ∃ il im ih : Fin 3, il ≠ im ∧ ih ≠ im ∧
      d il = l ∧ d im = m ∧ d ih = h := by
    rcases hperm with he | he | he | he | he | he
    · cases he; exact ⟨0,1,2,by decide,by decide,rfl,rfl,rfl⟩
    · cases he; exact ⟨0,2,1,by decide,by decide,rfl,rfl,rfl⟩
    · cases he; exact ⟨1,0,2,by decide,by decide,rfl,rfl,rfl⟩
    · cases he; exact ⟨1,2,0,by decide,by decide,rfl,rfl,rfl⟩
    · cases he; exact ⟨2,0,1,by decide,by decide,rfl,rfl,rfl⟩
    · cases he; exact ⟨2,1,0,by decide,by decide,rfl,rfl,rfl⟩
  obtain ⟨il,im,ih,hlm,hhm,el,em,eh⟩ := hidx
  have build (u v : Fin 3 → ℝ) (t s : Fin 3)
      (et : u t - v t = T) (es : u s - v s = -a)
      (hs : 2 < T^2 + a^2 + (T-a)^2) : SeparationAt u v t s := by
    unfold SeparationAt
    rw [et, es]
    exact ⟨one_lt_extent ha ht hs, by linarith only [cut ha ht hs],
      by linarith only [sharp ha ht hs]⟩
  rcases hor with ⟨eT,ea,er⟩ | ⟨eT,ea,er⟩
  · refine ⟨ih,im,hhm,Or.inl (build x y ih im (eh.trans eT.symm) (em.trans ea.symm) ?_)⟩
    rw [← er, ← ea, ← eT] at hnorm
    nlinarith only [hnorm]
  · refine ⟨il,im,hlm,Or.inr (build y x il im ?_ ?_ ?_)⟩
    · dsimp [d] at el
      linarith only [el,eT]
    · dsimp [d] at em
      linarith only [em,ea]
    · have el' : l = -T := by linarith only [eT]
      have em' : m = a := by linarith only [ea]
      have eh' : h = T-a := by linarith only [er]
      rw [el', em', eh'] at hnorm
      nlinarith only [hnorm]

end Disk27

/-! ## TwoCuts -/

namespace Disk27

/-- In the two possible orientations the smaller summand gives both cuts. -/
theorem two_cuts {T X Y : ℝ} (hsum : T = X+Y)
    (hx : 0 ≤ X) (hy : 0 ≤ Y) (hsep : 2 < T^2 + X^2 + Y^2) :
    1 < T ∧ ((4*T-X > 4 ∧ 15*T-4*X > 15) ∨ (4*T-Y > 4 ∧ 15*T-4*Y > 15)) := by
  rcases le_total X Y with hxy | hyx
  · have ht : 2*X ≤ T := by linarith
    have hs : 2 < T^2 + X^2 + (T-X)^2 := by
      rwa [show T-X = Y by linarith]
    exact ⟨one_lt_extent hx ht hs, Or.inl ⟨cut hx ht hs, sharp hx ht hs⟩⟩
  · have ht : 2*Y ≤ T := by linarith
    have hs : 2 < T^2 + Y^2 + (T-Y)^2 := by
      rw [show T-Y = X by linarith]
      linarith only [hsep]
    exact ⟨one_lt_extent hy ht hs, Or.inr ⟨cut hy ht hs, sharp hy ht hs⟩⟩

/-- If X were negative, then Y would lie in [0,1] and the squared
separation would equal 2Y² + 2TX ≤ 2. -/
private theorem summand_nonneg {T X Y : ℝ} (ht : 0 ≤ T) (hy : Y ≤ 1)
    (hsum : T = X+Y) (hs : 2 < T^2 + X^2 + Y^2) : 0 ≤ X := by
  by_contra! hneg
  have ha : 0 ≤ 1 + Y := by linarith
  have hb : 0 ≤ 1 - Y := by linarith
  have hid : T^2 + X^2 + Y^2 = 2*Y^2 + 2*T*X := by rw [hsum]; ring
  rw [hid] at hs
  nlinarith only [hs, mul_nonneg ha hb, mul_nonpos_of_nonneg_of_nonpos ht hneg.le]

theorem shared_edge_two_cuts {T X Y : ℝ} (hsum : T = X+Y)
    (ht : 0 ≤ T) (hx : X ≤ 1) (hy : Y ≤ 1) (hs : 2 < T^2 + X^2 + Y^2) :
    0 ≤ X ∧ 0 ≤ Y ∧ 1 < T ∧
      ((4*T-X > 4 ∧ 15*T-4*X > 15) ∨ (4*T-Y > 4 ∧ 15*T-4*Y > 15)) := by
  have hx' := summand_nonneg ht hy hsum hs
  have hy' : 0 ≤ Y := summand_nonneg ht hx (by linarith only [hsum])
    (by linarith only [hs])
  exact ⟨hx',hy',two_cuts hsum hx' hy' hs⟩

end Disk27

/-! ## Turns -/

/-! Local constraints for an ordered pair of cells. In each formula
(A,B,C) and (X,Y,Z) are the weights in the corresponding simplexes,
after choosing the displayed order of the three coordinate axes. -/
namespace Disk27

def Weights (a b c : ℝ) : Prop :=
  0 ≤ a ∧ 0 ≤ b ∧ 0 ≤ c ∧ a+b+c = 1

variable {A B C X Y Z : ℝ}

/-- Upright labels differ by (1,-1,0). -/
theorem upright_turn (hm : Weights A B C) (hn : Weights X Y Z)
    (h : 2 < (1+A-X)^2 + (B-Y-1)^2 + (C-Z)^2) : B+X < 1 := by
  obtain ⟨ha,hb,hc,hm⟩ := hm
  obtain ⟨hx,hy,hz,hn⟩ := hn
  by_contra! hbx
  have hs : 2 < (1+A-X)^2 + (1-B+Y)^2 + (Z-C)^2 := by nlinarith only [h]
  obtain ⟨_,_,ht,_⟩ := shared_edge_two_cuts (T:=1+A-X) (X:=1-B+Y) (Y:=Z-C)
    (by linarith) (by linarith) (by linarith) (by linarith) hs
  linarith

/-- Inverted labels with the same difference reverse the weight signs. -/
theorem inverted_turn (hm : Weights A B C) (hn : Weights X Y Z)
    (h : 2 < (1-A+X)^2 + (Y-B-1)^2 + (Z-C)^2) : A+Y < 1 := by
  have hb := upright_turn hn hm (by nlinarith only [h])
  linarith

/-- An upright and an inverted label meeting at a vertex. -/
theorem vertex_turn (hm : Weights A B C) (hn : Weights X Y Z)
    (h : 2 < (A+X)^2 + (B+Y)^2 + (C+Z-2)^2) : C+Z < 1 := by
  obtain ⟨ha,hb,hc,hm⟩ := hm
  obtain ⟨hx,hy,hz,hn⟩ := hn
  have hs : 2 < (2-C-Z)^2 + (A+X)^2 + (B+Y)^2 := by nlinarith only [h]
  have ht := (two_cuts (T:=2-C-Z) (X:=A+X) (Y:=B+Y)
    (by linarith) (by linarith) (by linarith) hs).1
  linarith

/-- Across a shared edge the common coordinate requires a lower sum. -/
theorem shared_edge (hm : Weights A B C) (hn : Weights X Y Z)
    (h : 2 < (A+X)^2 + (B+Y-1)^2 + (C+Z-1)^2) : 1 < A+X := by
  obtain ⟨ha,hb,hc,hm⟩ := hm
  obtain ⟨hx,hy,hz,hn⟩ := hn
  have hs : 2 < (A+X)^2 + (1-B-Y)^2 + (1-C-Z)^2 := by nlinarith only [h]
  exact (shared_edge_two_cuts (T:=A+X) (X:=1-B-Y) (Y:=1-C-Z)
    (by linarith) (by linarith) (by linarith) (by linarith) hs).2.2.1

end Disk27

/-! ## Label -/

namespace Disk27

def valid (k : ℕ) (u : Fin 3 → ℕ) : Prop :=
  u 0 + u 1 + u 2 + 1 = k ∨ u 0 + u 1 + u 2 + 2 = k

def inCell (u : Fin 3 → ℕ) (p : Fin 3 → ℝ) : Prop :=
  ∀ i, (u i : ℝ) ≤ p i ∧ p i ≤ (u i : ℝ) + 1

theorem exists_valid_cell {k : ℕ} (hk : 2 ≤ k) (p : Fin 3 → ℝ)
    (hp : ∀ i, 0 ≤ p i) (hs : p 0 + p 1 + p 2 = (k : ℝ)) :
    ∃ u, valid k u ∧ inCell u p := by
  let f : Fin 3 → ℕ := fun i => ⌊p i⌋₊
  have lo (i : Fin 3) : (f i : ℝ) ≤ p i := Nat.floor_le (hp i)
  have hi (i : Fin 3) : p i < (f i : ℝ) + 1 := Nat.lt_floor_add_one _
  have hL : f 0 + f 1 + f 2 ≤ k := by
    exact_mod_cast (show (f 0 : ℝ) + (f 1 : ℝ) + (f 2 : ℝ) ≤ (k : ℝ) by
      linarith only [hs, lo 0, lo 1, lo 2])
  have hU : k < f 0 + f 1 + f 2 + 3 := by
    exact_mod_cast (show (k : ℝ) < (f 0 : ℝ) + (f 1 : ℝ) + (f 2 : ℝ) + 3 by
      linarith only [hs, hi 0, hi 1, hi 2])
  by_cases he : f 0 + f 1 + f 2 = k
  · -- Every coordinate is integral. Lower one positive coordinate by one.
    have heR : (f 0 : ℝ) + (f 1 : ℝ) + (f 2 : ℝ) = (k : ℝ) := by
      exact_mod_cast he
    have integral (i : Fin 3) : p i = (f i : ℝ) := by
      rcases (by decide : ∀ j : Fin 3, j = 0 ∨ j = 1 ∨ j = 2) i with rfl | rfl | rfl <;>
        linarith only [hs, heR, lo 0, lo 1, lo 2]
    have pos : ∃ j : Fin 3, 0 < f j := by
      by_contra! h
      have h0 := h 0
      have h1 := h 1
      have h2 := h 2
      omega
    obtain ⟨j, hj⟩ := pos
    let u : Fin 3 → ℕ := fun i => if i = j then f i - 1 else f i
    refine ⟨u, Or.inl ?_, ?_⟩
    · fin_cases j <;> simp [u] at * <;> omega
    · intro i
      rw [integral i]
      by_cases hij : i = j
      · subst i
        have step : f j - 1 + 1 = f j := by omega
        have stepR : ((f j - 1 : ℕ) : ℝ) + 1 = (f j : ℝ) := by exact_mod_cast step
        simp only [u, ite_eq_left rfl]
        constructor <;> linarith only [stepR]
      · simp only [u, ite_eq_right hij]
        constructor <;> linarith
  · refine ⟨f, ?_, fun i => ⟨lo i, (hi i).le⟩⟩
    unfold valid
    omega

-- The hexagon bound uses the same-sign argument from the nine-disk proof.
private theorem label_hexagon {x y z : ℝ} (hs : x+y+z=0)
    (hx : |x| ≤ 1) (hy : |y| ≤ 1) (hz : |z| ≤ 1) :
    x^2 + y^2 + z^2 ≤ 2 := by
  have xx := sq_le_sq' (abs_le.mp hx).1 (abs_le.mp hx).2
  have yy := sq_le_sq' (abs_le.mp hy).1 (abs_le.mp hy).2
  have zz := sq_le_sq' (abs_le.mp hz).1 (abs_le.mp hz).2
  have same : 0 ≤ x*y ∨ 0 ≤ x*z ∨ 0 ≤ y*z := by
    rcases le_total 0 x with a | a
    · rcases le_total 0 y with b | b
      · exact Or.inl (mul_nonneg a b)
      rcases le_total 0 z with d | d
      · exact Or.inr (Or.inl (mul_nonneg a d))
      · exact Or.inr (Or.inr (mul_nonneg_of_nonpos_of_nonpos b d))
    · rcases le_total y 0 with b | b
      · exact Or.inl (mul_nonneg_of_nonpos_of_nonpos a b)
      rcases le_total z 0 with d | d
      · exact Or.inr (Or.inl (mul_nonneg_of_nonpos_of_nonpos a d))
      · exact Or.inr (Or.inr (mul_nonneg b d))
  rcases same with a | a | a
  · have eq : z = -(x+y) := by linarith
    rw [eq] at zz ⊢
    nlinarith
  · have eq : y = -(x+z) := by linarith
    rw [eq] at yy ⊢
    nlinarith
  · have eq : x = -(y+z) := by linarith
    rw [eq] at xx ⊢
    nlinarith

theorem same_cell_bound {k : ℕ} {u : Fin 3 → ℕ} {p q : Fin 3 → ℝ}
    (_hu : valid k u) (hp : inCell u p) (hq : inCell u q)
    (sp : p 0 + p 1 + p 2 = (k : ℝ)) (sq : q 0 + q 1 + q 2 = (k : ℝ)) :
    (p 0-q 0)^2 + (p 1-q 1)^2 + (p 2-q 2)^2 ≤ 2 := by
  have bound (i : Fin 3) : |p i - q i| ≤ 1 := by
    apply abs_le.mpr
    constructor <;> linarith only [(hp i).1, (hp i).2, (hq i).1, (hq i).2]
  exact label_hexagon (by linarith only [sp,sq]) (bound 0) (bound 1) (bound 2)

end Disk27

/-! ## Normalize -/

namespace Disk27

open LeapsInBounds.CircleInTriangle
open LeapsInBounds.Proofs.CircleInTriangleBasic

/-- Normalize a packing in a strictly undersized triangle to the side-
    `k` barycentric board. Its points have strict squared coordinate
    separation greater than two. -/
theorem normalize_packing {n k : ℕ} (hn : 2 ≤ n) (hk : 0 < k)
    {s : ℝ} (p : Fin n → Plane) (hp : IsPacking s p)
    (hs : s < 2 * (k : ℝ) + 2 * √3) :
    ∃ q : Fin n → Fin 3 → ℝ,
      (∀ i t, 0 ≤ q i t) ∧
      (∀ i, q i 0 + q i 1 + q i 2 = (k : ℝ)) ∧
      ∀ i j, i ≠ j →
        2 < (q i 0 - q j 0)^2 + (q i 1 - q j 1)^2 + (q i 2 - q j 2)^2 := by
  have pairBound (i j : Fin n) (hij : i ≠ j) :
      6 ≤ (a (p i) - a (p j))^2 + (b (p i) - b (p j))^2 +
          (c s (p i) - c s (p j))^2 := by
    have hd := four_le_dist_sq hp hij
    rw [dist_sq s] at hd
    linarith only [hd]
  let i₀ : Fin n := ⟨0, by omega⟩
  let i₁ : Fin n := ⟨1, by omega⟩
  have hdistinct : i₀ ≠ i₁ := by
    intro he
    have hv := congrArg Fin.val he
    change (0 : ℕ) = 1 at hv
    omega
  obtain ⟨h0a, h0b, h0c⟩ := nonneg (hp.2.1 i₀)
  obtain ⟨h1a, h1b, h1c⟩ := nonneg (hp.2.1 i₁)
  have hsum₀ := a_add_b_add_c s (p i₀)
  have hsum₁ := a_add_b_add_c s (p i₁)
  have hpos : 0 < h s := by
    have hnon : 0 ≤ h s := by linarith only [hsum₀, h0a, h0b, h0c]
    have hcap := core h0a h0b h0c h1a h1b h1c hsum₀ hsum₁
    have hpair := pairBound i₀ i₁ hdistinct
    rcases hnon.eq_or_lt with he | he
    · rw [← he] at hcap
      linarith only [hcap, hpair]
    · exact he
  have hsmall : h s < √3 * (k : ℝ) :=
    lt_of_not_ge (fun hlarge => (not_lt_of_ge (le_side hlarge)) hs)
  let z : ℝ := (k : ℝ) / h s
  have hkr : (0 : ℝ) < k := by exact_mod_cast hk
  have hz : 0 < z := div_pos hkr hpos
  have hzh : z * h s = k := div_mul_cancel₀ _ hpos.ne'
  have hscale : 1 < √3 * z := by
    have hscaled : 1 * h s < (√3 * z) * h s := calc
      1 * h s = h s := one_mul _
      _ < √3 * (k : ℝ) := hsmall
      _ = (√3 * z) * h s := by rw [mul_assoc, hzh]
    exact lt_of_mul_lt_mul_right hscaled hpos.le
  have hscaleSq : 1 < 3 * z^2 := by
    have hprod := mul_lt_mul_of_pos_right hscale (by linarith only [hscale] : 0 < √3 * z)
    have hiden : (√3 * z) * (√3 * z) = 3 * z^2 := by
      calc
        _ = (√3 * √3) * z^2 := by ring
        _ = _ := by rw [sqrt3_mul_self]
    linarith only [hprod, hscale, hiden]
  refine ⟨fun i => ![z * a (p i), z * b (p i), z * c s (p i)], ?_, ?_, ?_⟩
  · intro i t
    obtain ⟨ha, hb, hc⟩ := nonneg (hp.2.1 i)
    rcases (by decide : ∀ t : Fin 3, t = 0 ∨ t = 1 ∨ t = 2) t with rfl | rfl | rfl
    · exact mul_nonneg hz.le ha
    · exact mul_nonneg hz.le hb
    · exact mul_nonneg hz.le hc
  · intro i
    change z * a (p i) + z * b (p i) + z * c s (p i) = _
    rw [← mul_add, ← mul_add, a_add_b_add_c, hzh]
  · intro i j hij
    change 2 < (z * a (p i) - z * a (p j))^2 +
      (z * b (p i) - z * b (p j))^2 + (z * c s (p i) - z * c s (p j))^2
    calc
      2 < z^2 * 6 := by linarith only [hscaleSq]
      _ ≤ z^2 * _ := mul_le_mul_of_nonneg_left (pairBound i j hij) (sq_nonneg z)
      _ = _ := by ring

end Disk27

/-! ## Lattice -/

namespace Disk27

open LeapsInBounds LeapsInBounds.CircleInTriangle
open LeapsInBounds.Proofs.CircleInTriangleBasic (sqrt3_mul_self sqrt3_pos)

/-- In the reverse direction of the upstream center bound, these offsets
place the entire closed unit disk inside the three closed half-planes. -/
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

/-- The integer triangular-lattice norm takes positive integer values away
from the origin. -/
private theorem integer_norm {x y : ℤ} (hne : x ≠ 0 ∨ y ≠ 0) :
    1 ≤ x^2 + x*y + y^2 := by
  have hp : 0 < x^2 + x*y + y^2 := by
    by_cases hy : y = 0
    · subst y
      have hx : x ≠ 0 := by simpa using hne
      simpa using (sq_pos_of_ne_zero hx)
    · nlinarith only [sq_pos_of_ne_zero hy, sq_nonneg (2*x+y)]
  omega

private noncomputable def center (t : ℕ × ℕ) : Plane :=
  !₂[√3 + 2*(t.1 : ℝ) + t.2, 1 + √3*(t.2 : ℝ)]

private theorem disjoint_centers {t u : ℕ × ℕ} (hne : t ≠ u) :
    Disjoint (Metric.ball (center t) 1) (Metric.ball (center u) 1) := by
  obtain ⟨i,j⟩ := t
  obtain ⟨i',j'⟩ := u
  have hdiff : (i : ℤ) - i' ≠ 0 ∨ (j : ℤ) - j' ≠ 0 := by
    by_contra! h
    apply hne
    exact Prod.ext (by omega) (by omega)
  have hreal :
      (1 : ℝ) ≤ ((i : ℝ)-i')^2 + ((i : ℝ)-i')*((j : ℝ)-j') + ((j : ℝ)-j')^2 := by
    exact_mod_cast integer_norm hdiff
  apply (disjoint_ball_ball_iff one_pos one_pos).2
  rw [EuclideanSpace.dist_eq, Fin.sum_univ_two]
  simp only [Real.dist_eq, sq_abs]
  change 1 + 1 ≤ √((√3 + 2*(i : ℝ) + j - (√3 + 2*(i' : ℝ) + j'))^2 +
    (1 + √3*(j : ℝ) - (1 + √3*(j' : ℝ)))^2)
  have hid : (√3 + 2*(i : ℝ) + j - (√3 + 2*(i' : ℝ) + j'))^2 +
      (1 + √3*(j : ℝ) - (1 + √3*(j' : ℝ)))^2 =
      4*(((i : ℝ)-i')^2 + ((i : ℝ)-i')*((j : ℝ)-j') + ((j : ℝ)-j')^2) := by
    linear_combination ((j : ℝ)-j')^2 * sqrt3_mul_self
  rw [hid]
  calc (1 : ℝ) + 1 = √4 := by
         rw [show (4 : ℝ) = (1+1)^2 by norm_num, Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 1+1)]
    _ ≤ _ := Real.sqrt_le_sqrt (by linarith only [hreal])

/-- Any distinct labels (i,j) with i+j≤k give a packing; the implicit third
barycentric coordinate is k-i-j. -/
theorem lattice_upper {n k : ℕ} (f : Fin n → ℕ × ℕ)
    (hf : ∀ i, (f i).1 + (f i).2 ≤ k)
    (hd : ∀ i j, i ≠ j → f i ≠ f j) :
    UpperBound n (2*(k : ℝ) + 2*√3) := by
  refine ⟨fun i => center (f i), by positivity, ?_, ?_⟩
  · intro l
    apply disk_inside
    · change 1 ≤ 1 + √3*((f l).2 : ℝ)
      linarith only [mul_nonneg sqrt3_pos.le (Nat.cast_nonneg (α := ℝ) (f l).2)]
    · change 2 ≤ √3*(√3 + 2*((f l).1 : ℝ) + (f l).2) - (1 + √3*((f l).2 : ℝ))
      nlinarith only [sqrt3_mul_self, mul_nonneg sqrt3_pos.le (Nat.cast_nonneg (α := ℝ) (f l).1)]
    · change 2 ≤ √3*(2*(k : ℝ) + 2*√3 - (√3 + 2*((f l).1 : ℝ) + (f l).2)) -
        (1 + √3*((f l).2 : ℝ))
      have hsum : ((f l).1 : ℝ) + (f l).2 ≤ k := by exact_mod_cast hf l
      nlinarith only [sqrt3_mul_self, mul_nonneg sqrt3_pos.le (sub_nonneg.mpr hsum)]
  · exact fun i j hij => disjoint_centers (hd i j hij)

private def labels (k : ℕ) : List (ℕ × ℕ) :=
  (List.range (k+1)).flatMap fun i => (List.range (k+1-i)).map fun j => (i,j)

private def label {n : ℕ} (k : ℕ) (i : Fin n) : ℕ × ℕ :=
  (labels k).getD i.val (0,0)

theorem upper_twenty_seven : RadicalUpperBound 27 [(12,1),(2,3)] 1 := by
  have h := lattice_upper (n := 27) (k := 6) (label 6) (by decide) (by decide)
  norm_num [RadicalUpperBound, radical] at h ⊢
  exact h

theorem upper_twenty : RadicalUpperBound 20 [(10,1),(2,3)] 1 := by
  have h := lattice_upper (n := 20) (k := 5) (label 5) (by decide) (by decide)
  norm_num [RadicalUpperBound, radical] at h ⊢
  exact h

end Disk27

/-! ## Bridge -/

/-! The geometric implication of a complete family of finite obstructions.
The large premise about the actual supports is checked independently in
Python. This file does not use it as an axiom. -/
namespace Disk27
open LeapsInBounds LeapsInBounds.CircleInTriangle

abbrev Cell := Fin 3 → ℕ
abbrev Point := Fin 3 → ℝ

def separated (x y : Point) : Prop :=
  2 < (x 0-y 0)^2 + (x 1-y 1)^2 + (x 2-y 2)^2

def located (k : ℕ) (u : Cell) (p : Point) : Prop :=
  inCell u p ∧ p 0 + p 1 + p 2 = (k : ℝ)

/-- No assignment to these labels has the required pairwise separation. -/
def Forbidden (k : ℕ) (S : Finset Cell) : Prop :=
  ∀ x : Cell → Point, (∀ u ∈ S, located k u (x u)) →
    (∀ u ∈ S, ∀ v ∈ S, u ≠ v → separated (x u) (x v)) → False

/-- Every selection of n distinct labels fully contains a certified support. -/
def Exhaustive (k n : ℕ) (family : Finset (Finset Cell)) : Prop :=
  ∀ A : Finset Cell, A.card = n → (∀ u ∈ A, valid k u) →
    ∃ S ∈ family, S ⊆ A

theorem lower_of_cover {n k : ℕ} (hn : 2 ≤ n) (hk : 2 ≤ k)
    {family : Finset (Finset Cell)}
    (cover : Exhaustive k n family) (blocked : ∀ S ∈ family, Forbidden k S) :
    LowerBound n (2 * (k : ℝ) + 2 * √3) := by
  intro s p pack
  by_contra! h
  obtain ⟨q, nn, sums, far⟩ := normalize_packing hn (by omega : 0 < k) p pack h
  choose f good box using fun i => exists_valid_cell hk (q i) (nn i) (sums i)
  have inj : Function.Injective f := by
    intro i j eq
    by_contra ne
    have bi := box i
    rw [eq] at bi
    exact (not_lt_of_ge (same_cell_bound (good j) bi (box j) (sums i) (sums j))) (far i j ne)
  let A : Finset Cell := Finset.univ.image f
  have count : A.card = n := by
    rw [show A = Finset.univ.image f from rfl, Finset.card_image_of_injective _ inj]
    simp
  have legal (u : Cell) (hu : u ∈ A) : valid k u := by
    obtain ⟨i, _, rfl⟩ := Finset.mem_image.mp hu
    exact good i
  obtain ⟨S,cert,inside⟩ := cover A count legal
  have : Nonempty (Fin n) := ⟨⟨0, by omega⟩⟩
  let r := Function.invFun f
  have back (u : Cell) (hu : u ∈ S) : f (r u) = u := by
    obtain ⟨i, _, rfl⟩ := Finset.mem_image.mp (inside hu)
    exact congrArg f (Function.leftInverse_invFun inj i)
  apply blocked S cert (fun u => q (r u))
  · intro u hu
    have hb := box (r u)
    rw [back u hu] at hb
    exact ⟨hb,sums (r u)⟩
  · intro u hu v hv ne
    apply far
    intro eq
    exact ne ((back u hu).symm.trans ((congrArg f eq).trans (back v hv)))

theorem lower_twenty_seven_of_cover {family : Finset (Finset Cell)}
    (cover : Exhaustive 6 27 family) (blocked : ∀ S ∈ family, Forbidden 6 S) :
    RadicalLowerBound 27 [(12,1),(2,3)] 1 := by
  have h := lower_of_cover (by decide : 2 ≤ 27) (by decide : 2 ≤ 6) cover blocked
  norm_num [RadicalLowerBound, radical] at h ⊢
  exact h

theorem lower_twenty_of_cover {family : Finset (Finset Cell)}
    (cover : Exhaustive 5 20 family) (blocked : ∀ S ∈ family, Forbidden 5 S) :
    RadicalLowerBound 20 [(10,1),(2,3)] 1 := by
  have h := lower_of_cover (by decide : 2 ≤ 20) (by decide : 2 ≤ 5) cover blocked
  norm_num [RadicalLowerBound, radical] at h ⊢
  exact h

end Disk27

/-! ## Embedding -/

namespace Disk27

/-- Sum of the three barycentric coordinates, in the order used by the board. -/
def boardSum (a : Fin 3 → ℝ) : ℝ := a 0 + a 1 + a 2

private theorem boardSum_perm (f : Fin 3 ≃ Fin 3) (a : Fin 3 → ℝ) :
    boardSum (fun i => a (f i)) = boardSum a := by
  simpa [boardSum, Fin.sum_univ_three, add_assoc] using (Equiv.sum_comp f a)

/-- The permutation reads source coordinate `f i` for target coordinate `i`.
    Reflected labels have lower corner `w i - u (f i)`. -/
def mapsLabel (f : Fin 3 ≃ Fin 3) (reflected : Bool) (w : Fin 3 → ℝ)
    (u v : Fin 3 → ℕ) : Prop :=
  ∀ i, (v i : ℝ) =
    if reflected then w i - (u (f i) : ℝ) else w i + (u (f i) : ℝ)

/-- Inverse point map. Reflection exchanges the lower and upper faces of each box. -/
def pullPoint (f : Fin 3 ≃ Fin 3) (reflected : Bool) (w q : Fin 3 → ℝ)
    (j : Fin 3) : ℝ :=
  let i := f.symm j
  if reflected then w i + 1 - q i else q i - w i

theorem pullPoint_inCell {f : Fin 3 ≃ Fin 3} {b : Bool} {w q : Fin 3 → ℝ}
    {u v : Fin 3 → ℕ} (hm : mapsLabel f b w u v) (hq : inCell v q) :
    inCell u (pullPoint f b w q) := by
  intro j
  have hl := hm (f.symm j)
  have h0 := (hq (f.symm j)).1
  have h1 := (hq (f.symm j)).2
  cases b <;> simp [pullPoint] at hl ⊢ <;> constructor <;> linarith only [hl,h0,h1]

theorem pullPoint_boardSum {k K : ℕ} {f : Fin 3 ≃ Fin 3} {b : Bool}
    {w q : Fin 3 → ℝ} (hq : boardSum q = (K : ℝ))
    (hw : boardSum w = if b then (K : ℝ) + (k : ℝ) - 3 else (K : ℝ) - (k : ℝ)) :
    boardSum (pullPoint f b w q) = (k : ℝ) := by
  rw [← boardSum_perm f (pullPoint f b w q)]
  cases b <;> simp [boardSum, pullPoint] at hw hq ⊢ <;> linarith

def boardSquaredDifference (p q : Fin 3 → ℝ) : ℝ :=
  boardSum (fun i => (p i - q i)^2)

theorem pullPoint_squaredDifference (f : Fin 3 ≃ Fin 3) (b : Bool)
    (w p q : Fin 3 → ℝ) :
    boardSquaredDifference (pullPoint f b w p) (pullPoint f b w q) =
      boardSquaredDifference p q := by
  unfold boardSquaredDifference
  rw [← boardSum_perm f (fun j => (pullPoint f b w p j - pullPoint f b w q j)^2)]
  cases b <;> simp [boardSum, pullPoint]
  ring

/-- If two source cells are sent to the same target cell, their labels agree. -/
theorem mapsLabel_injective {f : Fin 3 ≃ Fin 3} {b : Bool} {w : Fin 3 → ℝ}
    {u₁ u₂ v : Fin 3 → ℕ} (h₁ : mapsLabel f b w u₁ v) (h₂ : mapsLabel f b w u₂ v) :
    u₁ = u₂ := by
  funext j
  have e₁ := h₁ (f.symm j)
  have e₂ := h₂ (f.symm j)
  have h : (u₁ j : ℝ) = (u₂ j : ℝ) := by
    cases b <;> simp at e₁ e₂ <;> linarith only [e₁,e₂]
  exact_mod_cast h

end Disk27

/-! ## Transfer -/

namespace Disk27

/-- Every target realization pulls back to a source realization. The formula for
    the label map is required only on the finite source support. -/
theorem forbidden_image {k K : ℕ} {S : Finset Cell} (blocked : Forbidden k S)
    {f : Fin 3 ≃ Fin 3} {b : Bool} {w : Point} {g : Cell → Cell}
    (hm : ∀ u ∈ S, mapsLabel f b w u (g u))
    (hw : boardSum w = if b then (K : ℝ) + (k : ℝ) - 3 else (K : ℝ) - (k : ℝ)) :
    Forbidden K (S.image g) := by
  intro x loc sep
  have image_mem {u : Cell} (hu : u ∈ S) : g u ∈ S.image g :=
    Finset.mem_image.mpr ⟨u, hu, rfl⟩
  apply blocked (fun u => pullPoint f b w (x (g u)))
  · intro u hu
    have h := loc (g u) (image_mem hu)
    exact ⟨pullPoint_inCell (hm u hu) h.1,
      pullPoint_boardSum (k := k) (K := K) (f := f) (q := x (g u)) h.2 hw⟩
  · intro u hu v hv hne
    have hne' : g u ≠ g v := by
      intro eq
      have h := hm u hu
      rw [eq] at h
      exact hne (mapsLabel_injective h (hm v hv))
    change 2 < boardSquaredDifference (pullPoint f b w (x (g u))) (pullPoint f b w (x (g v)))
    rw [pullPoint_squaredDifference]
    exact sep (g u) (image_mem hu) (g v) (image_mem hv) hne'

/-- A realization of a larger support would restrict to the forbidden subset. -/
theorem forbidden_superset {k : ℕ} {S T : Finset Cell}
    (blocked : Forbidden k S) (hST : S ⊆ T) : Forbidden k T := by
  intro x loc sep
  exact blocked x (fun u hu => loc u (hST hu))
    (fun u hu v hv => sep u (hST hu) v (hST hv))

end Disk27

/-! ## Dual -/

namespace Disk27

open scoped BigOperators

/-- A positive integer combination of strict affine inequalities cannot
    have a nonpositive upper bound on the product of the cell simplices.
    All coefficient bounds in the certificate are integer comparisons. -/
theorem dual_contradiction {r n : ℕ} (hr : 0 < r)
    (v : Fin r → Fin n → Fin 3 → ℤ) (c : Fin r → ℤ) (w : Fin r → ℕ)
    (hw : ∀ j, 0 < w j) (m : Fin n → Fin 3 → ℝ)
    (hm : ∀ i t, 0 ≤ m i t) (hsum : ∀ i, ∑ t, m i t = 1)
    (hstrict : ∀ j, 0 < (c j : ℝ) +
      ∑ i, ∑ t, m i t * (v j i t : ℝ))
    (b : Fin n → ℤ)
    (hcolumn : ∀ i t, ∑ j, (w j : ℤ) * v j i t ≤ b i)
    (hcertificate : (∑ j, (w j : ℤ) * c j) + (∑ i, b i) ≤ 0) : False := by
  let A (i : Fin n) (t : Fin 3) : ℝ := ∑ j, (w j : ℝ) * (v j i t : ℝ)
  have hA (i : Fin n) (t : Fin 3) : A i t ≤ (b i : ℝ) := by
    dsimp [A]
    exact_mod_cast hcolumn i t
  have hcell (i : Fin n) : (∑ t, m i t * A i t) ≤ (b i : ℝ) := calc
    (∑ t, m i t * A i t) ≤ ∑ t, m i t * (b i : ℝ) :=
      Finset.sum_le_sum fun t _ => mul_le_mul_of_nonneg_left (hA i t) (hm i t)
    _ = (b i : ℝ) := by rw [← Finset.sum_mul, hsum, one_mul]
  have hcombine :
      (∑ j, (w j : ℝ) * (∑ i, ∑ t, m i t * (v j i t : ℝ))) =
        ∑ i, ∑ t, m i t * A i t := by
    simp only [A, Finset.mul_sum]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro i _
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro t _
    apply Finset.sum_congr rfl
    intro j _
    ring
  have hpos : 0 < ∑ j, (w j : ℝ) *
      ((c j : ℝ) + ∑ i, ∑ t, m i t * (v j i t : ℝ)) := by
    apply Finset.sum_pos
    · intro j _
      have hwj : (0 : ℝ) < w j := by exact_mod_cast hw j
      exact mul_pos hwj (hstrict j)
    · exact ⟨⟨0, hr⟩, Finset.mem_univ _⟩
  simp only [mul_add, Finset.sum_add_distrib, hcombine] at hpos
  have hbound : (∑ j, (w j : ℝ) * (c j : ℝ)) + (∑ i, (b i : ℝ)) ≤ 0 := by
    exact_mod_cast hcertificate
  exact (not_lt_of_ge hbound) (lt_of_lt_of_le hpos
    (add_le_add (le_refl _) (Finset.sum_le_sum fun i _ => hcell i)))

end Disk27

/-! ## Tree -/

namespace Disk27

open scoped BigOperators

/-- An affine inequality is strict positivity of its offset plus the
    expected value of its three integer vertex coefficients at each cell. -/
structure AffineTerm (n : ℕ) where
  offset : ℤ
  vertex : Fin n → Fin 3 → ℤ

noncomputable def AffineTerm.eval {n : ℕ} (a : AffineTerm n)
    (m : Fin n → Fin 3 → ℝ) : ℝ :=
  (a.offset : ℝ) + ∑ i, ∑ t, m i t * (a.vertex i t : ℝ)

/-- A derivation excludes an active set of strict affine inequalities.
    A branch adds exactly its chosen alternative to the active set.
    A leaf records the integer data and the checks on those data. -/
inductive ExclusionTree {n : ℕ}
    (allowed : (d : ℕ) → (Fin d → AffineTerm n) → Prop) :
    Set (AffineTerm n) → Prop where
  | leaf (active : Set (AffineTerm n)) (r : ℕ) (hr : 0 < r)
      (terms : Fin r → AffineTerm n) (weights : Fin r → ℕ)
      (positive : ∀ j, 0 < weights j) (available : ∀ j, terms j ∈ active)
      (bounds : Fin n → ℤ)
      (columns : ∀ i t, ∑ j, (weights j : ℤ) * (terms j).vertex i t ≤ bounds i)
      (total : (∑ j, (weights j : ℤ) * (terms j).offset) + (∑ i, bounds i) ≤ 0) :
      ExclusionTree allowed active
  | branch (active : Set (AffineTerm n)) (d : ℕ) (arms : Fin d → AffineTerm n)
      (licensed : allowed d arms)
      (children : ∀ a, ExclusionTree allowed {t | t ∈ active ∨ t = arms a}) :
      ExclusionTree allowed active

/-- If all licensed disjunctions contain a true alternative at these
    simplex weights, a certified tree rules out its entire initial context. -/
theorem ExclusionTree.sound {n : ℕ}
    {allowed : (d : ℕ) → (Fin d → AffineTerm n) → Prop}
    {active : Set (AffineTerm n)} (tree : ExclusionTree allowed active)
    (m : Fin n → Fin 3 → ℝ)
    (hm : ∀ i t, 0 ≤ m i t) (hsum : ∀ i, ∑ t, m i t = 1)
    (hlicensed : ∀ d arms, allowed d arms → ∃ a : Fin d, 0 < (arms a).eval m) :
    (∀ t ∈ active, 0 < t.eval m) → False := by
  induction tree with
  | leaf active r hr terms weights positive available bounds columns total =>
    intro hactive
    exact dual_contradiction hr (fun j => (terms j).vertex) (fun j => (terms j).offset)
      weights positive m hm hsum (fun j => hactive (terms j) (available j))
      bounds columns total
  | branch active d arms licensed children ih =>
    intro hactive
    obtain ⟨a, ha⟩ := hlicensed d arms licensed
    apply ih a
    intro t ht
    change t ∈ active ∨ t = arms a at ht
    rcases ht with ht | rfl
    · exact hactive t ht
    · exact ha

end Disk27

/-! ## Weights -/

namespace Disk27

/-- Barycentric weights inside one small triangle, in the certificate's
coordinate order. -/
noncomputable def weightsAt (k : ℕ) (u : Cell) (x : Point) (i : Fin 3) : ℝ :=
  if u 0 + u 1 + u 2 + 1 = k then x i - (u i : ℝ) else (u i : ℝ) + 1 - x i

theorem weightsAt_simplex {k : ℕ} {u : Cell} {p : Point}
    (hu : valid k u) (hp : located k u p) :
    (∀ i, 0 ≤ weightsAt k u p i) ∧ (∑ i, weightsAt k u p i) = 1 := by
  obtain ⟨hb,hs⟩ := hp
  constructor
  · intro i
    unfold weightsAt
    split
    · exact sub_nonneg.mpr (hb i).1
    · exact sub_nonneg.mpr (hb i).2
  · rw [Fin.sum_univ_three]
    by_cases h : u 0 + u 1 + u 2 + 1 = k
    · have h' : (u 0 : ℝ) + u 1 + u 2 + 1 = k := by exact_mod_cast h
      simp only [weightsAt,h,↓reduceIte]
      linarith only [h',hs]
    · have g := hu.resolve_left h
      have g' : (u 0 : ℝ) + u 1 + u 2 + 2 = k := by exact_mod_cast g
      simp only [weightsAt,h,↓reduceIte]
      linarith only [g',hs]

/-- A nonempty finite collection of strict comparisons with no minimal
element is inconsistent. In a cycle, a and b are the two masses on a
shared edge. The upper comparison may also be internal to one simplex. -/
theorem comparison_cycle {n : ℕ} (hn : 0 < n) (a b : Fin n → ℝ)
    (low : ∀ i, 1 < a i + b i)
    (high : ∀ i, ∃ j, a i + b j ≤ 1) : False := by
  have ne : (Finset.univ : Finset (Fin n)).Nonempty :=
    ⟨⟨0, hn⟩, Finset.mem_univ _⟩
  obtain ⟨i, _, hmin⟩ := Finset.exists_min_image Finset.univ b ne
  obtain ⟨j, hj⟩ := high i
  linarith only [low i, hj, hmin j (Finset.mem_univ _)]

/-- The affine tree criterion expressed as a geometric obstruction.
The labels need only lie in the support. A specific tree may ignore
some cells of a larger support. -/
theorem forbidden_of_tree {k n : ℕ} {S : Finset Cell}
    (u : Fin n → Cell) (hu : ∀ i, u i ∈ S) (hv : ∀ i, valid k (u i))
    {allowed : (d : ℕ) → (Fin d → AffineTerm n) → Prop}
    {active : Set (AffineTerm n)}
    (tr : ExclusionTree allowed active)
    (rules : ∀ x : Cell → Point, (∀ a ∈ S, located k a (x a)) →
       (∀ a ∈ S, ∀ b ∈ S, a ≠ b → separated (x a) (x b)) →
       let m := fun i => weightsAt k (u i) (x (u i))
       (∀ d arms, allowed d arms → ∃ j : Fin d, 0 < (arms j).eval m) ∧
       (∀ t ∈ active, 0 < t.eval m)) :
    Forbidden k S := by
  intro x loc sep
  obtain ⟨licensed, initial⟩ := rules x loc sep
  have hs (i : Fin n) := weightsAt_simplex (hv i) (loc (u i) (hu i))
  exact tr.sound (fun i => weightsAt k (u i) (x (u i)))
    (fun i => (hs i).1) (fun i => (hs i).2) licensed initial

end Disk27

/-! ## Hitting -/

namespace Disk27

/-- A proof that every selection of n cells between must and may
contains one of the recorded supports.

After choosing a support S, any escaping selection has to omit at least
one of its cells. Branch on a lowest-ranked omitted cell x. Every earlier
member of S must be selected. Ties are allowed. -/
inductive CoverProof (n : ℕ) (family : Finset (Finset Cell)) :
    Finset Cell → Finset Cell → Prop where
  | small (must may : Finset Cell) (few : may.card < n) :
      CoverProof n family must may
  | incompatible (must may : Finset Cell) (bad : ¬must ⊆ may) :
      CoverProof n family must may
  | split (must may S : Finset Cell) (hs : S ∈ family) (rank : Cell → ℕ)
      (branches : ∀ x ∈ S, x ∉ must →
          CoverProof n family (must ∪ S.filter (fun y => rank y < rank x)) (may.erase x)) :
      CoverProof n family must may

theorem CoverProof.sound {n : ℕ} {family : Finset (Finset Cell)}
    {must may : Finset Cell} (pr : CoverProof n family must may)
    (A : Finset Cell) (hn : A.card = n) (lo : must ⊆ A) (hi : A ⊆ may) :
    ∃ S ∈ family, S ⊆ A := by
  induction pr with
  | small must may few =>
    have h := Finset.card_le_card hi
    omega
  | incompatible must may bad =>
    exact False.elim (bad (fun _ hx => hi (lo hx)))
  | split must may S hs rank branches ih =>
    by_cases h : S ⊆ A
    · exact ⟨S,hs,h⟩
    have ne : (S \ A).Nonempty := by
      by_contra he
      apply h
      intro x hx
      by_contra nx
      exact he ⟨x,Finset.mem_sdiff.mpr ⟨hx,nx⟩⟩
    obtain ⟨x,hx,hmin⟩ := Finset.exists_min_image (S \ A) rank ne
    obtain ⟨xs,xa⟩ := Finset.mem_sdiff.mp hx
    apply ih x xs (fun hm => xa (lo hm))
    · intro y hy
      rcases Finset.mem_union.mp hy with hm | he
      · exact lo hm
      obtain ⟨ys,lt⟩ := Finset.mem_filter.mp he
      by_contra ny
      exact (not_lt_of_ge (hmin y (Finset.mem_sdiff.mpr ⟨ys,ny⟩))) lt
    · intro y hy
      exact Finset.mem_erase.mpr ⟨fun eq => xa (eq ▸ hy),hi hy⟩

/-- The order on the board is exactly the order used to assign cell IDs.
The higher level comes first, then lexicographic order of the first two
coordinates in each level. -/
def levelCells (m : ℕ) : List Cell :=
  (List.range (m+1)).flatMap fun i =>
    (List.range (m+1-i)).map fun j => ![i,j,m-i-j]

def grid (k : ℕ) : List Cell := levelCells (k-1) ++ levelCells (k-2)

theorem mem_level {m : ℕ} {u : Cell} (hu : u 0 + u 1 + u 2 = m) : u ∈ levelCells m := by
  refine List.mem_flatMap.mpr ⟨u 0,List.mem_range.mpr (by omega),?_⟩
  refine List.mem_map.mpr ⟨u 1,List.mem_range.mpr (by omega),?_⟩
  funext t
  rcases (by decide : ∀ i : Fin 3, i = 0 ∨ i = 1 ∨ i = 2) t with rfl | rfl | rfl
  · rfl
  · rfl
  · change m - u 0 - u 1 = u 2
    omega

theorem mem_grid {k : ℕ} {u : Cell} (hu : valid k u) : u ∈ grid k := by
  apply List.mem_append.mpr
  rcases hu with h | h
  · exact Or.inl (mem_level (by omega))
  · exact Or.inr (mem_level (by omega))

theorem grid_sizes : (grid 5).length = 25 ∧ (grid 6).length = 36 := by decide

theorem exhaustive_of_cover_proof {k n : ℕ} {family : Finset (Finset Cell)}
    (pr : CoverProof n family ∅ (grid k).toFinset) : Exhaustive k n family := by
  intro A count hav
  exact pr.sound A count (Finset.empty_subset _) (fun u hu =>
    List.mem_toFinset.mpr (mem_grid (hav u hu)))

end Disk27

#print axioms Disk27.sharp
#print axioms Disk27.cut
#print axioms Disk27.one_lt_extent
#print axioms Disk27.normalized_orientation
#print axioms Disk27.separation_branches
#print axioms Disk27.two_cuts
#print axioms Disk27.shared_edge_two_cuts
#print axioms Disk27.upright_turn
#print axioms Disk27.inverted_turn
#print axioms Disk27.vertex_turn
#print axioms Disk27.shared_edge
#print axioms Disk27.exists_valid_cell
#print axioms Disk27.same_cell_bound
#print axioms Disk27.normalize_packing
#print axioms Disk27.lattice_upper
#print axioms Disk27.upper_twenty_seven
#print axioms Disk27.upper_twenty
#print axioms Disk27.lower_of_cover
#print axioms Disk27.lower_twenty_seven_of_cover
#print axioms Disk27.lower_twenty_of_cover
#print axioms Disk27.pullPoint_inCell
#print axioms Disk27.pullPoint_boardSum
#print axioms Disk27.pullPoint_squaredDifference
#print axioms Disk27.mapsLabel_injective
#print axioms Disk27.forbidden_image
#print axioms Disk27.forbidden_superset
#print axioms Disk27.dual_contradiction
#print axioms Disk27.ExclusionTree.sound
#print axioms Disk27.weightsAt_simplex
#print axioms Disk27.comparison_cycle
#print axioms Disk27.forbidden_of_tree
#print axioms Disk27.CoverProof.sound
#print axioms Disk27.mem_level
#print axioms Disk27.mem_grid
#print axioms Disk27.grid_sizes
#print axioms Disk27.exhaustive_of_cover_proof
