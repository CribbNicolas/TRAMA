// The four canonical examples, translated by hand to C following SCHEME.md (scheme v1).
// Convention: a parameter the body only reads is borrowed (no count); results are owned by the caller.
#include "trama_rt.h"

// ======================= shop.trama: emitted type support
enum { Status_Pending, Status_Paid, Status_Refunded };
typedef struct { uint8_t tag; Str reason; } Status;
static inline Status Status_clone(Status s) { if (s.tag == Status_Refunded) tr_str_inc(s.reason); return s; }
static inline void Status_drop(Status s) { if (s.tag == Status_Refunded) tr_str_drop(s.reason); }
static inline bool Status_eq(Status a, Status b) { return a.tag == b.tag && (a.tag != Status_Refunded || tr_str_eq(a.reason, b.reason)); }
typedef struct { Nat id; Str customer; Int total; Status status; } Order;
static inline Order Order_clone(Order o) { tr_str_inc(o.customer); o.status = Status_clone(o.status); return o; }
static inline void Order_drop(Order o) { tr_str_drop(o.customer); Status_drop(o.status); }
TR_LIST(Order, ListOrder, Order_clone, Order_drop)
typedef struct { Str _0; Int _1; } Pair;
static inline Pair Pair_clone(Pair p) { tr_str_inc(p._0); return p; }
static inline void Pair_drop(Pair p) { tr_str_drop(p._0); }
TR_LIST(Pair, ListPair, Pair_clone, Pair_drop)
TR_LIST(Int, ListInt, TR_ID, TR_NOP)
TR_LIST(Nat, ListNat, TR_ID, TR_NOP)
#define TR_NOEQ(a, b) false
TR_MAP(ListOrder*, MapG, ListOrder_inc, ListOrder_drop, TR_NOEQ)
#define PAIR_DESC(x, y) ((x)._1 > (y)._1)
TR_SORT(Pair, sort_pair_desc, PAIR_DESC)
#define INT_DESC(x, y) ((x) > (y))
TR_SORT(Int, sort_int_desc, INT_DESC)
static bool ListPair_eq(const ListPair* a, const ListPair* b) {
  if (a->h.len != b->h.len) return false;
  for (size_t i = 0; i < a->h.len; i++) if (!tr_str_eq(a->d[i]._0, b->d[i]._0) || a->d[i]._1 != b->d[i]._1) return false;
  return true;
}

static ListOrder* filter_paid(const ListOrder* orders) { // the stage `filter(.status == Paid)`, emitted once and shared
  ListOrder* t = ListOrder_new(orders->h.len);
  for (size_t i = 0; i < orders->h.len; i++)
    if (Status_eq(orders->d[i].status, (Status){ Status_Paid, NULL })) t = ListOrder_push(t, Order_clone(orders->d[i]));
  return t;
}
static ListPair* shop_top(const ListOrder* orders, Nat n) {
  ListOrder* t1 = filter_paid(orders);
  MapG* t2 = MapG_new(); // group_by(.customer)
  for (size_t i = 0; i < t1->h.len; i++) {
    Str k = t1->d[i].customer;
    ptrdiff_t j = MapG_find(t2, k);
    if (j < 0) t2 = MapG_put(t2, tr_str_inc(k), ListOrder_push(ListOrder_new(1), Order_clone(t1->d[i])));
    else t2->e[j].v = ListOrder_push(t2->e[j].v, Order_clone(t1->d[i]));
  }
  ListOrder_drop(t1);
  ListPair* t3 = ListPair_new(t2->len); // map((c, os) => (c, sum_by(os, .total)))
  for (size_t j = 0; j < t2->len; j++) {
    const ListOrder* os = t2->e[j].v;
    __int128 sum = 0;
    for (size_t q = 0; q < os->h.len; q++) sum += os->d[q].total;
    if (sum > INT64_MAX || sum < INT64_MIN) tr_panic("overflow", "shop.top 15:26");
    t3 = ListPair_push(t3, (Pair){ tr_str_inc(t2->e[j].k), (Int)sum });
  }
  MapG_drop(t2);
  ListPair* t4 = ListPair_unique(ListPair_inc(t3)); // sort_desc(.1): a copy, as the scheme says for a borrowed argument
  ListPair_drop(t3);
  sort_pair_desc(t4->d, t4->h.len);
  ListPair* t5 = ListPair_new(n < t4->h.len ? n : t4->h.len); // take(n)
  for (size_t i = 0; i < t4->h.len && i < n; i++) t5 = ListPair_push(t5, Pair_clone(t4->d[i]));
  ListPair_drop(t4);
  return t5;
}
static bool law_shop_top_is_bounded(const ListOrder* orders, Nat n) { ListPair* t = shop_top(orders, n); bool r = t->h.len <= n; ListPair_drop(t); return r; }
static bool law_shop_top_is_sorted(const ListOrder* orders, Nat n) {
  ListPair* t1 = shop_top(orders, n);
  ListInt* totals = ListInt_new(t1->h.len);
  for (size_t i = 0; i < t1->h.len; i++) totals = ListInt_push(totals, t1->d[i]._1);
  ListPair_drop(t1);
  ListInt* t2 = ListInt_unique(ListInt_inc(totals));
  sort_int_desc(t2->d, t2->h.len);
  bool r = totals->h.len == t2->h.len && memcmp(totals->d, t2->d, t2->h.len * sizeof(Int)) == 0;
  ListInt_drop(t2); ListInt_drop(totals);
  return r;
}
static bool law_shop_top_of_empty(void) {
  ListOrder* e = ListOrder_new(0); ListPair* t = shop_top(e, 3); ListPair* want = ListPair_new(0);
  bool r = ListPair_eq(t, want);
  ListPair_drop(want); ListPair_drop(t); ListOrder_drop(e);
  return r;
}
static bool law_shop_top_ignores_unpaid(const ListOrder* orders, Nat n) {
  ListPair* a = shop_top(orders, n);
  ListOrder* paid = filter_paid(orders);
  ListPair* b = shop_top(paid, n);
  bool r = ListPair_eq(a, b);
  ListPair_drop(b); ListOrder_drop(paid); ListPair_drop(a);
  return r;
}

