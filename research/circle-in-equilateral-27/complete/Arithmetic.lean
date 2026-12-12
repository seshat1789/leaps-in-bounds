import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Tactic.Ring

/-! Part of the 27-disk proof. Prepared by OpenAI Codex. -/

/-! ## Lanes -/

namespace K27

def B : ℕ := 2 ^ 96

def G : ℕ := 2 ^ 95

def limit : ℕ := 2 ^ 80

def digit (z i : ℕ) : ℕ := z / B ^ i % B

def Small (z m : ℕ) : Prop := ∀ i : ℕ, digit z i ≤ m

theorem base_pos : 0 < B := by decide

theorem base_gt_one : 1 < B := by decide

@[simp] theorem digit_zero (z : ℕ) : digit z 0 = z % B := by simp [digit]

theorem digit_succ (z i : ℕ) : digit z (i + 1) = digit (z / B) i := by
  simp only [digit, pow_succ, Nat.div_div_eq_div_mul, Nat.mul_comm B (B ^ i)]

theorem small_div {z m : ℕ} (h : Small z m) : Small (z / B) m :=
  fun i => (digit_succ z i) ▸ h (i + 1)

theorem digit_pow (j i : ℕ) : digit (B ^ j) i = if i = j then 1 else 0 := by
  induction j generalizing i with
  | zero =>
    cases i with
    | zero => simp [Nat.mod_eq_of_lt base_gt_one]
    | succ i =>
      rw [pow_zero, digit_succ, Nat.div_eq_of_lt base_gt_one]
      simp [digit]
  | succ j ih =>
    cases i with
    | zero => simp [pow_succ]
    | succ i =>
      rw [digit_succ, pow_succ, Nat.mul_div_cancel _ base_pos, ih]
      simp

theorem small_pow (j : ℕ) : Small (B ^ j) 1 := by
  intro i
  rw [digit_pow]
  split <;> decide

/-- Read both the low digit and the high part of a carry-free decomposition. -/
private theorem parts {z lo hi : ℕ} (he : z = lo + B * hi) (hlt : lo < B) :
    z % B = lo ∧ z / B = hi := by
  rw [he, Nat.add_mul_mod_self_left, Nat.add_mul_div_left _ _ base_pos,
    Nat.mod_eq_of_lt hlt, Nat.div_eq_of_lt hlt, Nat.zero_add]
  exact ⟨rfl, rfl⟩

private theorem add_parts {p q m n : ℕ} (hp : Small p m) (hq : Small q n)
    (h : m + n < B) :
    (p + q) % B = p % B + q % B ∧ (p + q) / B = p / B + q / B := by
  apply parts
  · calc
      p + q = (p % B + B * (p / B)) + (q % B + B * (q / B)) := by
        rw [Nat.mod_add_div, Nat.mod_add_div]
      _ = _ := by ring
  · exact lt_of_le_of_lt (Nat.add_le_add (by simpa using hp 0) (by simpa using hq 0)) h

theorem digit_add {p q m n : ℕ} (hp : Small p m) (hq : Small q n)
    (h : m + n < B) (i : ℕ) : digit (p + q) i = digit p i + digit q i := by
  induction i generalizing p q with
  | zero => simpa only [digit_zero] using (add_parts hp hq h).1
  | succ i ih =>
    simp only [digit_succ, (add_parts hp hq h).2]
    apply ih <;> first | exact small_div hp | exact small_div hq

theorem small_add {p q m n : ℕ} (hp : Small p m) (hq : Small q n)
    (h : m + n < B) : Small (p + q) (m + n) := by
  intro i
  rw [digit_add hp hq h]
  exact Nat.add_le_add (hp i) (hq i)

private theorem mul_parts {p m : ℕ} (w : ℕ) (hp : Small p m) (h : w * m < B) :
    (w * p) % B = w * (p % B) ∧ (w * p) / B = w * (p / B) := by
  apply parts
  · calc
      w * p = w * (p % B + B * (p / B)) := by rw [Nat.mod_add_div]
      _ = _ := by ring
  · exact lt_of_le_of_lt (Nat.mul_le_mul_left w (by simpa using hp 0)) h

theorem digit_mul {p m : ℕ} (w : ℕ) (hp : Small p m)
    (h : w * m < B) (i : ℕ) : digit (w * p) i = w * digit p i := by
  induction i generalizing p with
  | zero => simpa only [digit_zero] using (mul_parts w hp h).1
  | succ i ih =>
    simp only [digit_succ, (mul_parts w hp h).2]
    apply ih
    exact small_div hp

