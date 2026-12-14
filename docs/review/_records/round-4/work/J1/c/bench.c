// Translated (v0 naive, v1 mechanical, v2 with hoisting and fusion) against direct and expert C.
#define _POSIX_C_SOURCE 200809L
#include "trama_rt.h"
#include <time.h>
#define P "bench 0:0"
#define NOINLINE __attribute__((noinline))
TR_LIST(float, ListF32, TR_ID, TR_NOP)
TR_LIST(uint8_t, ListU8, TR_ID, TR_NOP)
TR_LIST(Nat, ListNat, TR_ID, TR_NOP)
TR_LIST(Int, ListInt, TR_ID, TR_NOP)

// ---------------- kernel.norm2
NOINLINE static float norm2_v1(const ListF32* xs) {
  ListF32* t1 = ListF32_new(xs->h.len);
  for (size_t i = 0; i < xs->h.len; i++) t1->d[i] = xs->d[i] * xs->d[i];
  t1->h.len = xs->h.len;
  float s = 0.0f;
  for (size_t i = 0; i < t1->h.len; i++) s += t1->d[i];
  ListF32_drop(t1);
  return s;
}
NOINLINE static float norm2_v2(const ListF32* xs) { float s = 0.0f; for (size_t i = 0; i < xs->h.len; i++) s += xs->d[i] * xs->d[i]; return s; }
NOINLINE static float norm2_direct(const float* xs, size_t n) { float s = 0.0f; for (size_t i = 0; i < n; i++) s += xs[i] * xs[i]; return s; }
NOINLINE static float norm2_expert(const float* xs, size_t n) { // reorders the sum: not the value TRAMA defines
  float acc[16] = { 0 };
  size_t i = 0;
  for (; i + 16 <= n; i += 16) for (int k = 0; k < 16; k++) acc[k] += xs[i + k] * xs[i + k];
  float s = 0.0f;
  for (int k = 0; k < 16; k++) s += acc[k];
  for (; i < n; i++) s += xs[i] * xs[i];
  return s;
}

// ---------------- kernel.histogram
NOINLINE static ListNat* hist_v1(const ListU8* data) {
  ListNat* counts = ListNat_new(256);
  for (size_t i = 0; i < 256; i++) counts->d[i] = 0;
  counts->h.len = 256;
  for (size_t i = 0; i < data->h.len; i++) {
    counts = ListNat_unique(counts);
    size_t k = tr_ix((Nat)data->d[i], counts->h.len, P);
    counts->d[k] = tr_add_n(counts->d[k], 1, P);
  }
  return counts;
}
NOINLINE static ListNat* hist_v2(const ListU8* data) { // uniqueness tested once, outside the loop
  ListNat* counts = ListNat_new(256);
  for (size_t i = 0; i < 256; i++) counts->d[i] = 0;
  counts->h.len = 256;
  counts = ListNat_unique(counts);
  size_t len = counts->h.len;
  Nat* d = counts->d;
  for (size_t i = 0; i < data->h.len; i++) { size_t k = tr_ix((Nat)data->d[i], len, P); d[k] = tr_add_n(d[k], 1, P); }
  return counts;
}
NOINLINE static void hist_direct(const uint8_t* data, size_t n, uint64_t* c) { memset(c, 0, 256 * 8); for (size_t i = 0; i < n; i++) c[data[i]]++; }
NOINLINE static void hist_expert(const uint8_t* data, size_t n, uint64_t* c) {
  static uint64_t t[4][256];
  memset(t, 0, sizeof t);
  size_t i = 0;
  for (; i + 4 <= n; i += 4) { t[0][data[i]]++; t[1][data[i + 1]]++; t[2][data[i + 2]]++; t[3][data[i + 3]]++; }
  for (; i < n; i++) t[0][data[i]]++;
  for (int k = 0; k < 256; k++) c[k] = t[0][k] + t[1][k] + t[2][k] + t[3][k];
}