// ======================= settings.trama
TR_MAP(Str, MapSS, tr_str_inc, tr_str_drop, tr_str_eq)
enum { MissingEquals, EmptyKey };
typedef struct { uint8_t tag; Nat line; } ConfigError;
typedef struct { bool ok; union { MapSS* v; ConfigError e; }; } Res_MapSS;
typedef struct { bool ok; union { Nat v; ConfigError e; }; } Res_Nat;
typedef struct { bool ok; union { bool v; ConfigError e; }; } Res_Bool;

static Res_MapSS settings_parse(Str text) {
  MapSS* out = MapSS_new();
  ListStr* t1 = tr_lines(text);
  for (size_t i = 0; i < t1->h.len; i++) { // enumerate: the index is the loop counter
    Str line = tr_trim(t1->d[i]);
    if (tr_str_is(line, "") || tr_starts_with(line, "#")) { tr_str_drop(line); continue; }
    Str key, value;
    if (!tr_split_once(line, "=", &key, &value)) {
      ConfigError e = { MissingEquals, tr_add_n(i, 1, "settings.parse 12:42") };
      tr_str_drop(line); ListStr_drop(t1); MapSS_drop(out);
      return (Res_MapSS){ .ok = false, .e = e };
    }
    Str t2 = tr_trim(key);
    bool empty = tr_str_is(t2, "");
    tr_str_drop(t2);
    if (empty) {
      ConfigError e = { EmptyKey, tr_add_n(i, 1, "settings.parse 14:54") };
      tr_str_drop(key); tr_str_drop(value); tr_str_drop(line); ListStr_drop(t1); MapSS_drop(out);
      return (Res_MapSS){ .ok = false, .e = e };
    }
    out = MapSS_put(out, tr_trim(key), tr_trim(value));
    tr_str_drop(key); tr_str_drop(value); tr_str_drop(line);
  }
  ListStr_drop(t1);
  return (Res_MapSS){ .ok = true, .v = out };
}
static Nat settings_port(const MapSS* config) {
  Str k = tr_str("port");
  ptrdiff_t j = MapSS_find(config, k);
  tr_str_drop(k);
  if (j < 0) return 8080;
  Nat v;
  return tr_parse_nat(config->e[j].v, &v) ? v : 8080; // catch { _ => 8080 }
}
static Res_Nat settings_port_of(Str text) {
  Res_MapSS t1 = settings_parse(text);
  if (!t1.ok) return (Res_Nat){ .ok = false, .e = t1.e }; // `try`
  Nat r = settings_port(t1.v);
  MapSS_drop(t1.v);
  return (Res_Nat){ .ok = true, .v = r };
}
static Res_Bool law_settings_parse_skips_blanks_and_comments(void) {
  Str text = tr_str("a=1\n\n# note\nb = 2");
  Res_MapSS t1 = settings_parse(text);
  tr_str_drop(text);
  if (!t1.ok) return (Res_Bool){ .ok = false, .e = t1.e };
  MapSS* want = MapSS_put(MapSS_put(MapSS_new(), tr_str("a"), tr_str("1")), tr_str("b"), tr_str("2"));
  bool r = MapSS_eq(t1.v, want);
  MapSS_drop(want); MapSS_drop(t1.v);
  return (Res_Bool){ .ok = true, .v = r };
}
static Res_Bool law_settings_parse_reports_the_line(void) {
  Str text = tr_str("a=1\noops");
  Res_MapSS t1 = settings_parse(text);
  tr_str_drop(text);
  MapSS* got;
  if (t1.ok) got = t1.v;
  else if (t1.e.tag == MissingEquals) got = MapSS_put(MapSS_new(), tr_str("line"), tr_to_str_n(t1.e.line));
  else return (Res_Bool){ .ok = false, .e = t1.e };
  MapSS* want = MapSS_put(MapSS_new(), tr_str("line"), tr_str("2"));
  bool r = MapSS_eq(got, want);
  MapSS_drop(want); MapSS_drop(got);
  return (Res_Bool){ .ok = true, .v = r };
}
static int law_settings_port_has_a_default(const MapSS* config) { // 1 holds, 0 fails, 2 discarded by `implies`
  Str k = tr_str("port");
  bool has = MapSS_find(config, k) >= 0;
  tr_str_drop(k);
  return has ? 2 : settings_port(config) == 8080;
}