theorem small_mul {p m : ℕ} (w : ℕ) (hp : Small p m)
    (h : w * m < B) : Small (w * p) (w * m) := by
  intro i
  rw [digit_mul w hp h]
  exact Nat.mul_le_mul_left w (hp i)

end K27

/-! ## Linear -/

namespace K27

def cost (p : ℕ) : ℕ := p / B^108

def Good (x : ℕ → ℝ) (p : ℕ) : Prop :=
  cost p < limit → Small p (256*cost p) ∧
    (128 : ℝ)*36*(cost p : ℝ) <
      ∑ i ∈ Finset.range 108, (digit p i : ℝ)*x i

private theorem cost_lower (w p q : ℕ) :
    w*cost p + cost q ≤ cost (w*p+q) := by
  unfold cost
  apply (Nat.le_div_iff_mul_le (pow_pos base_pos 108)).2
  calc
    (w*(p/B^108) + q/B^108)*B^108 =
        w*((p/B^108)*B^108) + (q/B^108)*B^108 := by ring
    _ ≤ w*p+q := Nat.add_le_add
      (Nat.mul_le_mul_left w (Nat.div_mul_le_self p _)) (Nat.div_mul_le_self q _)

private theorem top_digit {p : ℕ} (h : cost p < limit) : digit p 108 = cost p := by
  change cost p % B = cost p
  exact Nat.mod_eq_of_lt (lt_of_lt_of_le h (by decide : limit ≤ B))

