#!/usr/bin/env python3
"""Generate TRAMA declarations ("cards") and Rust shims from a crate's rustdoc JSON.

Usage: python3 cards.py RUSTDOC_JSON CRATE OUT_DIR

Writes OUT_DIR/CRATE.cards (one TRAMA declaration per public function or inherent
method that maps) and OUT_DIR/CRATE_shims.rs (one Rust function per card, taking and
returning the owned types the card claims, and calling the real item). Compiling the
shims makes rustc check every card against the crate. Prints a summary of what maps
and why the rest does not.

A generic function gets one candidate shim per choice of concrete types for its type
parameters (from CANDIDATES). Run pick.py on the compiler's output to keep, for each
generic function, the first candidate that rustc accepts.
"""
import collections
import json
import pathlib
import sys

src, crate, out = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
d = json.load(open(src, encoding="utf-8"))
idx = d["index"]
PRIM = {"i8": "I8", "i16": "I16", "i32": "I32", "i64": "Int", "isize": "Int", "u8": "U8", "u16": "U16",
        "u32": "U32", "u64": "U64", "usize": "Nat", "f32": "F32", "f64": "Float", "bool": "Bool", "str": "Str"}
CANDIDATES = [("Str", "String"), ("[Str]", "Vec<String>"), ("[U8]", "Vec<u8>"), ("Int", "i64"), ("Bool", "bool")]
if crate == "serde_json":
    CANDIDATES.insert(0, ("Value", "serde_json::Value"))
pubpath = {}  # item id -> public path segments, without the crate name


class Unsupported(Exception):
    pass


def item(i):
    return idx.get(str(i))


def body(i):
    inner = item(i)["inner"]
    return inner.get("struct") or inner.get("enum")


def is_lifetime(p):
    return p["kind"] == "lifetime" or (isinstance(p["kind"], dict) and "lifetime" in p["kind"])


def iterator_item(i):
    for impl_id in body(i).get("impls", []):
        impl = item(impl_id)["inner"]["impl"]
        tr = impl.get("trait")
        if tr and tr["path"].split("::")[-1] == "Iterator":
            for m in impl["items"]:
                at = item(m)["inner"].get("assoc_type")
                if item(m)["name"] == "Item" and at and at.get("type"):
                    return at["type"]
    return None


def args_of(rp):
    ab = (rp.get("args") or {}).get("angle_bracketed") or {}
    return [x["type"] for x in ab.get("args", []) if "type" in x]


class Mapper:
    """Maps the types of one signature."""

    def __init__(self, self_id, self_ty=None, subst=None):
        self.subst = subst or {}
        self.self_id = self_id
        self.self_ty = self_ty
        self.uses_crate_types = False

    def ty(self, t):
        """Return (TRAMA type, owned Rust type, kind), kind being plain or iter."""
        if "primitive" in t:
            p = t["primitive"]
            if p not in PRIM:
                raise Unsupported(f"primitive {p}")
            return PRIM[p], ("String" if p == "str" else p), "plain"
        if "tuple" in t:
            parts = [self.ty(x) for x in t["tuple"]]
            if any(k != "plain" for _, _, k in parts):
                raise Unsupported("iterator inside a tuple")
            return ("(" + ", ".join(p[0] for p in parts) + ")",
                    "(" + ", ".join(p[1] for p in parts) + ("," if len(parts) == 1 else "") + ")", "plain")
        if "borrowed_ref" in t:
            return self.ty(t["borrowed_ref"]["type"])
        if "slice" in t:
            e = self.ty(t["slice"])
            return f"[{e[0]}]", f"Vec<{e[1]}>", "plain"
        if "generic" in t:
            if t["generic"] in self.subst:
                return self.subst[t["generic"]]
            if t["generic"] == "Self" and self.self_ty is not None:
                return self.ty(self.self_ty)
            if t["generic"] == "Self" and self.self_id is not None:
                return self.named(self.self_id, [])
            raise Unsupported("generic parameter")
        if "resolved_path" in t:
            rp = t["resolved_path"]
            name = rp["path"].split("::")[-1]
            a = args_of(rp)
            if name == "String" or (name == "Cow" and a and a[0].get("primitive") == "str"):
                return "Str", "String", "plain"
            if name == "Vec" and len(a) == 1:
                e = self.ty(a[0])
                return f"[{e[0]}]", f"Vec<{e[1]}>", "plain"
            if name == "Option" and len(a) == 1:
                e = self.ty(a[0])
                if e[2] != "plain":
                    raise Unsupported("iterator inside an Option")
                return f"Option[{e[0]}]", f"Option<{e[1]}>", "plain"
            if name == "Result":
                raise Unsupported("Result in argument position")
            return self.named(rp["id"], a)
        for k in ("impl_trait", "dyn_trait", "qualified_path", "function_pointer", "raw_pointer", "array"):
            if k in t:
                raise Unsupported(k)
        raise Unsupported("other type")

    def named(self, i, a):
        it = item(i)
        if not (it and it["crate_id"] == 0 and ("struct" in it["inner"] or "enum" in it["inner"])):
            raise Unsupported("type from another crate")
        if i not in pubpath:
            raise Unsupported("crate type with no public path")
        it_item = iterator_item(i)
        if it_item is not None:
            e = self.ty(it_item)
            return f"[{e[0]}]", f"Vec<{e[1]}>", "iter"
        params = body(i)["generics"]["params"]
        if any(is_lifetime(p) for p in params):
            fields = snapshot_fields(i)
            if not fields:
                raise Unsupported("crate type that borrows its input")
            self.uses_crate_types = True
            return tname(i), snap_rs(i), "plain"
        tparams = [p for p in params if "type" in p["kind"]]
        if len(a) != len(tparams):
            raise Unsupported("crate type with type parameters")
        parts = [self.ty(x) for x in a]
        if any(k != "plain" for _, _, k in parts):
            raise Unsupported("iterator as a type argument")
        self.uses_crate_types = True
        tr = tname(i) + ("[" + ", ".join(x[0] for x in parts) + "]" if parts else "")
        rs = "::".join([crate] + pubpath[i]) + ("<" + ", ".join(x[1] for x in parts) + ">" if parts else "")
        crate_types.add(rs)
        return tr, rs, "plain"