// ======================= kernel.trama
TR_LIST(float, ListF32, TR_ID, TR_NOP)
TR_LIST(uint8_t, ListU8, TR_ID, TR_NOP)
static float kernel_norm2(const ListF32* xs) {
  ListF32* t1 = ListF32_new(xs->h.len); // map(x => x * x)
  for (size_t i = 0; i < xs->h.len; i++) t1->d[i] = xs->d[i] * xs->d[i];
  t1->h.len = xs->h.len;
  float s = 0.0f; // sum, left to right
  for (size_t i = 0; i < t1->h.len; i++) s += t1->d[i];
  ListF32_drop(t1);
  return s;
}
static ListNat* kernel_histogram(const ListU8* data) {
  ListNat* counts = ListNat_new(256); // repeat(0, 256)
  for (size_t i = 0; i < 256; i++) counts->d[i] = 0;
  counts->h.len = 256;
  for (size_t i = 0; i < data->h.len; i++) {
    counts = ListNat_unique(counts);
    size_t k = tr_ix((Nat)data->d[i], counts->h.len, "kernel.histogram 11:22");
    counts->d[k] = tr_add_n(counts->d[k], 1, "kernel.histogram 11:22");
  }
  return counts;
}
static bool law_kernel_norm2_is_non_negative(const ListF32* xs) { return kernel_norm2(xs) >= 0.0f; }
static bool law_kernel_histogram_counts_everything(const ListU8* data) {
  ListNat* h = kernel_histogram(data);
  unsigned __int128 s = 0;
  for (size_t i = 0; i < h->h.len; i++) s += h->d[i];
  if (s > UINT64_MAX) tr_panic("overflow", "kernel.histogram_counts_everything 16:52");
  ListNat_drop(h);
  return (Nat)s == data->h.len;
}