set_option maxRecDepth 4096 in
theorem acc {x : ℕ → ℝ} {p q : ℕ} (k : ℕ) (hp : Good x p) (hq : Good x q) :
    Good x ((k+1)*p+q) := by
  intro hlim
  have hl := cost_lower (k+1) p q
  have hboth : (k+1)*cost p + cost q < limit := lt_of_le_of_lt hl hlim
  have hpl : cost p < limit := by
    have h := hboth
    rw [Nat.succ_mul] at h
    omega
  have hql : cost q < limit := by omega
  obtain ⟨sp,vp⟩ := hp hpl
  obtain ⟨sq,vq⟩ := hq hql
  have hsumcap : (k+1)*(256*cost p) + 256*cost q < B := calc
    _ = 256*((k+1)*cost p + cost q) := by ring
    _ < 256*limit := Nat.mul_lt_mul_of_pos_left hboth (by decide)
    _ ≤ B := by decide
  have hmulcap : (k+1)*(256*cost p) < B := by omega
  have sw := small_mul (k+1) sp hmulcap
  have hd (i : ℕ) : digit ((k+1)*p+q) i = (k+1)*digit p i + digit q i := by
    rw [digit_add sw sq hsumcap, digit_mul (k+1) sp hmulcap]
  have he : cost ((k+1)*p+q) = (k+1)*cost p + cost q := by
    simpa only [top_digit hlim, top_digit hpl, top_digit hql] using hd 108
  constructor
  · have hs := small_add sw sq hsumcap
    rw [he, show 256*((k+1)*cost p + cost q) = (k+1)*(256*cost p) + 256*cost q by ring]
    exact hs
  · have ev :
        (∑ i ∈ Finset.range 108, (digit ((k+1)*p+q) i : ℝ)*x i) =
        ((k+1 : ℕ) : ℝ)*(∑ i ∈ Finset.range 108, (digit p i : ℝ)*x i) +
          ∑ i ∈ Finset.range 108, (digit q i : ℝ)*x i := by
      rw [Finset.mul_sum, ← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro i _
      rw [hd]
      push_cast
      ring
    rw [ev,he]
    calc
      (128 : ℝ)*36*(((k+1)*cost p + cost q : ℕ) : ℝ) =
          ((k+1 : ℕ) : ℝ)*(128*36*(cost p : ℝ)) + 128*36*(cost q : ℝ) := by
        push_cast
        ring
      _ < _ := add_lt_add (mul_lt_mul_of_pos_left vp
        (show (0:ℝ) < ((k+1 : ℕ) : ℝ) by positivity)) vq

end K27

/-! ## Slab -/

namespace K27

/-- The 36 consecutive base-B lanes starting at lane 36*t. -/
def slab (p t : ℕ) : ℕ := p / B^(36*t) % B^36

theorem slab_lt (p t : ℕ) : slab p t < B^36 :=
  Nat.mod_lt _ (pow_pos base_pos _)

private theorem digit_period (r q i : ℕ) :
    digit (r + B^i * (B*q)) i = digit r i := by
  simp only [digit, Nat.add_mul_div_left _ _ (pow_pos base_pos i), Nat.add_mul_mod_self_left]

private theorem digit_truncate (z n i : ℕ) (hi : i < n) :
    digit (z % B^n) i = digit z i := by
  let k := n - (i+1)
  have hn : n = i+1+k := by dsimp [k]; omega
  have factor : B^n = B^i * B * B^k := by rw [hn, pow_add, pow_succ]
  have decomp : z = z % B^n + B^i * (B * (B^k * (z / B^n))) := by
    calc
      z = z % B^n + B^n * (z / B^n) := (Nat.mod_add_div z (B^n)).symm
      _ = _ := by rw [factor]; ring
  calc
    digit (z % B^n) i =
        digit (z % B^n + B^i * (B * (B^k * (z / B^n)))) i :=
      (digit_period _ _ _).symm
    _ = digit z i := congrArg (fun x => digit x i) decomp.symm

theorem digit_slab (p t i : ℕ) (hi : i < 36) :
    digit (slab p t) i = digit p (36*t+i) := by
  unfold slab
  rw [digit_truncate _ _ _ hi]
  simp only [digit, pow_add, Nat.div_div_eq_div_mul]

theorem small_slab {p m : ℕ} (hp : Small p m) (t : ℕ) : Small (slab p t) m := by
  intro i
  by_cases hi : i < 36
  · rw [digit_slab p t i hi]
    exact hp _
  · have hlt : slab p t < B^i :=
      lt_of_lt_of_le (slab_lt p t) (Nat.pow_le_pow_right base_pos (by omega))
    simp [digit, Nat.div_eq_of_lt hlt]

/-- Splitting off a lane replaces its base-B coefficient by 1 modulo B-1.
    Record the quotient as a witness to avoid any modular-ring assumptions. -/
private theorem sum_remainder (n p : ℕ) (hp : p < B^n) :
    ∃ q : ℕ, p = (∑ i ∈ Finset.range n, digit p i) + (B-1)*q := by
  induction n generalizing p with
  | zero =>
    have hz : p = 0 := by simpa using hp
    exact ⟨0, by simp [hz]⟩
  | succ n ih =>
    have hq : p / B < B^n := (Nat.div_lt_iff_lt_mul base_pos).mpr (by
      simpa [pow_succ] using hp)
    obtain ⟨q, htail⟩ := ih (p / B) hq
    refine ⟨q + p / B, ?_⟩
    rw [Finset.sum_range_succ']
    simp only [digit_succ, digit_zero, Nat.mul_add]
    have hbase : B = (B - 1) + 1 := by have := base_pos; omega
    have split : B * (p / B) = p / B + (B-1)*(p / B) := by
      calc
        B * (p / B) = ((B-1)+1) * (p / B) := congrArg (fun a => a * (p / B)) hbase
        _ = _ := by ring
    have he := Nat.mod_add_div p B
    rw [split] at he
    omega

theorem digit_sum_mod {p m : ℕ} (hp : p < B^36) (sp : Small p m) (hm : 36*m < B-1) :
    p % (B-1) = ∑ i ∈ Finset.range 36, digit p i := by
  have bound : (∑ i ∈ Finset.range 36, digit p i) ≤ 36*m := by
    calc
      _ ≤ ∑ _i ∈ Finset.range 36, m := Finset.sum_le_sum (fun i _ => sp i)
      _ = _ := by simp
  obtain ⟨q, he⟩ := sum_remainder 36 p hp
  calc
    p % (B-1) = ((∑ i ∈ Finset.range 36, digit p i) + (B-1)*q) % (B-1) :=
      congrArg (fun a => a % (B-1)) he
    _ = _ := by rw [Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt (lt_of_le_of_lt bound hm)]

end K27

/-! ## Maximum -/

namespace K27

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

private theorem word_op (op : ℕ → ℕ → ℕ)
    (low : ∀ a b, op a b % B = op (a % B) (b % B))
    (high : ∀ a b, op a b / B = op (a / B) (b / B))
    (hzero : op 0 0 = 0) (n : ℕ) (f g : ℕ → ℕ)
    (hf : ∀ i, f i < B) (hg : ∀ i, g i < B) :
    op (word n f) (word n g) = word n (fun i => op (f i) (g i)) := by
  induction n generalizing f g with
  | zero => simpa [word] using hzero
  | succ n ih =>
    rw [← Nat.mod_add_div (op (word (n+1) f) (word (n+1) g)) B, low, high]
    simp only [word, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt (hf 0),
      Nat.mod_eq_of_lt (hg 0), Nat.add_mul_div_left _ _ base_pos,
      Nat.div_eq_of_lt (hf 0), Nat.div_eq_of_lt (hg 0), Nat.zero_add]
    rw [ih _ _ (fun i => hf (i+1)) (fun i => hg (i+1))]

private theorem word_and (n : ℕ) (f g : ℕ → ℕ)
    (hf : ∀ i, f i < B) (hg : ∀ i, g i < B) :
    word n f &&& word n g = word n (fun i => f i &&& g i) :=
  word_op (· &&& ·) (fun _ _ => Nat.and_mod_two_pow)
    (fun _ _ => Nat.and_div_two_pow) rfl n f g hf hg

private theorem word_xor (n : ℕ) (f g : ℕ → ℕ)
    (hf : ∀ i, f i < B) (hg : ∀ i, g i < B) :
    word n f ^^^ word n g = word n (fun i => f i ^^^ g i) :=
  word_op (· ^^^ ·) (fun _ _ => Nat.xor_mod_two_pow)
    (fun _ _ => Nat.xor_div_two_pow) rfl n f g hf hg

private theorem hiBit (v : ℕ) (hv : v < B) :
    v &&& G = if G ≤ v then G else 0 := by
  apply Nat.eq_of_testBit_eq
  intro i
  by_cases h : G ≤ v
  · rw [ite_eq_left h, Nat.testBit_and]
    by_cases ei : 95 = i
    · subst i
      have hv' : v.testBit 95 = true :=
        Nat.testBit_of_two_pow_le_and_two_pow_add_one_gt h hv
      simp [hv']
    · have he : G.testBit i = false := by
        unfold G
        rw [Nat.testBit_two_pow]
        simp [ei]
      simp [he]
  · rw [ite_eq_right h, Nat.testBit_and]
    by_cases ei : 95 = i
    · subst i
      have hv' : v.testBit 95 = false := Nat.testBit_lt_two_pow (Nat.lt_of_not_ge h)
      simp [hv']
    · have he : G.testBit i = false := by
        unfold G
        rw [Nat.testBit_two_pow]
        simp [ei]
      simp [he]

private def guardsN (n : ℕ) : ℕ := word n (fun _ => G)

/-- Select all n maxima using one comparison mask. Only the low 95 bits
    of each selected lane are needed because the input guard bits are zero. -/
private def laneMaxN (n p q : ℕ) : ℕ :=
  let flags := ((guardsN n) + p - q) &&& (guardsN n)
  q ^^^ ((p ^^^ q) &&& ((G-1) * (flags / G)))

set_option maxHeartbeats 850000 in
private theorem max_word (n p q : ℕ) (hp : p < B^n) (hq : q < B^n)
    (sp : Small p (G-1)) (sq : Small q (G-1)) :
    laneMaxN n p q = word n (fun i => max (digit p i) (digit q i)) := by
  let f := digit p
  let g := digit q
  let d := fun i => G + f i - g i
  let e := fun i => if g i ≤ f i then 1 else 0
  have hg0 : 0 < G := by decide
  have hbase : B = G+G := by decide
  have hgb : G < B := by omega
  have hf (i) : f i < G := by have := sp i; change digit p i < G; omega
  have hg (i) : g i < G := by have := sq i; change digit q i < G; omega
  have hfb (i) := lt_trans (hf i) hgb
  have hgb' (i) := lt_trans (hg i) hgb
  have hd (i) : d i < B := by dsimp [d]; have := hf i; omega
  have hgadd (i) : g i + d i = G + f i := by dsimp [d]; have := hg i; omega
  have wp : word n f = p := word_digits n p hp
  have wq : word n g = q := word_digits n q hq
  have wd : (guardsN n) + p - q = word n d := by
    have he : q + word n d = (guardsN n) + p := by
      rw [← wq, ← wp]
      unfold guardsN
      rw [word_add, word_add]
      exact congrArg (word n) (funext hgadd)
    omega
  have he (i) : (d i &&& G) = G * e i := by
    rw [hiBit _ (hd i)]
    by_cases h : g i ≤ f i
    · have h' : G ≤ d i := by dsimp [d]; omega
      simp [e, h, h']
    · have h' : ¬ G ≤ d i := by dsimp [d]; have := hg i; omega
      simp [e, h, h']
  have flags : (((guardsN n) + p - q) &&& (guardsN n)) / G = word n e := by
    rw [wd]
    unfold guardsN
    rw [word_and _ _ _ hd (fun _ => hgb), congrArg (word n) (funext he),
      ← word_mul, Nat.mul_div_cancel_left _ hg0]
  have maskB (i) : (G-1) * e i < B := by
    dsimp [e]
    split <;> simp only [Nat.mul_one, Nat.mul_zero] <;> omega
  have xorB (i) : f i ^^^ g i < B := Nat.xor_lt_two_pow (hfb i) (hgb' i)
  have pickedB (i) : ((f i ^^^ g i) &&& ((G-1)*e i)) < B :=
    lt_of_le_of_lt Nat.and_le_left (xorB i)
  have lane (i) : g i ^^^ ((f i ^^^ g i) &&& ((G-1)*e i)) = max (f i) (g i) := by
    by_cases h : g i ≤ f i
    · have hx : f i ^^^ g i < 2^95 := Nat.xor_lt_two_pow (hf i) (hg i)
      simp only [e, ite_eq_left h, Nat.mul_one, max_eq_left h]
      rw [show G = 2^95 by rfl, Nat.and_two_pow_sub_one_of_lt_two_pow hx,
        Nat.xor_comm (f i) (g i), ← Nat.xor_assoc, Nat.xor_self, Nat.zero_xor]
    · simp [e, h, max_eq_right (Nat.le_of_lt (Nat.lt_of_not_ge h))]
  unfold laneMaxN
  dsimp only
  rw [flags, word_mul, ← wp, ← wq, word_xor _ _ _ hfb hgb',
    word_and _ _ _ xorB maskB, word_xor _ _ _ hgb' pickedB]
  rw [wp, wq]
  exact congrArg (word n) (funext lane)

def laneMax (p q : ℕ) := laneMaxN 36 p q

theorem laneMax_lt {p q : ℕ} (hp : p < B^36) (hq : q < B^36)
    (sp : Small p (G-1)) (sq : Small q (G-1)) : laneMax p q < B^36 := by
  rw [laneMax, max_word 36 p q hp hq sp sq]
  exact word_bound 36 (fun i => max (digit p i) (digit q i)) (fun i => max_lt (Nat.mod_lt _ base_pos) (Nat.mod_lt _ base_pos))

theorem digit_laneMax {p q : ℕ} (hp : p < B^36) (hq : q < B^36)
    (sp : Small p (G-1)) (sq : Small q (G-1)) (i : ℕ) :
    digit (laneMax p q) i = max (digit p i) (digit q i) := by
  rw [laneMax, max_word 36 p q hp hq sp sq,
    digit_word 36 (fun j => max (digit p j) (digit q j)) (fun j => max_lt (Nat.mod_lt _ base_pos) (Nat.mod_lt _ base_pos))]
  split
  · rfl
  · rename_i h
    have zp := digit_word 36 (digit p) (fun j => Nat.mod_lt _ base_pos) i
    have zq := digit_word 36 (digit q) (fun j => Nat.mod_lt _ base_pos) i
    rw [word_digits _ _ hp, ite_eq_right h] at zp
    rw [word_digits _ _ hq, ite_eq_right h] at zq
    simp [zp, zq]

end K27

/-! ## Finish -/

namespace K27

set_option maxRecDepth 4096

def peaks (p : ℕ) := laneMax (laneMax (slab p 0) (slab p 1)) (slab p 2)

def reject (p : ℕ) : Bool :=
  decide (cost p < limit) && decide (peaks p % (B-1) ≤ 128*36*cost p)

def Valid (x : ℕ → ℝ) : Prop :=
  (∀ i < 108, 0 ≤ x i) ∧
  ∀ i < 36, x i + x (36+i) + x (72+i) = 1

private theorem max_small {a b d : ℕ} (ha : a < B^36) (hb : b < B^36)
    (sa : Small a d) (sb : Small b d) (hd : d ≤ G-1) :
    Small (laneMax a b) d := by
  intro i
  have ta : Small a (G-1) := fun j => le_trans (sa j) hd
  have tb : Small b (G-1) := fun j => le_trans (sb j) hd
  rw [digit_laneMax ha hb ta tb i]
  exact max_le (sa i) (sb i)

private theorem component {a b : ℕ} (ha : a < B^36) (hb : b < B^36)
    (sa : Small a (G-1)) (sb : Small b (G-1)) (i : ℕ) :
    digit a i ≤ digit (laneMax a b) i ∧ digit b i ≤ digit (laneMax a b) i := by
  rw [digit_laneMax ha hb sa sb i]
  exact ⟨le_max_left _ _, le_max_right _ _⟩

private theorem peak_bound {p d : ℕ} (sp : Small p d) (hd : d ≤ G-1) :
    peaks p < B^36 ∧ Small (peaks p) d ∧
    ∀ i < 36, digit p i ≤ digit (peaks p) i ∧
      digit p (36+i) ≤ digit (peaks p) i ∧ digit p (72+i) ≤ digit (peaks p) i := by
  have a := slab_lt p 0
  have b := slab_lt p 1
  have c := slab_lt p 2
  have sa := small_slab sp 0
  have sb := small_slab sp 1
  have sc := small_slab sp 2
  have relax {z : ℕ} (h : Small z d) : Small z (G-1) := fun j => le_trans (h j) hd
  have ab := laneMax_lt a b (relax sa) (relax sb)
  have sab := max_small a b sa sb hd
  refine ⟨laneMax_lt ab c (relax sab) (relax sc), max_small ab c sab sc hd, ?_⟩
  intro i hi
  have h := component a b (relax sa) (relax sb) i
  have h' := component ab c (relax sab) (relax sc) i
  have h0 := le_trans h.1 h'.1
  have h1 := le_trans h.2 h'.1
  have h2 := h'.2
  rw [digit_slab p 0 i hi, Nat.mul_zero, Nat.zero_add] at h0
  rw [digit_slab p 1 i hi, Nat.mul_one] at h1
  rw [digit_slab p 2 i hi] at h2
  exact ⟨h0,h1,h2⟩

private theorem split_sum (f : ℕ → ℝ) :
    ∑ i ∈ Finset.range 108, f i =
    ∑ i ∈ Finset.range 36, (f i + f (36+i) + f (72+i)) := by
  rw [show 108 = 72+36 from rfl, Finset.sum_range_add f,
    show 72 = 36+36 from rfl, Finset.sum_range_add f, Finset.sum_add_distrib,
    Finset.sum_add_distrib]

theorem close {x : ℕ → ℝ} {p : ℕ} (valid : Valid x) (h : Good x p)
    (ok : reject p = true) : False := by
  have ck : cost p < limit ∧ peaks p % (B-1) ≤ 128*36*cost p := by simpa [reject] using ok
  have hl := ck.1
  have hg : 256 * cost p ≤ G-1 := by unfold G; unfold limit at hl; omega
  have hm : 36 * (256 * cost p) < B-1 := by unfold B; unfold limit at hl; omega
  obtain ⟨sp,val⟩ := h hl
  obtain ⟨hp,sm,comp⟩ := peak_bound sp hg
  have top := ck.2
  rw [digit_sum_mod hp sm hm] at top
  rw [split_sum (fun i => (digit p i : ℝ)*x i)] at val
  have le : ∑ i ∈ Finset.range 36, (digit (peaks p) i : ℝ) ≤
      (128 : ℝ)*36*(cost p : ℝ) := by exact_mod_cast top
  refine (not_lt_of_ge (le_trans ?_ le)) val
  apply Finset.sum_le_sum
  intro i hi
  have ib := Finset.mem_range.mp hi
  obtain ⟨h0,h1,h2⟩ := comp i ib
  have L (j : ℕ) (hj : j < 108) (hk : digit p j ≤ digit (peaks p) i) :
      (digit p j : ℝ)*x j ≤ (digit (peaks p) i : ℝ)*x j :=
    mul_le_mul_of_nonneg_right (by exact_mod_cast hk) (valid.1 j hj)
  have rhs := add_le_add (add_le_add (L i (by omega) h0) (L (36+i) (by omega) h1))
    (L (72+i) (by omega) h2)
  rw [← mul_add, ← mul_add, valid.2 i ib, mul_one] at rhs
  exact rhs

end K27