// ---------------- bench.scatter
NOINLINE static ListInt* bump_v0(ListInt* xs, Nat i, Int d) { // every use counts a reference
  ListInt* ys = ListInt_inc(xs);
  ys = ListInt_unique(ys);
  size_t k = tr_ix(i, ys->h.len, P);
  ys->d[k] = tr_add_i(ys->d[k], d, P);
  ListInt* r = ListInt_inc(ys);
  ListInt_drop(ys); ListInt_drop(xs);
  return r;
}
NOINLINE static ListInt* bump_v1(ListInt* xs, Nat i, Int d) { // the last use of a name moves it
  ListInt* ys = xs;
  ys = ListInt_unique(ys);
  size_t k = tr_ix(i, ys->h.len, P);
  ys->d[k] = tr_add_i(ys->d[k], d, P);
  return ys;
}
NOINLINE static Int scatter_tr(Nat n, Nat rounds, int v) {
  ListInt* acc = ListInt_new(n);
  for (size_t i = 0; i < n; i++) acc->d[i] = 0;
  acc->h.len = n;
  Int seed = 12345;
  for (Nat r = 0; r < rounds; r++) {
    seed = tr_rem_i(tr_add_i(tr_mul_i(seed, 1103515245, P), 12345, P), 2147483648, P);
    if (v == 0) { ListInt* old = acc; acc = bump_v0(ListInt_inc(acc), tr_rem_n(tr_to_nat_i(seed, P), n, P), 1); ListInt_drop(old); }
    else acc = bump_v1(acc, tr_rem_n(tr_to_nat_i(seed, P), n, P), 1);
    acc = ListInt_unique(acc);
    size_t k = tr_ix(tr_rem_n(r, n, P), acc->h.len, P);
    acc->d[k] = tr_add_i(acc->d[k], 2, P);
  }
  __int128 s = 0;
  for (size_t i = 0; i < acc->h.len; i++) s += acc->d[i];
  if (s > INT64_MAX || s < INT64_MIN) tr_panic("overflow", P);
  ListInt_drop(acc);
  return (Int)s;
}
NOINLINE static int64_t scatter_direct(size_t n, size_t rounds) {
  int64_t* acc = calloc(n, sizeof(int64_t));
  int64_t seed = 12345;
  for (size_t r = 0; r < rounds; r++) {
    seed = (seed * 1103515245 + 12345) % 2147483648;
    acc[(size_t)seed % n] += 1;
    acc[r % n] += 2;
  }
  int64_t s = 0;
  for (size_t i = 0; i < n; i++) s += acc[i];
  free(acc);
  return s;
}

// ---------------- bench.make / bench.report
enum { Status_Pending, Status_Paid, Status_Refunded };
typedef struct { uint8_t tag; Str reason; } Status;
static inline Status Status_clone(Status s) { if (s.tag == Status_Refunded) tr_str_inc(s.reason); return s; }
static inline void Status_drop(Status s) { if (s.tag == Status_Refunded) tr_str_drop(s.reason); }
typedef struct { Nat id; Str customer; Int total; Status status; } Order;
static inline Order Order_clone(Order o) { tr_str_inc(o.customer); o.status = Status_clone(o.status); return o; }
static inline void Order_drop(Order o) { tr_str_drop(o.customer); Status_drop(o.status); }
TR_LIST(Order, ListOrder, Order_clone, Order_drop)
typedef struct { Str _0; Int _1; } Pair;
static inline Pair Pair_clone(Pair p) { tr_str_inc(p._0); return p; }
static inline void Pair_drop(Pair p) { tr_str_drop(p._0); }
TR_LIST(Pair, ListPair, Pair_clone, Pair_drop)
#define TR_NOEQ(a, b) false
TR_MAP(ListOrder*, MapG, ListOrder_inc, ListOrder_drop, TR_NOEQ)
#define PAIR_DESC(x, y) ((x)._1 > (y)._1)
TR_SORT(Pair, sort_pair_desc, PAIR_DESC)

