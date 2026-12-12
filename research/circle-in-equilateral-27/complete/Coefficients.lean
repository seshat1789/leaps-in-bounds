import LeapsInBounds.Proofs.Packing27.Arithmetic

/-! Part of the 27-disk proof. Prepared by OpenAI Codex. -/

/-! ## Offset -/

namespace K27

set_option maxRecDepth 4096

noncomputable def score (x : ℕ → ℝ) (p : ℕ) : ℝ :=
  ∑ i ∈ Finset.range 108, (digit p i : ℝ)*x i

def units : ℕ := (B^108-1)/(B-1)

def encode (p q : ℕ) : ℕ := B^108 + 128*units + p - q

private def word : ℕ → (ℕ → ℕ) → ℕ
  | 0, _ => 0
  | n+1, f => f 0 + B * word n (fun i => f (i+1))

private theorem word_add (n : ℕ) (f g : ℕ → ℕ) :
    word n f + word n g = word n (fun i => f i + g i) := by
  induction n generalizing f g with
  | zero => simp [word]
  | succ n ih =>
    simp only [word]
    rw [← ih]
    ring

private theorem word_mul (n a : ℕ) (f : ℕ → ℕ) :
    a * word n f = word n (fun i => a * f i) := by
  induction n generalizing f with
  | zero => simp [word]
  | succ n ih =>
    simp only [word]
    rw [← ih]
    ring

private theorem word_bound (n : ℕ) (f : ℕ → ℕ) (hf : ∀ i, f i < B) :
    word n f < B^n := by
  induction n generalizing f with
  | zero => simp [word]
  | succ n ih =>
    have ht := ih (fun i => f (i+1)) (fun i => hf (i+1))
    have hu := Nat.mul_le_mul_left B (Nat.succ_le_of_lt ht)
    rw [Nat.mul_succ] at hu
    rw [word, pow_succ, Nat.mul_comm (B^n) B]
    have := hf 0
    omega

private theorem digit_word (n : ℕ) (f : ℕ → ℕ) (hf : ∀ i, f i < B) (i : ℕ) :
    digit (word n f) i = if i < n then f i else 0 := by
  induction n generalizing f i with
  | zero => simp [word, digit]
  | succ n ih =>
    cases i with
    | zero => simp [word, Nat.mod_eq_of_lt (hf 0)]
    | succ i =>
      rw [digit_succ, word, Nat.add_mul_div_left _ _ base_pos, Nat.div_eq_of_lt (hf 0),
        Nat.zero_add, ih _ (fun j => hf (j+1))]
      simp

private theorem word_digits (n z : ℕ) (hz : z < B^n) : word n (digit z) = z := by
  induction n generalizing z with
  | zero =>
    simp only [pow_zero] at hz
    simp [word, show z = 0 by omega]
  | succ n ih =>
    have hq : z / B < B^n := (Nat.div_lt_iff_lt_mul base_pos).mpr (by simpa [pow_succ] using hz)
    simp only [word, digit_zero, digit_succ, ih _ hq, Nat.mod_add_div]

private theorem units_identity (n : ℕ) :
    (B-1)*word n (fun _ => 1) + 1 = B^n := by
  induction n with
  | zero => simp [word]
  | succ n ih =>
    have hb : (B-1)+1 = B := by have := base_pos; omega
    change (B-1)*(1 + B*word n (fun _ => 1)) + 1 = B^(n+1)
    calc
      _ = ((B-1)+1) + B*((B-1)*word n (fun _ => 1)) := by ring
      _ = B*((B-1)*word n (fun _ => 1)+1) := by rw [hb]; ring
      _ = B^(n+1) := by rw [ih,pow_succ,Nat.mul_comm]

private theorem units_word : units = word 108 (fun _ => 1) := by
  have h := units_identity 108
  have he : B^108-1 = (B-1)*word 108 (fun _ => 1) := by omega
  unfold units
  rw [he, Nat.mul_div_cancel_left _ (show 0 < B-1 by have := base_gt_one; omega)]