def tname(i):
    """TRAMA name of a crate type: its public path joined, so bytes::Regex is BytesRegex."""
    return "".join(x[0].upper() + x[1:] for x in pubpath[i])


def snap_rs(i):
    return "Snap" + tname(i)


snapshots = {}  # type id -> [(field, TRAMA type, Rust type)], or [] when not eligible


def snapshot_fields(i):
    """An owned record for a type that borrows its input: one field per public inherent
    method that takes only &self, is not generic, and returns a type that maps
    (not Self, not an iterator). A type with any public method that takes another
    argument, consumes the receiver or changes it is more than a value and gets none. The record is built by calling those methods once."""
    if i in snapshots:
        return snapshots[i]
    snapshots[i] = []
    ps = body(i)["generics"]["params"]
    if not ps or not all(is_lifetime(p) for p in ps):
        return []
    fields = []
    for impl_id in body(i).get("impls", []):
        impl = item(impl_id)["inner"]["impl"]
        if impl["trait"] is not None or impl.get("is_synthetic") or impl.get("blanket_impl"):
            continue
        for mid in impl["items"]:
            mi = item(mid)
            f = mi["inner"].get("function")
            if mi.get("visibility") != "public" or not f:
                continue
            ins = f["sig"]["inputs"]
            if not ins or ins[0][0] != "self":
                continue  # an associated function, not a method
            recv = ins[0][1]
            if (len(ins) != 1 or not ("borrowed_ref" in recv and not recv["borrowed_ref"]["is_mutable"])
                    or not all(is_lifetime(p) for p in f["generics"]["params"])):
                return []  # a method with arguments, or one that consumes or changes it: more than a value
            o = f["sig"]["output"]
            if o is None or o.get("generic") == "Self":
                continue
            try:
                tr, rs, kind = Mapper(None).ty(o)
            except Unsupported:
                continue
            if kind == "plain":
                fields.append((mi["name"], tr, rs))
    snapshots[i] = fields
    if fields:
        name = snap_rs(i)
        rs_full = "::".join([crate] + pubpath[i])
        lifetimes = ", ".join("'_" for p in body(i)["generics"]["params"] if is_lifetime(p))
        snap_decls.append(f"type {crate}.{tname(i)}(" + ", ".join(f"{n}: {t}" for n, t, _ in fields) + ")")
        snap_rust.append(f"#[derive(Clone, Debug)] pub struct {name} {{ "
                         + " ".join(f"pub {n}: {r}," for n, _, r in fields) + " }")
        snap_rust.append(f"impl Conv<{name}> for {rs_full}<{lifetimes}> {{ fn conv(self) -> {name} {{ {name} {{ "
                         + " ".join(f"{n}: Conv::conv(self.{n}())," for n, _, _ in fields) + " } } }")
        snap_rust.append(f"impl Conv<{name}> for {name} {{ fn conv(self) -> {name} {{ self }} }}")
    return fields