NOINLINE static ListOrder* make_v1(Nat n, Nat customers) {
  ListNat* t0 = ListNat_new(n); // range(0, n)
  for (Nat i = 0; i < n; i++) t0->d[i] = i;
  t0->h.len = n;
  ListOrder* t1 = ListOrder_new(n);
  for (size_t q = 0; q < t0->h.len; q++) {
    Nat i = t0->d[q];
    char buf[32];
    int len = snprintf(buf, sizeof buf, "c%llu", (unsigned long long)tr_rem_n(tr_mul_n(i, 7919, P), customers, P));
    t1->d[q] = (Order){ i, tr_str_n(buf, (size_t)len), tr_add_i(tr_to_int_n(tr_rem_n(i, 1000, P), P), 1, P), { tr_rem_n(i, 3, P) == 0 ? Status_Pending : Status_Paid, NULL } };
    t1->h.len = q + 1;
  }
  ListNat_drop(t0);
  return t1;
}
NOINLINE static ListPair* report_v1(const ListOrder* orders, Nat k) {
  ListOrder* t1 = ListOrder_new(orders->h.len); // map(o => o with (total: …))
  for (size_t i = 0; i < orders->h.len; i++) { Order o = Order_clone(orders->d[i]); o.total = tr_div_i(tr_mul_i(orders->d[i].total, 9, P), 10, P); t1->d[i] = o; t1->h.len = i + 1; }
  ListOrder* t2 = ListOrder_new(t1->h.len); // filter(.status == Paid)
  for (size_t i = 0; i < t1->h.len; i++) if (t1->d[i].status.tag == Status_Paid) t2 = ListOrder_push(t2, Order_clone(t1->d[i]));
  ListOrder_drop(t1);
  MapG* t3 = MapG_new(); // group_by(.customer)
  for (size_t i = 0; i < t2->h.len; i++) {
    Str key = t2->d[i].customer;
    ptrdiff_t j = MapG_find(t3, key);
    if (j < 0) t3 = MapG_put(t3, tr_str_inc(key), ListOrder_push(ListOrder_new(1), Order_clone(t2->d[i])));
    else t3->e[j].v = ListOrder_push(t3->e[j].v, Order_clone(t2->d[i]));
  }
  ListOrder_drop(t2);
  ListPair* t4 = ListPair_new(t3->len); // map((c, os) => (c, sum_by(os, .total)))
  for (size_t j = 0; j < t3->len; j++) {
    const ListOrder* os = t3->e[j].v;
    __int128 sum = 0;
    for (size_t q = 0; q < os->h.len; q++) sum += os->d[q].total;
    if (sum > INT64_MAX || sum < INT64_MIN) tr_panic("overflow", P);
    t4 = ListPair_push(t4, (Pair){ tr_str_inc(t3->e[j].k), (Int)sum });
  }
  MapG_drop(t3);
  ListPair* t5 = ListPair_unique(ListPair_inc(t4)); // sort_desc(.1)
  ListPair_drop(t4);
  sort_pair_desc(t5->d, t5->h.len);
  ListPair* t6 = ListPair_new(k); // take(k)
  for (size_t i = 0; i < t5->h.len && i < k; i++) t6 = ListPair_push(t6, Pair_clone(t5->d[i]));
  ListPair_drop(t5);
  return t6;
}
// direct: what an expert writes for the same task and the same answer
typedef struct { uint64_t id; char* customer; uint32_t clen; int64_t total; uint8_t status; } OrderD;
typedef struct { const char* k; uint32_t klen; int64_t sum; } Agg;
#define AGG_DESC(x, y) ((x).sum > (y).sum)
TR_SORT(Agg, sort_agg_desc, AGG_DESC)
NOINLINE static OrderD* make_direct(size_t n, size_t customers) {
  OrderD* o = malloc(n * sizeof(OrderD));
  for (size_t i = 0; i < n; i++) {
    char buf[32];
    int len = snprintf(buf, sizeof buf, "c%zu", i * 7919 % customers);
    char* c = malloc((size_t)len + 1); memcpy(c, buf, (size_t)len + 1);
    o[i] = (OrderD){ i, c, (uint32_t)len, (int64_t)(i % 1000) + 1, i % 3 == 0 ? Status_Pending : Status_Paid };
  }
  return o;
}
NOINLINE static size_t report_direct(const OrderD* o, size_t n, size_t k, Agg* top) {
  size_t nslots = 1024, len = 0, cap = 512;
  uint32_t* slots = calloc(nslots, 4);
  Agg* agg = malloc(cap * sizeof(Agg));
  for (size_t i = 0; i < n; i++) {
    if (o[i].status != Status_Paid) continue;
    int64_t t = o[i].total * 9 / 10;
    uint64_t h = 1469598103934665603ull;
    for (uint32_t q = 0; q < o[i].clen; q++) { h ^= (unsigned char)o[i].customer[q]; h *= 1099511628211ull; }
    size_t s = h & (nslots - 1);
    for (;; s = (s + 1) & (nslots - 1)) {
      uint32_t x = slots[s];
      if (!x) break;
      if (agg[x - 1].klen == o[i].clen && memcmp(agg[x - 1].k, o[i].customer, o[i].clen) == 0) { agg[x - 1].sum += t; goto next; }
    }
    if (len == cap) { cap *= 2; agg = realloc(agg, cap * sizeof(Agg)); }
    agg[len++] = (Agg){ o[i].customer, o[i].clen, t };
    slots[s] = (uint32_t)len;
    if (len * 2 > nslots) {
      nslots *= 2; free(slots); slots = calloc(nslots, 4);
      for (size_t j = 0; j < len; j++) {
        uint64_t g = 1469598103934665603ull;
        for (uint32_t q = 0; q < agg[j].klen; q++) { g ^= (unsigned char)agg[j].k[q]; g *= 1099511628211ull; }
        size_t z = g & (nslots - 1);
        while (slots[z]) z = (z + 1) & (nslots - 1);
        slots[z] = (uint32_t)(j + 1);
      }
    }
  next:;
  }
  sort_agg_desc(agg, len);
  size_t m = len < k ? len : k;
  memcpy(top, agg, m * sizeof(Agg));
  free(agg); free(slots);
  return m;
}