theorem encode_good {x : ℕ → ℝ} {p q : ℕ}
    (tot : ∑ i ∈ Finset.range 108, x i = 36) (pl : p < B^108) (ql : q < B^108)
    (sp : Small p 128) (sq : Small q 128) (h : score x q < score x p) :
    Good x (encode p q) := by
  let f (i : ℕ) := 128 + digit p i - digit q i
  have bound (i : ℕ) : f i ≤ 256 := by
    dsimp [f]
    have := sp i
    omega
  have fb (i : ℕ) : f i < B := lt_of_le_of_lt (bound i) (by decide : 256 < B)
  have addback (i : ℕ) : digit q i + f i = 128 + digit p i := by
    dsimp [f]
    have := sq i
    omega
  have hpq : q + word 108 f = 128*units + p := by
    calc
      _ = word 108 (digit q) + word 108 f := by rw [word_digits 108 q ql]
      _ = word 108 (fun i => digit q i + f i) := word_add _ _ _
      _ = word 108 (fun i => 128 + digit p i) := congrArg (word 108) (funext addback)
      _ = 128*word 108 (fun _ => 1) + word 108 (digit p) := by
        simp only [word_mul,word_add,Nat.mul_one]
      _ = 128*units + p := by rw [units_word,word_digits 108 p pl]
  have he : encode p q = B^108 + word 108 f := by unfold encode; omega
  have wb := word_bound 108 f fb
  have hc : cost (encode p q) = 1 := by
    have decomp : encode p q = word 108 f + B^108*1 := by rw [he]; ring
    unfold cost
    rw [decomp,Nat.add_mul_div_left _ _ (pow_pos base_pos _),Nat.div_eq_of_lt wb,Nat.zero_add]
  have sw : Small (word 108 f) 256 := by
    intro i
    rw [digit_word _ _ fb]
    split
    · exact bound i
    · decide
  have digits (i : ℕ) : digit (encode p q) i =
      (if i = 108 then 1 else 0) + (if i < 108 then f i else 0) := by
    rw [he,digit_add (small_pow 108) sw (by decide),digit_pow,digit_word _ _ fb]
  intro _
  constructor
  · rw [hc,Nat.mul_one]
    intro i
    rw [digits]
    by_cases hi : i < 108
    · simp [hi,show i ≠ 108 by omega,bound i]
    · simp only [hi,↓reduceIte,Nat.add_zero]
      split <;> decide
  · have hs : score x (encode p q) + score x q =
        128 * (∑ i ∈ Finset.range 108, x i) + score x p := by
      unfold score
      rw [← Finset.sum_add_distrib, Finset.mul_sum, ← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro i hi
      have il := Finset.mem_range.mp hi
      have ed : digit (encode p q) i = f i := by simp [digits,il,show i ≠ 108 by omega]
      have hr : (digit q i : ℝ) + (f i : ℝ) = 128 + (digit p i : ℝ) := by
        exact_mod_cast addback i
      rw [ed, ← add_mul, add_comm (f i : ℝ), hr, add_mul]
    rw [tot] at hs
    change 128*36*(cost (encode p q) : ℝ) < score x (encode p q)
    rw [hc]
    rw [Nat.cast_one, mul_one]
    have cancel (a b c d : ℝ) (e : a+b = c+d) (l : b < d) : c < a := by
      linarith only [e, l]
    exact cancel _ _ _ _ hs h

end K27

/-! ## Points -/

namespace K27

/-- A word uses at most 108 lanes, has the stated uniform digit bound,
    and evaluates to the given real affine expression. -/
def Models (x : ℕ → ℝ) (p : ℕ) (u : ℝ) (m : ℕ) : Prop :=
  p < B^108 ∧ Small p m ∧ score x p = u

theorem point_ok (x : ℕ → ℝ) (i : ℕ) (hi : i < 108) : Models x (B^i) (x i) 1 := by
  refine ⟨Nat.pow_lt_pow_right base_gt_one hi, small_pow i, ?_⟩
  simp [score, digit_pow, Finset.mem_range, hi, eq_comm]

private theorem discard_top {z : ℕ} (h : z < B^108 * B) (hd : digit z 108 = 0) :
    z < B^108 := by
  have hq : z / B^108 < B := (Nat.div_lt_iff_lt_mul (pow_pos base_pos 108)).mpr
    (by simpa only [Nat.mul_comm B (B^108)] using h)
  change z / B^108 % B = 0 at hd
  rw [Nat.mod_eq_of_lt hq] at hd
  have hz := (Nat.div_lt_iff_lt_mul (pow_pos base_pos 108)).mp
    (show z / B^108 < 1 by omega)
  simpa using hz

private theorem top_zero {p : ℕ} (hp : p < B^108) : digit p 108 = 0 := by
  simp [digit, Nat.div_eq_of_lt hp]

theorem plus_ok {x : ℕ → ℝ} {p q m n : ℕ} {u w : ℝ}
    (hp : Models x p u m) (hq : Models x q w n) (h : m+n < B) :
    Models x (p+q) (u+w) (m+n) := by
  obtain ⟨pl, sp, ep⟩ := hp
  obtain ⟨ql, sq, eq⟩ := hq
  refine ⟨discard_top ?_ ?_, small_add sp sq h, ?_⟩
  · have hb := Nat.mul_le_mul_left (B^108) (show 2 ≤ B by decide)
    omega
  · rw [digit_add sp sq h, top_zero pl, top_zero ql]
  · rw [← ep, ← eq]
    simp only [score, digit_add sp sq h, Nat.cast_add, add_mul, Finset.sum_add_distrib]

private theorem zero_of_small {p : ℕ} (n : ℕ) (hp : p < B^n) (hs : Small p 0) : p = 0 := by
  induction n generalizing p with
  | zero => simpa using hp
  | succ n ih =>
    have hq : p/B < B^n := (Nat.div_lt_iff_lt_mul base_pos).mpr (by simpa [pow_succ] using hp)
    have ht := ih hq (small_div hs)
    have hl : p%B = 0 := Nat.eq_zero_of_le_zero (by simpa using hs 0)
    simpa [ht, hl] using (Nat.mod_add_div p B).symm

theorem times_ok {x : ℕ → ℝ} {p m : ℕ} {u : ℝ}
    (a : ℕ) (hp : Models x p u m) (h : a*m < B) :
    Models x (a*p) ((a:ℝ)*u) (a*m) := by
  obtain ⟨pl, sp, ep⟩ := hp
  refine ⟨?_, small_mul a sp h, ?_⟩
  · rcases Nat.eq_zero_or_pos m with rfl | hm
    · rw [zero_of_small 108 pl sp, Nat.mul_zero]
      exact pow_pos base_pos _
    · apply discard_top
      · have al : a ≤ a*m := by simpa using Nat.mul_le_mul_left a hm
        calc
          a*p ≤ B*p := Nat.mul_le_mul_right p (by omega)
          _ < B * B^108 := Nat.mul_lt_mul_of_pos_left pl base_pos
          _ = _ := Nat.mul_comm _ _
      · rw [digit_mul a sp h, top_zero pl, Nat.mul_zero]
  · rw [← ep]
    simp only [score, digit_mul a sp h, Nat.cast_mul, mul_assoc, Finset.mul_sum]

theorem one_ok {x : ℕ → ℝ} (v : Valid x) : Models x (1+B^36+B^72) 1 1 := by
  have a := point_ok x 0 (by decide)
  have b := point_ok x 36 (by decide)
  have c := point_ok x 72 (by decide)
  have ab := plus_ok a b (by decide)
  have abc := plus_ok ab c (by decide)
  change Models x (B^0+B^36+B^72) 1 1
  refine ⟨abc.1, ?_, ?_⟩
  · intro j
    rw [digit_add ab.2.1 c.2.1 (by decide), digit_add a.2.1 b.2.1 (by decide)]
    simp only [digit_pow]
    split_ifs <;> omega
  · exact abc.2.2.trans (by simpa using v.2 0 (by decide))

private theorem sum_valid {x : ℕ → ℝ} (v : Valid x) :
    ∑ i ∈ Finset.range 108, x i = 36 := by
  have hs : ∑ i ∈ Finset.range 108, x i =
      ∑ i ∈ Finset.range 36, (x i + x (36+i) + x (72+i)) := by
    rw [show 108 = 72+36 from rfl, Finset.sum_range_add x,
      show 72 = 36+36 from rfl, Finset.sum_range_add x, Finset.sum_add_distrib,
      Finset.sum_add_distrib]
  rw [hs]
  calc
    _ = ∑ _i ∈ Finset.range 36, (1:ℝ) :=
      Finset.sum_congr rfl (fun i hi => v.2 i (Finset.mem_range.mp hi))
    _ = _ := by simp

theorem of_models {x : ℕ → ℝ} {p q m n : ℕ} {u w : ℝ} (v : Valid x)
    (hp : Models x p u m) (hq : Models x q w n)
    (hm : m ≤ 128) (hn : n ≤ 128) (hlt : w < u) : Good x (encode p q) :=
  encode_good (sum_valid v) hp.1 hq.1
    (fun i => (hp.2.1 i).trans hm) (fun i => (hq.2.1 i).trans hn)
    (by rwa [hp.2.2, hq.2.2])

end K27

/-! ## Facts -/

namespace K27

def dom (i j : ℕ) := encode (B^i) (B^j)
def edge (i j : ℕ) := encode (B^i+B^j) (1+B^36+B^72)
def turn (i j : ℕ) := encode (1+B^36+B^72) (B^i+B^j)
def cut (i j k l : ℕ) := encode (4*(B^i+B^j)+(B^k+B^l)) (5*(1+B^36+B^72))
def sharp (i j k l : ℕ) := encode (15*(B^i+B^j)+4*(B^k+B^l)) (19*(1+B^36+B^72))

theorem dom_ok {x : ℕ → ℝ} (v : Valid x) (i j : ℕ) (hi : i < 108) (hj : j < 108)
    (h : x i > x j) : Good x (dom i j) :=
  of_models v (point_ok x i hi) (point_ok x j hj) (by decide) (by decide) h

theorem edge_ok {x : ℕ → ℝ} (v : Valid x) (i j : ℕ) (hi : i < 108) (hj : j < 108)
    (h : x i + x j > 1) : Good x (edge i j) :=
  of_models v (plus_ok (point_ok x i hi) (point_ok x j hj) (by decide))
    (one_ok v) (by decide) (by decide) h

theorem turn_ok {x : ℕ → ℝ} (v : Valid x) (i j : ℕ) (hi : i < 108) (hj : j < 108)
    (h : x i + x j < 1) : Good x (turn i j) :=
  of_models v (one_ok v) (plus_ok (point_ok x i hi) (point_ok x j hj) (by decide))
    (by decide) (by decide) h

theorem cut_ok {x : ℕ → ℝ} (v : Valid x) (i j k l : ℕ)
    (hi : i < 108) (hj : j < 108) (hk : k < 108) (hl : l < 108)
    (h : 4*(x i+x j)+x k+x l > 5) : Good x (cut i j k l) := by
  have a := plus_ok (point_ok x i hi) (point_ok x j hj) (by decide)
  have b := plus_ok (point_ok x k hk) (point_ok x l hl) (by decide)
  apply of_models v (plus_ok (times_ok 4 a (by decide)) b (by decide))
    (times_ok 5 (one_ok v) (by decide)) (by decide) (by decide)
  push_cast
  linarith only [h]

theorem sharp_ok {x : ℕ → ℝ} (v : Valid x) (i j k l : ℕ)
    (hi : i < 108) (hj : j < 108) (hk : k < 108) (hl : l < 108)
    (h : 15*(x i+x j)+4*(x k+x l) > 19) : Good x (sharp i j k l) := by
  have a := plus_ok (point_ok x i hi) (point_ok x j hj) (by decide)
  have b := plus_ok (point_ok x k hk) (point_ok x l hl) (by decide)
  apply of_models v (plus_ok (times_ok 15 a (by decide)) (times_ok 4 b (by decide)) (by decide))
    (times_ok 19 (one_ok v) (by decide)) (by decide) (by decide)
  push_cast
  linarith only [h]

end K27

/-! ## Extra -/

namespace K27

def reverseCut (i j k l : ℕ) :=
  encode (4*(1+B^36+B^72)) (4*(B^i+B^j)+(B^k+B^l))

def sideA (w z i j k l : ℕ) :=
  encode (w*B^i + z*B^l) (w*B^j + z*(B^k + (1+B^36+B^72)))

def sideB (w z i j k l : ℕ) :=
  encode (w*B^i + z*(B^k+B^j)) (w*B^j + z*(B^l+B^i))

theorem reverseCut_ok {x : ℕ → ℝ} (v : Valid x) (i j k l : ℕ)
    (hi : i < 108) (hj : j < 108) (hk : k < 108) (hl : l < 108)
    (h : 4*(x i+x j)+(x k+x l) < 4) : Good x (reverseCut i j k l) := by
  have a := plus_ok (point_ok x i hi) (point_ok x j hj) (by decide)
  have b := plus_ok (point_ok x k hk) (point_ok x l hl) (by decide)
  apply of_models v (times_ok 4 (one_ok v) (by decide))
    (plus_ok (times_ok 4 a (by decide)) b (by decide)) (by decide) (by decide)
  simpa using h

theorem sideA_ok {x : ℕ → ℝ} (v : Valid x) (w z i j k l : ℕ)
    (hw : w ≤ 15) (hz : z ≤ 4)
    (hi : i < 108) (hj : j < 108) (hk : k < 108) (hl : l < 108)
    (h : (w:ℝ)*(1+x i-x j) - (z:ℝ)*(1+x k-x l) > (w:ℝ)) :
    Good x (sideA w z i j k l) := by
  have cap : 128 < B := by decide
  have wi := times_ok w (point_ok x i hi) (by omega)
  have wj := times_ok w (point_ok x j hj) (by omega)
  have zl := times_ok z (point_ok x l hl) (by omega)
  have k1 := plus_ok (point_ok x k hk) (one_ok v) (by decide)
  have zk := times_ok z k1 (by omega)
  apply of_models v (plus_ok wi zl (by omega)) (plus_ok wj zk (by omega))
    (by omega) (by omega)
  ring_nf at h ⊢
  linarith only [h]

theorem sideB_ok {x : ℕ → ℝ} (v : Valid x) (w z i j k l : ℕ)
    (hw : w ≤ 15) (hz : z ≤ 4)
    (hi : i < 108) (hj : j < 108) (hk : k < 108) (hl : l < 108)
    (h : (w:ℝ)*(1+x i-x j) + (z:ℝ)*((1+x k-x l)-(1+x i-x j)) > (w:ℝ)) :
    Good x (sideB w z i j k l) := by
  have cap : 128 < B := by decide
  have wi := times_ok w (point_ok x i hi) (by omega)
  have wj := times_ok w (point_ok x j hj) (by omega)
  have kj := plus_ok (point_ok x k hk) (point_ok x j hj) (by decide)
  have li := plus_ok (point_ok x l hl) (point_ok x i hi) (by decide)
  have zkj := times_ok z kj (by omega)
  have zli := times_ok z li (by omega)
  apply of_models v (plus_ok wi zkj (by omega)) (plus_ok wj zli (by omega))
    (by omega) (by omega)
  ring_nf at h ⊢
  linarith only [h]

end K27
