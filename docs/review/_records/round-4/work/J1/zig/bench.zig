// kernel.trama in Zig: translated functions keep run-time safety (overflow and bounds checks are the language's own);
// direct functions switch it off, as -O ReleaseFast does.
extern "c" fn printf(fmt: [*:0]const u8, ...) c_int;
extern "c" fn malloc(n: usize) ?*anyopaque;
extern "c" fn free(p: ?*anyopaque) void;
extern "c" fn clock_gettime(clk: c_int, ts: *Timespec) c_int;
extern "c" fn strcmp(a: [*:0]const u8, b: [*:0]const u8) c_int;
extern "c" fn strtoull(s: [*:0]const u8, end: ?*anyopaque, base: c_int) c_ulonglong;
const Timespec = extern struct { sec: i64, nsec: i64 };
fn nowMs() f64 {
    var t: Timespec = undefined;
    _ = clock_gettime(1, &t);
    return @as(f64, @floatFromInt(t.sec)) * 1e3 + @as(f64, @floatFromInt(t.nsec)) / 1e6;
}
fn allocSlice(comptime T: type, n: usize) []T {
    const p: [*]T = @ptrCast(@alignCast(malloc(n * @sizeOf(T)).?));
    return p[0..n];
}
const ListNat = struct { rc: usize, items: []u64 };

noinline fn norm2V1(xs: []const f32) f32 {
    @setRuntimeSafety(true);
    const t1 = allocSlice(f32, xs.len);
    defer free(t1.ptr);
    for (xs, 0..) |x, i| t1[i] = x * x;
    var s: f32 = 0;
    for (t1) |x| s += x;
    return s;
}
noinline fn norm2V2(xs: []const f32) f32 {
    @setRuntimeSafety(true);
    var s: f32 = 0;
    for (xs) |x| s += x * x;
    return s;
}
noinline fn norm2Direct(xs: []const f32) f32 {
    @setRuntimeSafety(false);
    var s: f32 = 0;
    for (xs) |x| s += x * x;
    return s;
}
noinline fn norm2Expert(xs: []const f32) f32 {
    @setRuntimeSafety(false);
    @setFloatMode(.optimized); // lets the back end reorder the sum
    var s: f32 = 0;
    for (xs) |x| s += x * x;
    return s;
}
noinline fn histV1(data: []const u8, counts: *ListNat) void {
    @setRuntimeSafety(true);
    for (data) |b| {
        if (counts.rc != 1) @panic("copy on write not written in this spike");
        counts.items[b] += 1;
    }
}
noinline fn histDirect(data: []const u8, counts: *ListNat) void {
    @setRuntimeSafety(false);
    for (data) |b| counts.items[b] += 1;
}

pub export fn main(argc: c_int, argv: [*][*:0]u8) c_int {
    _ = argc;
    const b = argv[1];
    const v = argv[2];
    const size: usize = @intCast(strtoull(argv[3], null, 10));
    var best: f64 = 1e18;
    if (strcmp(b, "norm2") == 0) {
        const xs = allocSlice(f32, size);
        for (0..size) |k| xs[k] = @as(f32, @floatFromInt((k * 2654435761) % 2001)) / 1000.0 - 1.0;
        const f: *const fn ([]const f32) f32 = if (strcmp(v, "v1") == 0) &norm2V1 else if (strcmp(v, "v2") == 0) &norm2V2 else if (strcmp(v, "direct") == 0) &norm2Direct else &norm2Expert;
        var r: f32 = 0;
        for (0..7) |_| {
            const t0 = nowMs();
            r = f(xs);
            const t = nowMs() - t0;
            if (t < best) best = t;
        }
        const bits: u32 = @bitCast(r);
        _ = printf("zig norm2 %s min_ms %.2f check %08x\n", v, best, @as(c_uint, bits));
    } else {
        const xs = allocSlice(u8, size);
        for (0..size) |k| xs[k] = @truncate((k * 2654435761) >> 7);
        var counts = ListNat{ .rc = 1, .items = allocSlice(u64, 256) };
        const f: *const fn ([]const u8, *ListNat) void = if (strcmp(v, "v1") == 0) &histV1 else &histDirect;
        for (0..7) |_| {
            @memset(counts.items, 0);
            const t0 = nowMs();
            f(xs, &counts);
            const t = nowMs() - t0;
            if (t < best) best = t;
        }
        var ck: u64 = 0;
        for (counts.items, 0..) |c, i| ck += (@as(u64, i) + 1) * c;
        _ = printf("zig hist %s min_ms %.2f check %llu\n", v, best, @as(c_ulonglong, ck));
    }
    return 0;
}
