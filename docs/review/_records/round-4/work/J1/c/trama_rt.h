// Run-time support for TRAMA translated to C (spike). One instance of each container per element type, by macro.
#ifndef TRAMA_RT_H
#define TRAMA_RT_H
#include <setjmp.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef int64_t Int;
typedef uint64_t Nat;
typedef int64_t Time;
typedef const char* Pos;

// ---- panics. Inside a law the runner arms tr_jmp; what was live at the panic leaks.
static jmp_buf tr_jmp;
static bool tr_jmp_on = false;
static const char *tr_panic_kind, *tr_panic_pos;
_Noreturn __attribute__((cold, noinline)) static void tr_panic(const char* kind, Pos pos) {
  if (tr_jmp_on) { tr_panic_kind = kind; tr_panic_pos = pos; longjmp(tr_jmp, 1); }
  fprintf(stderr, "T7002 %s at %s\n", kind, pos);
  exit(70);
}
static inline void* tr_alloc(size_t n) { void* p = malloc(n ? n : 1); if (!p) abort(); return p; }

// ---- checked integers
#define TR_CHECKED(T, S) \
  static inline T tr_add_##S(T a, T b, Pos p) { T r; if (__builtin_add_overflow(a, b, &r)) tr_panic("overflow", p); return r; } \
  static inline T tr_sub_##S(T a, T b, Pos p) { T r; if (__builtin_sub_overflow(a, b, &r)) tr_panic("overflow", p); return r; } \
  static inline T tr_mul_##S(T a, T b, Pos p) { T r; if (__builtin_mul_overflow(a, b, &r)) tr_panic("overflow", p); return r; }
TR_CHECKED(Int, i)
TR_CHECKED(Nat, n)
static inline Int tr_div_i(Int a, Int b, Pos p) { if (b == 0) tr_panic("division by zero", p); if (a == INT64_MIN && b == -1) tr_panic("overflow", p); return a / b; }
static inline Int tr_rem_i(Int a, Int b, Pos p) { if (b == 0) tr_panic("division by zero", p); if (b == -1) return 0; return a % b; }
static inline Nat tr_div_n(Nat a, Nat b, Pos p) { if (b == 0) tr_panic("division by zero", p); return a / b; }
static inline Nat tr_rem_n(Nat a, Nat b, Pos p) { if (b == 0) tr_panic("division by zero", p); return a % b; }
static inline Nat tr_to_nat_i(Int a, Pos p) { if (a < 0) tr_panic("overflow", p); return (Nat)a; }
static inline Int tr_to_int_n(Nat a, Pos p) { if (a > (Nat)INT64_MAX) tr_panic("overflow", p); return (Int)a; }
static inline size_t tr_ix(Nat i, size_t len, Pos p) { if (i >= len) tr_panic("index out of range", p); return (size_t)i; }

// ---- lists as values: counted, copied on write when shared
typedef struct { size_t rc, len, cap; } TrHdr;
#define TR_ID(x) (x)
#define TR_NOP(x) ((void)0)
#define TR_LIST(T, L, CLONE, DROP) \
  typedef struct { TrHdr h; T d[]; } L; \
  static inline L* L##_new(size_t cap) { if (!cap) cap = 1; L* x = tr_alloc(sizeof(L) + cap * sizeof(T)); x->h.rc = 1; x->h.len = 0; x->h.cap = cap; return x; } \
  static inline L* L##_inc(L* x) { x->h.rc++; return x; } \
  static inline void L##_drop(L* x) { if (--x->h.rc == 0) { for (size_t i = 0; i < x->h.len; i++) { DROP(x->d[i]); } free(x); } } \
  static inline L* L##_unique(L* x) { \
    if (x->h.rc == 1) return x; \
    L* y = L##_new(x->h.len); \
    for (size_t i = 0; i < x->h.len; i++) y->d[i] = CLONE(x->d[i]); \
    y->h.len = x->h.len; x->h.rc--; return y; } \
  static inline L* L##_push(L* x, T v) { \
    x = L##_unique(x); \
    if (x->h.len == x->h.cap) { x->h.cap *= 2; x = realloc(x, sizeof(L) + x->h.cap * sizeof(T)); if (!x) abort(); } \
    x->d[x->h.len++] = v; return x; }

