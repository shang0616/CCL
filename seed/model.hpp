#pragma once
#include "base.hpp"
namespace seed {
enum Ty { Int, Real, Flag, Unit, Text, Arr };
enum Mode { Copy, Read, Mut, Take };
const Strings types = {"I64", "F64", "Bool", "Unit", "Text", "ArrayI64"},
              modes = {"Copy", "Read", "Mut", "Take"};
Mode owned(Ty t) { return t == Arr ? Take : Copy; }
struct Reg {
    Ty type;
    Mode mode = Copy;
};
struct Slot {
    S name;
    Ty type;
    Mode mode;
    bool writable;
};
struct Signature {
    Ty result;
    vector<Reg> args;
};
const map<S, Signature> builtins = {{"core.input.read_i64", {Arr, {}}},
                                    {"core.array.sum", {Int, {{Arr, Read}}}},
                                    {"core.array.len", {Int, {{Arr, Read}}}},
                                    {"core.array.clone", {Arr, {{Arr, Read}}}},
                                    {"core.array.get", {Int, {{Arr, Read}, {Int}}}},
                                    {"core.array.set", {Unit, {{Arr, Mut}, {Int}, {Int}}}},
                                    {"core.io.print", {Unit, {{Unit}}}}};
enum Kind {
    Constant,
    Load,
    Store,
    Array,
    Range,
    Unary,
    Binary,
    Call,
    Drop,
    Clear,
    Return,
    Dead,
    Jump,
    Branch
};
const Strings opnames = {"Constant", "Load",   "Store", "Array", "Range",
                         "Unary",    "Binary", "Call",  "Drop",  "Clear"};
struct Op {
    Kind k;
    Span w;
    int d = -1, x = -1, y = -1;
    S s;
    Ids args;
    I literal = 0;
    Op(Kind k = Dead, Span w = {}, int d = -1, int x = -1, int y = -1, S s = "", Ids args = {})
        : k(k), w(w), d(d), x(x), y(y), s(move(s)), args(move(args)) {}
};
struct Block {
    vector<Op> ops;
    Op term;
};
struct Function {
    S name;
    Ty result = Unit;
    Ids params;
    vector<Slot> slots;
    vector<Reg> regs;
    vector<Block> blocks;
    vector<Op> tape;
    Signature sig() const {
        Signature a{result, {}};
        for (int p : params) {
            auto &v = slots.at(p);
            a.args.push_back({v.type, v.mode});
        }
        return a;
    }
};
struct Program {
    vector<Function> functions;
    int entry = -1;
    bool input = false;
};
const S schema = "ccl.core.s0.v1", registry = "s0-bound-input-v1", cleanup = "reverse_resource_creation";
int priority(const S &op) {
    if (op == "..")
        return 1;
    if (op == "or")
        return 2;
    if (op == "and")
        return 3;
    if (op == "<" || op == "<=" || op == ">" || op == ">=" || op == "==" || op == "!=")
        return 4;
    if (op == "+" || op == "-")
        return 5;
    if (op == "*" || op == "/" || op == "%")
        return 6;
    return 0;
}
bool binary_ok(Ty t, const S &op) {
    return priority(op) >= 4 && ((t == Int || t == Real) || (t == Flag && (op == "==" || op == "!=")));
}
J encode_op(const Op &o, const Function &f) {
    Obj data;
    if (o.d >= 0)
        data["dst"] = o.d;
    switch (o.k) {
    case Constant: {
        auto t = f.regs[o.d].type;
        if (t == Unit)
            data["value"] = "Unit";
        else if (t == Real)
            data["value"] = Obj{{"F64Bits", U(o.literal)}};
        else
            data["value"] = Obj{{types[t], t == Text   ? J(o.s)
                                           : t == Flag ? J(bool(o.literal))
                                                       : J(o.literal)}};
        break;
    }
    case Load:
        data["slot"] = o.x;
        data["mode"] = modes[f.regs[o.d].mode];
        break;
    case Store:
        data["slot"] = o.x;
        data["src"] = o.y;
        break;
    case Array:
        data["items"] = values(o.args);
        break;
    case Range:
        data["start"] = o.x;
        data["end"] = o.y;
        break;
    case Unary:
        data["value"] = o.x;
        data["operator"] = o.s;
        break;
    case Binary:
        data["left"] = o.x;
        data["right"] = o.y;
        data["operator"] = o.s;
        break;
    case Call:
        data["args"] = values(o.args);
        data["target"] = o.x < 0 ? Obj{{"Builtin", o.s}} : Obj{{"User", o.x}};
        break;
    case Clear:
        data["slots"] = values(o.args);
        break;
    case Drop:
        data["reg"] = o.x;
        break;
    case Return:
        return Obj{{"Return", o.x < 0 ? J{} : J(o.x)}};
    case Dead:
        return "Unreachable";
    case Jump:
        return Obj{{"Jump", o.x}};
    case Branch:
        return Obj{{"Branch", Obj{{"condition", o.d}, {"yes", o.x}, {"no", o.y}}}};
    }
    return Obj{{"op", Obj{{opnames[o.k], move(data)}}}, {"span", span(o.w)}};
}
J encode(const Program &p) {
    List funcs;
    for (auto &f : p.functions) {
        List slots, regs, blocks;
        for (auto &v : f.slots)
            slots.emplace_back(Obj{{"display", v.name},
                                   {"ty", types[v.type]},
                                   {"mode", modes[v.mode]},
                                   {"mutable", v.writable}});
        for (auto &v : f.regs)
            regs.emplace_back(Obj{{"ty", types[v.type]}, {"mode", modes[v.mode]}});
        for (auto &b : f.blocks) {
            List ins;
            for (auto &o : b.ops)
                ins.push_back(encode_op(o, f));
            blocks.emplace_back(Obj{{"instructions", move(ins)}, {"terminator", encode_op(b.term, f)}});
        }
        funcs.emplace_back(Obj{{"display", f.name},
                               {"params", values(f.params)},
                               {"slots", move(slots)},
                               {"registers", move(regs)},
                               {"result", types[f.result]},
                               {"fault_cleanup", cleanup},
                               {"blocks", move(blocks)}});
    }
    return Obj{{"schema", schema},
               {"registry_version", p.input ? registry : "s0-v1"},
               {"entry", p.entry},
               {"functions", move(funcs)}};
}
int member(const Strings &names, const J &j) {
    auto it = find(names.begin(), names.end(), j.str());
    need(it != names.end());
    return int(it - names.begin());
}
Ids indices(const J &v) {
    Ids a;
    for (auto &i : v.list())
        a.push_back(i.index());
    return a;
}
Op decode_op(const J &j, const Function &f) {
    need(j["op"].obj().size() == 1);
    auto &[tag, a] = *j["op"].obj().begin();
    Op o(Kind(member(opnames, tag)), {j["span"]["start"].index(), j["span"]["end"].index()});
    if (o.k <= Call && o.k != Store) {
        o.d = a["dst"].index();
        need(size_t(o.d) < f.regs.size());
    }
    switch (o.k) {
    case Constant: {
        auto &t = a["value"];
        auto type = f.regs[o.d].type;
        if (type == Int)
            o.literal = t["I64"].num();
        else if (type == Real)
            o.literal = bit_cast<I>(t["F64Bits"].bits());
        else if (type == Flag)
            o.literal = t["Bool"].as<bool>();
        else if (type == Text)
            o.s = t["Text"].str();
        else
            need(type == Unit && t.str() == "Unit");
        break;
    }
    case Load:
        o.x = a["slot"].index();
        break;
    case Store:
        o.x = a["slot"].index();
        o.y = a["src"].index();
        break;
    case Array:
        o.args = indices(a["items"]);
        break;
    case Range:
        o.x = a["start"].index();
        o.y = a["end"].index();
        break;
    case Unary:
        o.s = a["operator"].str();
        o.x = a["value"].index();
        break;
    case Binary:
        o.s = a["operator"].str();
        o.x = a["left"].index();
        o.y = a["right"].index();
        break;
    case Call: {
        o.args = indices(a["args"]);
        auto &t = a["target"];
        if (t.obj().contains("User"))
            o.x = t["User"].index();
        else
            o.s = t["Builtin"].str();
        break;
    }
    case Drop:
        o.x = a["reg"].index();
        break;
    case Clear:
        o.args = indices(a["slots"]);
        break;
    default:
        throw Error("E_IR");
    }
    return o;
}
Program decode(const J &j) {
    Program p;
    p.input = j["registry_version"].str() == registry;
    p.entry = j["entry"].index();
    for (auto &a : j["functions"].list()) {
        Function f;
        f.name = a["display"].str();
        f.result = Ty(member(types, a["result"]));
        f.params = indices(a["params"]);
        for (auto &s : a["slots"].list())
            f.slots.push_back({s["display"].str(), Ty(member(types, s["ty"])),
                               Mode(member(modes, s["mode"])), s["mutable"].as<bool>()});
        for (auto &r : a["registers"].list())
            f.regs.push_back({Ty(member(types, r["ty"])), Mode(member(modes, r["mode"]))});
        for (auto &b : a["blocks"].list()) {
            Block q;
            for (auto &o : b["instructions"].list())
                q.ops.push_back(decode_op(o, f));
            auto &t = b["terminator"];
            if (t.is<S>())
                need(t.str() == "Unreachable");
            else if (t.obj().contains("Jump"))
                q.term = Op(Jump, {}, -1, t["Jump"].index());
            else if (t.obj().contains("Return"))
                q.term = Op(Return, {}, -1, t["Return"].is<nullptr_t>() ? -1 : t["Return"].index());
            else {
                auto &v = t["Branch"];
                q.term = Op(Branch, {}, v["condition"].index(), v["yes"].index(), v["no"].index());
            }
            f.blocks.push_back(move(q));
        }
        p.functions.push_back(move(f));
    }
    // Exact typed round-trip rejects extra keys, wrong versions and capability changes.
    need(encode(p).dump() == j.dump());
    return p;
}
void verify(const Program &p) {
    need(p.functions.size() <= 256 && size_t(p.entry) < p.functions.size());
    auto &main = p.functions[p.entry];
    need(main.params.empty() && main.result == Unit);
    for (auto &f : p.functions) {
        need(!f.blocks.empty() && f.blocks.size() <= 4096 && f.regs.size() <= 65536 &&
             f.slots.size() <= 65536);
        set<int> unique;
        for (int i : f.params)
            need(size_t(i) < f.slots.size() && unique.insert(i).second);
        for (auto &s : f.slots)
            need((s.type == Arr) == (s.mode != Copy));
        for (auto &r : f.regs)
            need((r.type == Arr) == (r.mode != Copy));
    }
    for (auto &f : p.functions) {
        int n = int(f.blocks.size());
        vector<Ids> pred(n), out(n);
        vector<pair<int, int>> def(f.regs.size(), {-1, -1});
        vector<vector<pair<int, int>>> uses(n);
        for (int b = 0; b < n; b++) {
            int seq = 0;
            auto reg = [&](int r) {
                need(size_t(r) < f.regs.size());
                return f.regs[r];
            };
            auto use = [&](int r) {
                uses[b].emplace_back(r, seq);
                return reg(r);
            };
            auto slot = [&](int k) -> const Slot & {
                need(size_t(k) < f.slots.size());
                return f.slots[k];
            };
            for (auto &i : f.blocks[b].ops) {
                Reg d{Unit};
                if (i.d >= 0) {
                    d = reg(i.d);
                    need(def[i.d].first == -1);
                    def[i.d] = {b, seq};
                }
                switch (i.k) {
                case Constant:
                    need(d.type != Arr);
                    break;
                case Load: {
                    auto &s = slot(i.x);
                    need(d.type == s.type && (d.mode != Take || s.mode == Take) &&
                         (d.mode != Mut || s.writable));
                    break;
                }
                case Store: {
                    auto &s = slot(i.x);
                    auto r = use(i.y);
                    need(s.type == r.type && (s.type != Arr || (s.mode == Take && r.mode == Take)));
                    break;
                }
                case Range:
                    need(d.mode == Take && use(i.x).type == Int && use(i.y).type == Int);
                    break;
                case Array:
                    need(d.mode == Take);
                    for (int a : i.args)
                        need(use(a).type == Int);
                    break;
                case Unary:
                    need(d.type == use(i.x).type && ((d.type == Flag && i.s == "not") ||
                                                     ((d.type == Int || d.type == Real) && i.s == "-")));
                    break;
                case Binary: {
                    auto t = use(i.x).type;
                    need(binary_ok(t, i.s) && t == use(i.y).type &&
                         d.type == (priority(i.s) == 4 ? Flag : t));
                    break;
                }
                case Call: {
                    Signature sig;
                    if (i.x >= 0) {
                        need(size_t(i.x) < p.functions.size());
                        sig = p.functions[i.x].sig();
                    } else {
                        need(builtins.contains(i.s) && (i.s != "core.input.read_i64" || p.input));
                        sig = builtins.at(i.s);
                    }
                    need(sig.result == d.type && d.mode == owned(d.type) &&
                         i.args.size() == sig.args.size());
                    for (size_t j = 0; j < i.args.size(); j++) {
                        auto r = use(i.args[j]), a = sig.args[j];
                        if (i.s == "core.io.print")
                            a = {r.type, r.type == Arr ? Read : Copy};
                        need(r.type == a.type && (r.mode == a.mode || (a.mode == Read && r.mode == Take)));
                    }
                    break;
                }
                case Clear:
                    for (int s : i.args)
                        slot(s);
                    break;
                case Drop:
                    use(i.x);
                    break;
                default:
                    throw Error("E_IR");
                }
                ++seq;
            }
            auto edge = [&](int to) {
                need(to >= 0 && to < n);
                pred[to].push_back(b);
                out[b].push_back(to);
            };
            auto &t = f.blocks[b].term;
            if (t.k == Jump)
                edge(t.x);
            else if (t.k == Branch) {
                need(use(t.d).type == Flag);
                edge(t.x);
                edge(t.y);
            } else if (t.k == Return) {
                if (t.x < 0)
                    need(f.result == Unit);
                else {
                    auto v = use(t.x);
                    need(v.type == f.result && v.mode == owned(v.type));
                }
            } else
                need(t.k == Dead);
        }
        // Dominance by reverse postorder and nearest common immediate dominator.
        vector<bool> seen(n);
        Ids post;
        function<void(int)> visit = [&](int b) {
            if (seen[b])
                return;
            seen[b] = true;
            for (int j : out[b])
                visit(j);
            post.push_back(b);
        };
        visit(0);
        Ids order(n), parent(n, -1);
        for (int j = 0; j < int(post.size()); j++)
            order[post[j]] = j;
        parent[0] = 0;
        bool changed = true;
        while (changed) {
            changed = false;
            for (auto it = post.rbegin() + 1; it != post.rend(); ++it) {
                int b = *it, dom = -1;
                for (int k : pred[b])
                    if (parent[k] != -1) {
                        if (dom == -1)
                            dom = k;
                        while (k != dom) {
                            if (order[k] < order[dom])
                                k = parent[k];
                            else
                                dom = parent[dom];
                        }
                    }
                if (dom != parent[b]) {
                    parent[b] = dom;
                    changed = true;
                }
            }
        }
        for (int b : post)
            for (auto [r, pos] : uses[b]) {
                auto [site, at] = def[r];
                need(site >= 0);
                if (site == b)
                    need(at < pos);
                else {
                    int k = b;
                    while (k != 0 && k != site)
                        k = parent[k];
                    need(k == site);
                }
            }
    }
}
} // namespace seed