// ======================= triage.trama
typedef struct { Str title; Str url; Time updated; } Issue;
static inline Issue Issue_clone(Issue x) { tr_str_inc(x.title); tr_str_inc(x.url); return x; }
static inline void Issue_drop(Issue x) { tr_str_drop(x.title); tr_str_drop(x.url); }
TR_LIST(Issue, ListIssue, Issue_clone, Issue_drop)
#define ISSUE_ASC(x, y) ((x).updated < (y).updated)
TR_SORT(Issue, sort_issue_updated, ISSUE_ASC)
typedef enum { Timeout, Refused, NotFound, InvalidResult, RateLimited, Other } ToolError;
typedef struct { bool ok; union { ListIssue* v; ToolError e; }; } Res_ListIssue;
typedef struct { bool ok; ToolError e; } Res_Unit;
typedef struct { bool ok; union { Nat v; ToolError e; }; } Res_NatT;
typedef struct TrHost {
  Time clock; int clock_reads, posts; char first_post[80];
  Time (*now)(struct TrHost*);
  Res_ListIssue (*github_issues)(struct TrHost*, Str repo, int state);
  Res_Unit (*slack_post)(struct TrHost*, Str channel, Str text);
} TrHost;
static const Int D30 = 30ll * 86400 * 1000000000;
static Res_NatT script_triage(TrHost* host) {
  Str a1 = tr_str("acme/web");
  Res_ListIssue t1 = host->github_issues(host, a1, 0);
  tr_str_drop(a1);
  if (!t1.ok) return (Res_NatT){ .ok = false, .e = t1.e };
  ListIssue* t2 = ListIssue_new(t1.v->h.len); // filter(.updated < now() - 30d)
  for (size_t i = 0; i < t1.v->h.len; i++)
    if (t1.v->d[i].updated < tr_sub_i(host->now(host), D30, "triage 10:24")) t2 = ListIssue_push(t2, Issue_clone(t1.v->d[i]));
  ListIssue_drop(t1.v);
  ListIssue* stale = ListIssue_unique(ListIssue_inc(t2)); // sort_by(.updated)
  ListIssue_drop(t2);
  sort_issue_updated(stale->d, stale->h.len);
  size_t lim = stale->h.len < 20 ? stale->h.len : 20; // take(stale, 20): the copy is not built, the loop is bounded
  for (size_t i = 0; i < lim; i++) {
    char buf[512];
    int n = snprintf(buf, sizeof buf, "%s (%s)", stale->d[i].title->d, stale->d[i].url->d); // a real emitter needs a growable builder
    Str ch = tr_str("#triage"), text = tr_str_n(buf, (size_t)n);
    Res_Unit r = host->slack_post(host, ch, text);
    tr_str_drop(ch); tr_str_drop(text);
    if (!r.ok) { ListIssue_drop(stale); return (Res_NatT){ .ok = false, .e = r.e }; }
  }
  Nat result = stale->h.len;
  ListIssue_drop(stale);
  return (Res_NatT){ .ok = true, .v = result };
}
static Time stub_now(TrHost* h) { h->clock_reads++; h->clock += 1; return h->clock; }
static Res_ListIssue stub_issues(TrHost* h, Str repo, int state) {
  (void)h; (void)repo; (void)state;
  ListIssue* out = ListIssue_new(50);
  for (int k = 0; k < 50; k++) {
    char t[32], u[48];
    int tn = snprintf(t, sizeof t, "issue %d", k), un = snprintf(u, sizeof u, "https://example.test/%d", k);
    out = ListIssue_push(out, (Issue){ tr_str_n(t, (size_t)tn), tr_str_n(u, (size_t)un), (Time)(k % 7) * 20 * 86400 * 1000000000 });
  }
  return (Res_ListIssue){ .ok = true, .v = out };
}
static Res_Unit stub_post(TrHost* h, Str channel, Str text) { (void)channel; if (h->posts++ == 0) snprintf(h->first_post, sizeof h->first_post, "%s", text->d); return (Res_Unit){ .ok = true }; }

// ======================= generators and main
static Order gen_order(TrGen* g) {
  Order o; char b[8];
  o.id = tr_below(g, 1000);
  int n = snprintf(b, sizeof b, "c%d", (int)tr_below(g, 5)); o.customer = tr_str_n(b, (size_t)n);
  o.total = (Int)tr_below(g, 10000) - 100;
  uint64_t s = tr_below(g, 3);
  o.status = s == 0 ? (Status){ Status_Pending, NULL } : s == 1 ? (Status){ Status_Paid, NULL } : (Status){ Status_Refunded, tr_str("r") };
  return o;
}
static ListOrder* gen_orders(TrGen* g, uint64_t max) { uint64_t n = tr_below(g, max + 1); ListOrder* xs = ListOrder_new(n); for (uint64_t i = 0; i < n; i++) xs = ListOrder_push(xs, gen_order(g)); return xs; }
static MapSS* gen_config(TrGen* g) {
  static const char* keys[] = { "port", "host", "mode", "x" };
  MapSS* m = MapSS_new();
  uint64_t n = tr_below(g, 4);
  for (uint64_t i = 0; i < n; i++) { const char* k = keys[tr_below(g, 4)]; m = MapSS_put(m, tr_str(k), tr_to_str_n(tr_below(g, 70000))); }
  return m;
}
static void show_port(const char* text) {
  Str t = tr_str(text);
  Res_Nat r = settings_port_of(t);
  tr_str_drop(t);
  if (r.ok) printf("settings.port_of = Ok(%llu)\n", (unsigned long long)r.v);
  else printf("settings.port_of = Err(%s { line: %llu })\n", r.e.tag == MissingEquals ? "MissingEquals" : "EmptyKey", (unsigned long long)r.e.line);
}