// ---- text: immutable, counted
typedef struct { size_t rc, len; char d[]; } TrStr;
typedef TrStr* Str;
static inline Str tr_str_n(const char* s, size_t n) { Str x = tr_alloc(sizeof(TrStr) + n + 1); x->rc = 1; x->len = n; memcpy(x->d, s, n); x->d[n] = 0; return x; }
static inline Str tr_str(const char* s) { return tr_str_n(s, strlen(s)); }
static inline Str tr_str_inc(Str s) { s->rc++; return s; }
static inline void tr_str_drop(Str s) { if (--s->rc == 0) free(s); }
static inline bool tr_str_eq(Str a, Str b) { return a->len == b->len && memcmp(a->d, b->d, a->len) == 0; }
static inline bool tr_str_is(Str a, const char* lit) { size_t n = strlen(lit); return a->len == n && memcmp(a->d, lit, n) == 0; }
static inline bool tr_ws(char c) { return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\f' || c == '\v'; }
static Str tr_trim(Str s) { size_t a = 0, b = s->len; while (a < b && tr_ws(s->d[a])) a++; while (b > a && tr_ws(s->d[b - 1])) b--; return tr_str_n(s->d + a, b - a); }
static bool tr_starts_with(Str s, const char* p) { size_t n = strlen(p); return s->len >= n && memcmp(s->d, p, n) == 0; }
static bool tr_split_once(Str s, const char* sep, Str* a, Str* b) {
  size_t n = strlen(sep);
  for (size_t i = 0; i + n <= s->len; i++)
    if (memcmp(s->d + i, sep, n) == 0) { *a = tr_str_n(s->d, i); *b = tr_str_n(s->d + i + n, s->len - i - n); return true; }
  return false;
}
static bool tr_parse_nat(Str s, Nat* out) {
  if (s->len == 0) return false;
  Nat v = 0;
  for (size_t i = 0; i < s->len; i++) {
    if (s->d[i] < '0' || s->d[i] > '9') return false;
    if (__builtin_mul_overflow(v, (Nat)10, &v) || __builtin_add_overflow(v, (Nat)(s->d[i] - '0'), &v)) return false;
  }
  *out = v; return true;
}
static Str tr_to_str_n(Nat n) { char b[24]; int k = snprintf(b, sizeof b, "%llu", (unsigned long long)n); return tr_str_n(b, (size_t)k); }
TR_LIST(Str, ListStr, tr_str_inc, tr_str_drop)
static ListStr* tr_lines(Str s) {
  ListStr* out = ListStr_new(4);
  size_t from = 0;
  for (size_t i = 0; i <= s->len; i++)
    if (i == s->len || s->d[i] == '\n') { out = ListStr_push(out, tr_str_n(s->d + from, i - from)); from = i + 1; }
  return out;
}
static inline uint64_t tr_hash(Str s) { uint64_t h = 1469598103934665603ull; for (size_t i = 0; i < s->len; i++) { h ^= (unsigned char)s->d[i]; h *= 1099511628211ull; } return h; }

// ---- maps that iterate in insertion order (Str keys only in this spike)
#define TR_MAP(V, M, VCLONE, VDROP, VEQ) \
  typedef struct { Str k; V v; } M##_E; \
  typedef struct { size_t rc, len, cap, nslots; M##_E* e; uint32_t* slots; } M; \
  static M* M##_new(void) { M* m = tr_alloc(sizeof(M)); m->rc = 1; m->len = 0; m->cap = 8; m->nslots = 16; m->e = tr_alloc(8 * sizeof(M##_E)); m->slots = calloc(16, sizeof(uint32_t)); return m; } \
  static ptrdiff_t M##_find(const M* m, Str k) { \
    size_t mask = m->nslots - 1; \
    for (size_t s = tr_hash(k) & mask;; s = (s + 1) & mask) { uint32_t x = m->slots[s]; if (!x) return -1; if (tr_str_eq(m->e[x - 1].k, k)) return (ptrdiff_t)(x - 1); } } \
  static void M##_index(M* m, size_t i) { size_t mask = m->nslots - 1; size_t s = tr_hash(m->e[i].k) & mask; while (m->slots[s]) s = (s + 1) & mask; m->slots[s] = (uint32_t)(i + 1); } \
  static void M##_drop(M* m) { if (--m->rc) return; for (size_t i = 0; i < m->len; i++) { tr_str_drop(m->e[i].k); VDROP(m->e[i].v); } free(m->e); free(m->slots); free(m); } \
  static M* M##_unique(M* m) { \
    if (m->rc == 1) return m; \
    M* c = tr_alloc(sizeof(M)); *c = *m; c->rc = 1; \
    c->e = tr_alloc(m->cap * sizeof(M##_E)); c->slots = tr_alloc(m->nslots * sizeof(uint32_t)); memcpy(c->slots, m->slots, m->nslots * sizeof(uint32_t)); \
    for (size_t i = 0; i < m->len; i++) { c->e[i].k = tr_str_inc(m->e[i].k); c->e[i].v = VCLONE(m->e[i].v); } \
    m->rc--; return c; } \
  static M* M##_put(M* m, Str k, V v) { \
    m = M##_unique(m); \
    ptrdiff_t i = M##_find(m, k); \
    if (i >= 0) { VDROP(m->e[i].v); m->e[i].v = v; tr_str_drop(k); return m; } \
    if (m->len == m->cap) { m->cap *= 2; m->e = realloc(m->e, m->cap * sizeof(M##_E)); if (!m->e) abort(); } \
    m->e[m->len].k = k; m->e[m->len].v = v; m->len++; \
    if (m->len * 2 > m->nslots) { m->nslots *= 2; free(m->slots); m->slots = calloc(m->nslots, sizeof(uint32_t)); for (size_t j = 0; j < m->len; j++) M##_index(m, j); } \
    else M##_index(m, m->len - 1); \
    return m; } \
  static bool M##_eq(const M* a, const M* b) { \
    if (a->len != b->len) return false; \
    for (size_t i = 0; i < a->len; i++) { ptrdiff_t j = M##_find(b, a->e[i].k); if (j < 0 || !VEQ(a->e[i].v, b->e[j].v)) return false; } \
    return true; }

// ---- stable sort (qsort is not stable). BEFORE(x, y): x must come strictly before y.
#define TR_SORT(T, NAME, BEFORE) \
  static void NAME(T* a, size_t n) { \
    if (n < 2) return; \
    T* tmp = tr_alloc(n * sizeof(T)); \
    for (size_t w = 1; w < n; w *= 2) { \
      for (size_t lo = 0; lo < n; lo += 2 * w) { \
        size_t mid = lo + w < n ? lo + w : n, hi = lo + 2 * w < n ? lo + 2 * w : n, i = lo, j = mid, k = lo; \
        while (i < mid && j < hi) { if (BEFORE(a[j], a[i])) tmp[k++] = a[j++]; else tmp[k++] = a[i++]; } \
        while (i < mid) tmp[k++] = a[i++]; \
        while (j < hi) tmp[k++] = a[j++]; } \
      memcpy(a, tmp, n * sizeof(T)); } \
    free(tmp); }

// ---- laws: generator over a stream of choices (the same stream as the Rust runner), no shrinking
typedef struct { uint64_t s; } TrGen;
static inline uint64_t tr_next(TrGen* g) { g->s ^= g->s << 13; g->s ^= g->s >> 7; g->s ^= g->s << 17; return g->s; }
static inline uint64_t tr_below(TrGen* g, uint64_t n) { return tr_next(g) % n; }
#define TR_RUN_LAW(NAME, CASES, BODY) do { \
    TrGen gen = { (0x9E3779B97F4A7C15ull ^ strlen(NAME)) | 1 }; TrGen* g = &gen; (void)g; \
    int ran = 0, discarded = 0, failed = 0; \
    for (int tr_case = 0; tr_case < (CASES) && !failed; tr_case++) { \
      int r; \
      tr_jmp_on = true; \
      if (setjmp(tr_jmp)) { printf("law %s: FAILS on case %d: T7002 %s at %s\n", NAME, tr_case, tr_panic_kind, tr_panic_pos); failed = 1; } \
      else { BODY; if (r == 1) ran++; else if (r == 2) discarded++; else { printf("law %s: FAILS on case %d\n", NAME, tr_case); failed = 1; } } \
      tr_jmp_on = false; } \
    if (!failed) printf("law %s: pass, %d cases, %d discarded\n", NAME, ran, discarded); } while (0)
#endif