// ---------------- bench.fib
NOINLINE static Nat fib_v1(Nat n, uint32_t depth) {
  if (depth > 100000) tr_panic("depth limit", P);
  return n < 2 ? n : tr_add_n(fib_v1(tr_sub_n(n, 1, P), depth + 1), fib_v1(tr_sub_n(n, 2, P), depth + 1), P);
}
NOINLINE static uint64_t fib_direct(uint64_t n) { return n < 2 ? n : fib_direct(n - 1) + fib_direct(n - 2); }

static double now_ms(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }
static int cmp_d(const void* a, const void* b) { double x = *(const double*)a, y = *(const double*)b; return x < y ? -1 : x > y; }
static double ts[16]; static int nts;
#define TIMED(REPS, STMT) do { nts = 0; for (int rep = 0; rep < (REPS); rep++) { double t0 = now_ms(); STMT; ts[nts++] = now_ms() - t0; } qsort(ts, nts, sizeof(double), cmp_d); } while (0)

int main(int argc, char** argv) {
  if (argc < 4) return 2;
  const char *b = argv[1], *v = argv[2];
  size_t size = strtoull(argv[3], 0, 10);
  char check[256] = "";
  if (!strcmp(b, "norm2")) {
    ListF32* xs = ListF32_new(size);
    for (size_t k = 0; k < size; k++) xs->d[k] = (float)((k * 2654435761ull) % 2001) / 1000.0f - 1.0f;
    xs->h.len = size;
    float r = 0; uint32_t bits;
    if (!strcmp(v, "v1")) TIMED(7, r = norm2_v1(xs));
    else if (!strcmp(v, "v2")) TIMED(7, r = norm2_v2(xs));
    else if (!strcmp(v, "direct")) TIMED(7, r = norm2_direct(xs->d, size));
    else TIMED(7, r = norm2_expert(xs->d, size));
    memcpy(&bits, &r, 4); snprintf(check, sizeof check, "%08x", bits);
  } else if (!strcmp(b, "hist")) {
    ListU8* xs = ListU8_new(size);
    for (size_t k = 0; k < size; k++) xs->d[k] = (uint8_t)((k * 2654435761ull) >> 7);
    xs->h.len = size;
    uint64_t c[256], ck = 0;
    if (!strcmp(v, "v1")) TIMED(7, { ListNat* h = hist_v1(xs); memcpy(c, h->d, sizeof c); ListNat_drop(h); });
    else if (!strcmp(v, "v2")) TIMED(7, { ListNat* h = hist_v2(xs); memcpy(c, h->d, sizeof c); ListNat_drop(h); });
    else if (!strcmp(v, "direct")) TIMED(7, hist_direct(xs->d, size, c));
    else TIMED(7, hist_expert(xs->d, size, c));
    for (int i = 0; i < 256; i++) ck += (uint64_t)(i + 1) * c[i];
    snprintf(check, sizeof check, "%llu", (unsigned long long)ck);
  } else if (!strcmp(b, "scatter")) {
    long long r = 0;
    if (!strcmp(v, "v0")) TIMED(3, r = scatter_tr(100000, size, 0));
    else if (!strcmp(v, "v1")) TIMED(7, r = scatter_tr(100000, size, 1));
    else TIMED(7, r = scatter_direct(100000, size));
    snprintf(check, sizeof check, "%lld", r);
  } else if (!strcmp(b, "report")) {
    double make_min = 1e18;
    if (!strcmp(v, "v1")) TIMED(5, {
        double t0 = now_ms(); ListOrder* o = make_v1(size, 50000); double m = now_ms() - t0; if (m < make_min) make_min = m;
        ListPair* r = report_v1(o, 10); ListOrder_drop(o);
        int w = 0; for (size_t i = 0; i < r->h.len && w < 200; i++) w += snprintf(check + w, sizeof check - w, "%s%s:%lld", i ? "," : "", r->d[i]._0->d, (long long)r->d[i]._1);
        ListPair_drop(r); });
    else TIMED(5, {
        double t0 = now_ms(); OrderD* o = make_direct(size, 50000); double m = now_ms() - t0; if (m < make_min) make_min = m;
        Agg top[10]; size_t n = report_direct(o, size, 10, top);
        int w = 0; for (size_t i = 0; i < n && w < 200; i++) w += snprintf(check + w, sizeof check - w, "%s%s:%lld", i ? "," : "", top[i].k, (long long)top[i].sum);
        for (size_t i = 0; i < size; i++) free(o[i].customer);
        free(o); });
    printf("c report %s make_min_ms %.2f\n", v, make_min);
    check[40] = 0;
  } else {
    unsigned long long r = 0;
    if (!strcmp(v, "v1")) TIMED(7, r = fib_v1(size, 0));
    else TIMED(7, r = fib_direct(size));
    snprintf(check, sizeof check, "%llu", r);
  }
  printf("c %s %s min_ms %.2f med_ms %.2f check %s\n", b, v, ts[0], ts[nts / 2], check);
  return 0;
}