snap_decls, snap_rust = [], []
crate_types = set()
cards, shims, stats, reasons, generic_names = [], [], collections.Counter(), collections.Counter(), []
seen_fn = set()
mutret = []
unmapped = {}  # reason -> functions
docs, fn_docs = {}, {}  # card name -> rustdoc text; id(function inner) -> docs


def emit(path, fn, self_id, self_ty=None):
    stats["public functions"] += 1
    tps = [p["name"] for p in fn["generics"]["params"] if not is_lifetime(p)]
    if not tps:
        emit_one(path, fn, self_id, self_ty, {}, None)
        return
    generic_names.append(".".join(path))
    if len(tps) > 2:
        stats["not mapped"] += 1
        reasons["generic function with more than two type parameters"] += 1
        return
    combos = [[c] for c in CANDIDATES] if len(tps) == 1 else [[a, b] for a in CANDIDATES for b in CANDIDATES]
    made = 0
    for k, combo in enumerate(combos):
        made += emit_one(path, fn, self_id, self_ty, {n: (c[0], c[1], "plain") for n, c in zip(tps, combo)}, k)
    stats["generic, candidates written" if made else "not mapped"] += 1
    if not made:
        reasons["generic function, no candidate maps"] += 1


def emit_one(path, fn, self_id, self_ty, subst, k):
    """Write one card and shim; k numbers the candidate of a generic function. Returns 1 if written."""
    qual = ".".join(path)
    try:
        if fn["header"].get("is_unsafe"):
            raise Unsupported("unsafe function")
        if self_id is not None and snapshot_fields(self_id):
            raise Unsupported("method of a borrowing type with an owned record"
                              + (" (now a field)" if path[-1] in {n for n, _, _ in snapshots[self_id]} else ""))
        m = Mapper(self_id, self_ty, subst)
        params, rs_params, call_args = [], [], []
        for name, t in fn["sig"]["inputs"]:
            ref = "borrowed_ref" in t
            mut = ref and t["borrowed_ref"]["is_mutable"]
            tt, rt, kind = m.ty(t)
            if kind != "plain":
                raise Unsupported("iterator argument")
            pname = "self_" if name == "self" else name
            params.append(("inout " if mut else "") + f"{name}: {tt}")
            rs_params.append(f"{pname}: {'&mut ' if mut else ''}{rt}")
            call_args.append(pname if mut or not ref else "&" + pname)
        out_t, failure, ret, rs_ret, kind = fn["sig"]["output"], None, "()", "()", "plain"
        if out_t is not None:
            if "resolved_path" in out_t and out_t["resolved_path"]["path"].split("::")[-1] == "Result":
                a = args_of(out_t["resolved_path"])
                alias = item(out_t["resolved_path"]["id"])
                if len(a) == 1 and alias and alias["crate_id"] == 0 and "type_alias" in alias["inner"]:
                    a = a + args_of(alias["inner"]["type_alias"]["type"]["resolved_path"])[1:]
                if len(a) < 2:
                    raise Unsupported("Result with an implied error type")
                ret, rs_ret, kind = m.ty(a[0])
                failure = m.ty(a[1])
            else:
                ret, rs_ret, kind = m.ty(out_t)
        effects = ([f"fail {failure[0]}"] if failure else []) + [f"ext.{crate}"]
        tag = "" if k is None else f"  -- candidate {k}: " + ", ".join(f"{n}={v[0]}" for n, v in subst.items())
        cards.append(f"fn {crate}.{qual}({', '.join(params)}) -> {ret} ! {{{', '.join(effects)}}}{tag}")
        turbofish = "" if not subst or self_id is not None else "::<" + ", ".join(v[1] for v in subst.values()) + ">"
        call = "::".join([crate] + path) + turbofish + f"({', '.join(call_args)})"
        conv = "x.into_iter().map(Conv::conv).collect()" if kind == "iter" else "Conv::conv(x)"
        if failure:
            body_, rs_out = f"{call}.map(|x| {conv}).map_err(Conv::conv)", f"Result<{rs_ret}, {failure[1]}>"
        else:
            body_, rs_out = f"let x = {call}; {conv}", rs_ret
        docs[qual] = fn_docs.get(id(fn), "")
        suffix = "" if k is None else f"__cand{k}"
        shims.append(f"pub fn {'__'.join(path)}{suffix}({', '.join(rs_params)}) -> {rs_out} {{ {body_} }}")
        o = fn["sig"]["output"] or {}
        if ("borrowed_ref" in o and o["borrowed_ref"]["is_mutable"]) or (
                "resolved_path" in o and o["resolved_path"]["path"].split("::")[-1].endswith("Mut")) or (
                "resolved_path" in o and any("borrowed_ref" in x and x["borrowed_ref"]["is_mutable"]
                                             for x in args_of(o["resolved_path"]))):
            mutret.append(qual)
        if k is None:
            stats["mapped"] += 1
            stats["mapped, uses crate types" if m.uses_crate_types else "mapped, standard types only"] += 1
        return 1
    except Unsupported as e:
        if k is None:
            stats["not mapped"] += 1
            reasons[str(e)] += 1
            unmapped.setdefault(str(e), []).append(qual)
        return 0


