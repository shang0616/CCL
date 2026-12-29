#pragma once
#include "front.hpp"
namespace seed {
S floats(double d) {
    if (isnan(d))
        return "NaN";
    if (!isfinite(d))
        return d < 0 ? "-inf" : "inf";
    char buf[400];
    auto fmt = abs(d) >= 1e16 || (d != 0 && abs(d) < 1e-4) ? chars_format::scientific : chars_format::fixed;
    auto [end, ec] = to_chars(buf, buf + sizeof(buf), d, fmt);
    need(ec == errc{}, "E_OUTPUT");
    S s(buf, end);
    auto e = s.find('e');
    if (e != S::npos)
        return s.substr(0, e + 1) + to_string(stoi(s.substr(e + 1)));
    if (s.find('.') == S::npos)
        s += ".0";
    return s;
}
I binary(const S &s, Ty t, I a, I b) {
    auto cmp = [&](auto x, auto y) -> I {
        if (s == "==")
            return x == y;
        if (s == "!=")
            return x != y;
        if (s == "<")
            return x < y;
        if (s == ">")
            return x > y;
        if (s == "<=")
            return x <= y;
        return x >= y;
    };
    if (t == Real) {
        double x = bit_cast<double>(a), y = bit_cast<double>(b);
        if (priority(s) == 4)
            return cmp(x, y);
        return bit_cast<I>(s == "+"   ? x + y
                           : s == "-" ? x - y
                           : s == "*" ? x * y
                           : s == "/" ? x / y
                                      : fmod(x, y));
    }
    if (priority(s) == 4)
        return cmp(a, b);
    if (s == "/" || s == "%") {
        need(b != 0, "E_DIV_ZERO");
        need(a != INT64_MIN || b != -1, "E_OVERFLOW");
        return s == "/" ? a / b : a % b;
    }
    I r = 0;
    bool overflow = s == "+"   ? __builtin_add_overflow(a, b, &r)
                    : s == "-" ? __builtin_sub_overflow(a, b, &r)
                               : __builtin_mul_overflow(a, b, &r);
    need(!overflow, "E_OVERFLOW");
    return r;
}
S numbers(const Words &v) {
    S data;
    for (I n : v)
        data += to_string(n) + "\n";
    return data;
}
struct VM {
    const Program &p;
    enum class Fetch { Tape, BootstrapBlocks };
    Fetch fetch = Fetch::Tape;
    Limits lim;
    Stats stats;
    Strings output;
    optional<S> input;
    S path;
    U written = 0;
    map<I, Words> heap;
    Span current{};
    VM(const Program &p, Limits l = {}, optional<S> data = nullopt, S path = {})
        : p(p), lim(l), input(move(data)), path(move(path)) {}
    struct Val {
        I x = 0;
        bool owner = false;
        const S *text = nullptr;
    };
    void tick() {
        if (stats.steps >= lim.steps)
            throw Error("E_STEPS");
        ++stats.steps;
    }
    void event(S s) {
        if (stats.events.size() < 1024)
            stats.events.push_back(move(s));
    }
    Val allocate(U len) {
        ++stats.attempts;
        need(len <= (lim.quota - stats.live) / 8, "E_QUOTA");
        need(stats.attempts != lim.fail && len <= 134217728, "E_ALLOC");
        I id = I(stats.alloc) + 1;
        try {
            heap.try_emplace(id, size_t(len));
        } catch (const bad_alloc &) {
            throw Error("E_ALLOC");
        }
        ++stats.alloc;
        stats.live += len * 8;
        stats.peak = max(stats.peak, stats.live);
        event("allocate:" + to_string(id) + ":" + to_string(len * 8));
        return {id, true};
    }
    void release(Val &v) {
        if (v.owner) {
            stats.live -= heap.at(v.x).size() * 8;
            heap.erase(v.x);
            ++stats.freed;
            event("release:" + to_string(v.x));
        }
        v = {};
    }
    void release_group(vector<Val> &v) {
        Words ids;
        for (auto &x : v)
            if (x.owner)
                ids.push_back(x.x);
        sort(ids.rbegin(), ids.rend());
        for (I id : ids) {
            Val x{id, true};
            release(x);
        }
    }
    Val bound() {
        if (!input) {
            need(!path.empty(), "E_INPUT_UNBOUND");
            input = readfile(wide(path), 1048576, "E_INPUT_IO", "E_INPUT_BYTES");
        }
        auto &data = *input;
        need(data.size() <= 1048576, "E_INPUT_BYTES");
        for (size_t i = 0; i < data.size(); ++i)
            tick();
        size_t pos = 0;
        int line = 1;
        try {
            while (pos < data.size()) {
                if (nextcp(data, pos) == 10)
                    ++line;
            }
        } catch (const Error &) {
            Error e("E_INPUT_ENCODING");
            e.line = line;
            throw e;
        }
        Words all;
        auto s = nobom(data);
        istringstream stream(s);
        S raw;
        while (getline(stream, raw)) {
            if (!stream.eof() && raw.ends_with('\r'))
                raw.pop_back();
            auto b = raw.find_first_not_of(" \t");
            S word = b == S::npos ? "" : raw.substr(b, raw.find_last_not_of(" \t") - b + 1);
            try {
                size_t j = word.starts_with('+') || word.starts_with('-') ? 1 : 0;
                need(word.size() > j && word.find_first_not_of("0123456789", j) == S::npos, "E_INPUT_LINE");
                I x = decimal<I>(word[0] == '+' ? word.substr(1) : word, "E_INPUT_RANGE");
                need(all.size() < 10000, "E_INPUT_ELEMENTS");
                all.push_back(x);
            } catch (Error &e) {
                e.line = int(all.size() + 1);
                throw;
            }
        }
        need(!all.empty(), "E_INPUT_EMPTY");
        auto v = allocate(all.size());
        try {
            for (size_t i = 0; i < all.size(); i++) {
                tick();
                heap.at(v.x)[i] = all[i];
            }
        } catch (...) {
            release(v);
            throw;
        }
        return v;
    }
    Val builtin(const S &id, const vector<Val> &args, Ty type) {
        if (id == "core.input.read_i64")
            return bound();
        auto a = args[0];
        if (id == "core.io.print") {
            S s;
            auto add = [&](S x) {
                need(s.size() + x.size() + 1 <= lim.output - written, "E_OUTPUT");
                s += x;
            };
            switch (type) {
            case Int:
                add(to_string(a.x));
                break;
            case Flag:
                add(a.x ? "true" : "false");
                break;
            case Real:
                add(floats(bit_cast<double>(a.x)));
                break;
            case Unit:
                add("()");
                break;
            case Text:
                need(a.text, "E_IR_RUNTIME");
                add(*a.text);
                break;
            case Arr: {
                add("[");
                bool first = true;
                for (auto i : heap.at(a.x)) {
                    tick();
                    if (!first)
                        add(", ");
                    first = false;
                    add(to_string(i));
                }
                add("]");
                break;
            }
            }
            written += s.size() + 1;
            output.push_back(move(s));
            return {};
        }
        Words &v = heap.at(a.x);
        if (id == "core.array.len")
            return {I(v.size())};
        if (id == "core.array.sum") {
            I s = 0;
            for (auto x : v) {
                tick();
                need(!__builtin_add_overflow(s, x, &s), "E_OVERFLOW");
            }
            return {s};
        }
        if (id == "core.array.clone") {
            auto r = allocate(v.size());
            try {
                for (size_t j = 0; j < v.size(); j++) {
                    tick();
                    heap.at(r.x)[j] = v[j];
                    ++stats.copies;
                }
            } catch (...) {
                release(r);
                throw;
            }
            return r;
        }
        I i = args[1].x;
        need(U(i) < v.size(), "E_BOUNDS");
        if (id == "core.array.get")
            return {v[i]};
        v[i] = args[2].x;
        return {};
    }
    Val call(int fn, vector<Val> args, int depth, Span site) {
        auto &f = p.functions.at(fn);
        vector<Val> slots(f.slots.size()), r(f.regs.size());
        for (size_t j = 0; j < args.size(); j++)
            slots[f.params[j]] = args[j];
        auto cleanup_frame = [&]() {
            slots.insert(slots.end(), r.begin(), r.end());
            release_group(slots);
        };
        try {
            current = site;
            need(U(depth) < lim.depth, "E_DEPTH");
            // The first layout pass traverses the checked CFG without resolving a
            // single address. No missing tape can implicitly select this mode.
            int pc = 0;
            size_t offset = 0;
            auto next = [&]() -> const Op & {
                if (fetch == Fetch::Tape)
                    return f.tape.at(pc++);
                auto &block = f.blocks.at(pc);
                if (offset < block.ops.size())
                    return block.ops[offset++];
                offset = 0;
                return block.term;
            };
            for (;;) {
                auto &o = next();
                current = o.w;
                tick();
                int x = o.x, y = o.y;
                auto put = [&](Val v) {
                    release(r[o.d]);
                    r[o.d] = v;
                };
                switch (o.k) {
                case Constant:
                    put({o.literal, false, &o.s});
                    break;
                case Load:
                    if (f.regs[o.d].mode == Take)
                        put(exchange(slots[x], {}));
                    else {
                        Val v = slots[x];
                        v.owner = false;
                        put(v);
                    }
                    break;
                case Store:
                    release(slots[x]);
                    slots[x] = exchange(r[y], {});
                    break;
                case Array: {
                    Val v = allocate(o.args.size());
                    put(v);
                    auto &a = heap.at(v.x);
                    for (size_t j = 0; j < a.size(); ++j) {
                        tick();
                        a[j] = r[o.args[j]].x;
                    }
                    break;
                }
                case Range: {
                    I a = r[x].x, b = r[y].x;
                    Val v = allocate(b > a ? U(b) - U(a) : 0);
                    put(v);
                    for (auto &i : heap.at(v.x)) {
                        tick();
                        i = a++;
                    }
                    break;
                }
                case Unary: {
                    I a = r[x].x;
                    Ty t = f.regs[x].type;
                    if (t == Int) {
                        need(a != INT64_MIN, "E_OVERFLOW");
                        put({-a});
                    } else if (t == Real)
                        put({bit_cast<I>(-bit_cast<double>(a))});
                    else
                        put({!a});
                    break;
                }
                case Binary:
                    put({binary(o.s, f.regs[x].type, r[x].x, r[y].x)});
                    break;
                case Call: {
                    vector<Val> params;
                    params.reserve(o.args.size());
                    for (size_t j = 0; j < o.args.size(); j++) {
                        int i = o.args[j];
                        bool take = x >= 0 && p.functions[x].slots[p.functions[x].params[j]].mode == Take;
                        if (take)
                            params.push_back(exchange(r[i], {}));
                        else {
                            auto v = r[i];
                            v.owner = false;
                            params.push_back(v);
                        }
                    }
                    Val result;
                    try {
                        result = x >= 0
                                     ? call(x, move(params), depth + 1, o.w)
                                     : builtin(o.s, params, o.args.empty() ? Unit : f.regs[o.args[0]].type);
                    } catch (Error &e) {
                        if (x >= 0)
                            e.trace.push_back(o.w);
                        for (int a : o.args)
                            release(r[a]);
                        throw;
                    }
                    for (int a : o.args)
                        release(r[a]);
                    put(result);
                    break;
                }
                case Drop:
                    release(r[x]);
                    break;
                case Clear: {
                    vector<Val> values;
                    for (int a : o.args)
                        values.push_back(exchange(slots[a], {}));
                    release_group(values);
                    break;
                }
                case Jump:
                    pc = x;
                    break;
                case Branch:
                    pc = r[o.d].x ? x : y;
                    break;
                case Return: {
                    Val v = x < 0 ? Val{} : exchange(r[x], {});
                    cleanup_frame();
                    return v;
                }
                case Dead:
                    throw Error("E_IR_RUNTIME");
                }
            }
        } catch (Error &e) {
            if (!e.where.a && !e.where.b)
                e.where = current;
            cleanup_frame();
            throw;
        }
    }
    void run() {
        need(lim.depth <= 64, "E_LIMIT_CONFIG");
        call(p.entry, {}, 0, {});
        need(heap.empty(), "E_IR_RUNTIME");
    }
};
Words execute(const Program &p, const Words &in, U steps = 2000000, U bytes = 65536,
              VM::Fetch fetch = VM::Fetch::Tape) {
    need(!in.empty() && in.size() <= 10000, "E_FRAME");
    VM vm(p, {steps, 8000000, 64, bytes}, numbers(in));
    vm.fetch = fetch;
    vm.run();
    Words result;
    for (auto &line : vm.output)
        result.push_back(decimal<I>(line, "E_FRAME"));
    return result;
}
// Native bootstrap is restricted to the layout program itself. Later images
// receive their exits from CCL. Check targets against the symbolic CFG before use.
Words descriptors(const Function &f) {
    Words a;
    for (auto &b : f.blocks) {
        auto &t = b.term;
        a.push_back(I(b.ops.size()));
        a.push_back(t.k == Return ? 0 : t.k == Dead ? 1 : t.k == Jump ? 2 + t.x : 4098 + 4096 * t.x + t.y);
    }
    return a;
}
void install(Function &f, const Words &image) {
    size_t n = f.blocks.size();
    need(image.size() == 1 + 3 * n, "E_LAYOUT");
    vector<int> labels;
    int pc = 0;
    for (auto &b : f.blocks) {
        labels.push_back(pc);
        pc += int(b.ops.size()) + 1;
    }
    need(image[0] == pc, "E_LAYOUT");
    vector<Op> tape;
    tape.reserve(pc);
    for (size_t j = 0; j < n; ++j) {
        auto &b = f.blocks[j];
        auto t = b.term;
        I k = image[1 + j * 3], x = image[2 + j * 3], y = image[3 + j * 3];
        need(k == int(t.k) - int(Return) && x == (t.k >= Jump ? labels.at(t.x) : -1) &&
                 y == (t.k == Branch ? labels.at(t.y) : -1),
             "E_LAYOUT");
        tape.insert(tape.end(), b.ops.begin(), b.ops.end());
        t.k = Kind(int(Return) + int(k));
        if (t.k >= Jump)
            t.x = int(x);
        if (t.k == Branch)
            t.y = int(y);
        tape.push_back(move(t));
    }
    f.tape = move(tape);
}
vector<Words> assemble(Program &target, const Program &builder, VM::Fetch fetch = VM::Fetch::Tape) {
    vector<Words> images;
    for (auto &f : target.functions) {
        auto image = execute(builder, descriptors(f), 8000000, 262144, fetch);
        install(f, image);
        images.push_back(move(image));
    }
    return images;
}
struct Bootstrap {
    Program builder;
    vector<Words> one, two;
    Bootstrap() {
        auto first = compile(bundle::layout);
        auto second = compile(bundle::layout);
        one = assemble(second, first, VM::Fetch::BootstrapBlocks);
        builder = compile(bundle::layout);
        two = assemble(builder, second);
        need(one == two, "E_REBUILD");
    }
    Program build(const S &source, S locale = "en") const {
        auto app = compile(source, locale);
        assemble(app, builder);
        return app;
    }
};
} // namespace seed