int main(void) {
  TR_RUN_LAW("shop.top_is_bounded", 200, { ListOrder* o = gen_orders(g, 30); r = law_shop_top_is_bounded(o, tr_below(g, 8)); ListOrder_drop(o); });
  TR_RUN_LAW("shop.top_is_sorted", 200, { ListOrder* o = gen_orders(g, 30); r = law_shop_top_is_sorted(o, tr_below(g, 8)); ListOrder_drop(o); });
  TR_RUN_LAW("shop.top_of_empty", 1, { r = law_shop_top_of_empty(); });
  TR_RUN_LAW("shop.top_ignores_unpaid", 200, { ListOrder* o = gen_orders(g, 30); r = law_shop_top_ignores_unpaid(o, tr_below(g, 8)); ListOrder_drop(o); });
  TR_RUN_LAW("settings.parse_skips_blanks_and_comments", 1, { Res_Bool b = law_settings_parse_skips_blanks_and_comments(); r = b.ok && b.v; });
  TR_RUN_LAW("settings.parse_reports_the_line", 1, { Res_Bool b = law_settings_parse_reports_the_line(); r = b.ok && b.v; });
  TR_RUN_LAW("settings.port_has_a_default", 200, { MapSS* c = gen_config(g); r = law_settings_port_has_a_default(c); MapSS_drop(c); });
  TR_RUN_LAW("kernel.norm2_is_non_negative", 200, { uint64_t n = tr_below(g, 51); ListF32* xs = ListF32_new(n); for (uint64_t i = 0; i < n; i++) xs = ListF32_push(xs, ((float)tr_below(g, 2001) - 1000.0f) / 7.0f); r = law_kernel_norm2_is_non_negative(xs); ListF32_drop(xs); });
  TR_RUN_LAW("kernel.histogram_counts_everything", 200, { uint64_t n = tr_below(g, 501); ListU8* xs = ListU8_new(n); for (uint64_t i = 0; i < n; i++) xs = ListU8_push(xs, (uint8_t)tr_below(g, 256)); r = law_kernel_histogram_counts_everything(xs); ListU8_drop(xs); });

  ListOrder* orders = ListOrder_new(12);
  for (uint64_t k = 0; k < 12; k++) {
    char b[8]; int n = snprintf(b, sizeof b, "c%d", (int)(k * 5 % 4));
    orders = ListOrder_push(orders, (Order){ k, tr_str_n(b, (size_t)n), ((Int)k * 37) % 11 * 100, { k % 4 == 3 ? Status_Pending : Status_Paid, NULL } });
  }
  ListPair* top = shop_top(orders, 3);
  printf("shop.top = [");
  for (size_t i = 0; i < top->h.len; i++) printf("%s\"%s:%lld\"", i ? ", " : "", top->d[i]._0->d, (long long)top->d[i]._1);
  printf("]\n");
  ListPair_drop(top); ListOrder_drop(orders);
  show_port("# c\nhost = h\nport = 9090\n");
  show_port("a=1\n =2");
  show_port("\xC2\xA0port\xC2\xA0=\xC2\xA0" "9090"); // no-break spaces around the key and the value
  ListF32* xs = ListF32_new(1000);
  for (int k = 0; k < 1000; k++) xs = ListF32_push(xs, (float)k * 0.1f - 37.3f);
  float nrm = kernel_norm2(xs); uint32_t bits; memcpy(&bits, &nrm, 4);
  printf("kernel.norm2 = %08x\n", bits);
  ListF32_drop(xs);
  ListU8* data = ListU8_new(5000);
  for (uint32_t k = 0; k < 5000; k++) data = ListU8_push(data, (uint8_t)(k * k % 251));
  ListNat* h = kernel_histogram(data);
  printf("kernel.histogram[0..4] = [%llu, %llu, %llu, %llu]\n", (unsigned long long)h->d[0], (unsigned long long)h->d[1], (unsigned long long)h->d[2], (unsigned long long)h->d[3]);
  ListNat_drop(h); ListU8_drop(data);
  TrHost host = { .clock = (Time)100 * 86400 * 1000000000, .now = stub_now, .github_issues = stub_issues, .slack_post = stub_post };
  Res_NatT tr = script_triage(&host);
  printf("triage = Ok(%llu), posts %d, first \"%s\", clock reads %d\n", (unsigned long long)tr.v, host.posts, host.first_post, host.clock_reads);

  TR_RUN_LAW("demo.overflow_in_sum_by", 1, {
    ListOrder* big = ListOrder_new(2);
    big = ListOrder_push(big, (Order){ 1, tr_str("a"), INT64_MAX, { Status_Paid, NULL } });
    big = ListOrder_push(big, (Order){ 2, tr_str("a"), 1, { Status_Paid, NULL } });
    ListPair* t = shop_top(big, 1); r = t->h.len == 1; ListPair_drop(t); ListOrder_drop(big); });
  return 0;
}