pending_types = []


def record(i, p):
    if i not in pubpath or len(p) < len(pubpath[i]):
        pubpath[i] = p


def visit(i, path, via_use=False):
    it = item(i)
    if not it or it["crate_id"] != 0 or (it.get("visibility") != "public" and not via_use):
        return
    inner = it["inner"]
    if "module" in inner:
        sub = path if i == d["root"] else path + [it["name"]]
        for c in inner["module"]["items"]:
            visit(c, sub)
    elif "use" in inner:
        u = inner["use"]
        target = item(u["id"]) if u.get("id") is not None else None
        if not target or target["crate_id"] != 0:
            return
        if "module" in target["inner"]:
            sub = path if u.get("is_glob") else path + [u["name"]]
            for c in target["inner"]["module"]["items"]:
                visit(c, sub, via_use=False)
        else:
            record(u["id"], path + [u["name"]])
    else:
        record(i, path + [it["name"]])


visit(d["root"], [])
for v in idx.values():
    if "function" in v["inner"]:
        fn_docs[id(v["inner"]["function"])] = v.get("docs") or ""
for i in sorted(pubpath, key=lambda i: pubpath[i]):
    inner = item(i)["inner"]
    if "function" in inner and i not in seen_fn:
        seen_fn.add(i)
        emit(pubpath[i], inner["function"], None)
    elif "struct" in inner or "enum" in inner:
        pending_types.append(i)
for t in pending_types:
    for impl_id in body(t).get("impls", []):
        impl = item(impl_id)["inner"]["impl"]
        if impl["trait"] is None and not impl.get("is_synthetic") and not impl.get("blanket_impl"):
            for mid in impl["items"]:
                mi = item(mid)
                if mi.get("visibility") == "public" and "function" in mi["inner"] and mid not in seen_fn:
                    seen_fn.add(mid)
                    emit(pubpath[t] + [mi["name"]], mi["inner"]["function"], t, impl["for"])

out.mkdir(parents=True, exist_ok=True)
(out / f"{crate}.cards").write_text("\n".join(sorted(snap_decls) + sorted(cards)) + "\n", encoding="utf-8")
(out / f"{crate}_shims.rs").write_text("#![allow(non_snake_case, clippy::all)]\nuse crate::conv::Conv;\n\n"
                                       + "\n".join(snap_rust) + "\n" + "\n".join(shims) + "\n\n"
                                       + "\n".join(f"impl Conv<{t}> for {t} {{ fn conv(self) -> {t} {{ self }} }}"
                                                   for t in sorted(crate_types)) + "\n", encoding="utf-8")
(out / f"{crate}.unmapped.json").write_text(json.dumps(unmapped, indent=1, sort_keys=True), encoding="utf-8")
(out / f"{crate}.docs.json").write_text(json.dumps(docs, indent=0), encoding="utf-8")
print(crate, dict(stats))
for r, c in reasons.most_common():
    print(f"  {c:4} not mapped: {r}")
print("  generic functions:", ", ".join(generic_names))
print("  returns a mutable borrow (the copy loses writes):", ", ".join(sorted(set(mutret))))
