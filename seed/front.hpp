#pragma once
#include "model.hpp"
namespace seed {
struct Token {
    S s;
    Span w;
    char kind;
};
bool identifier(int c, bool first) {
    if (c < 128)
        return c == '_' || isalpha(c) || (!first && isdigit(c));
    if (c > 65535)
        return c >= 0x20000 && c < 0x32400;
    WORD mask = 0;
    wchar_t ch = wchar_t(c);
    GetStringTypeW(CT_CTYPE1, &ch, 1, &mask);
    return mask & C1_ALPHA || (!first && ((mask & C1_DIGIT) || (c >= 0x300 && c <= 0x36f)));
}
struct Front {
    map<S, S> keywords, aliases;
    set<S> reserved;
    vector<Token> tokens;
    void lex(const S &src, const S &locale) {
        need(src.size() <= 1048576, "E_SOURCE_LIMIT");
        wide(src);
        auto data = parse(bundle::registry);
        need(data.obj().contains(locale), "E_LOCALE_UNKNOWN");
        for (auto &[key, val] : data[locale]["keywords"].obj()) {
            keywords[key] = val.str();
            reserved.insert(val.str());
        }
        for (auto &[key, val] : data[locale]["aliases"].obj())
            aliases[key] = val.list().size() == 1 ? val.list()[0].str() : "";
        Ids ind{0};
        for (size_t base = src.starts_with("\xef\xbb\xbf") ? 3 : 0; base < src.size();) {
            auto end = src.find('\n', base);
            if (end == S::npos)
                end = src.size();
            S line = src.substr(base, end - base);
            while (!line.empty() && line.back() == '\r')
                line.pop_back();
            auto offset = base;
            base = end + 1;
            size_t i = line.find_first_not_of(' ');
            if (i == S::npos || line[i] == '#')
                continue;
            Span indent{int(offset), int(offset + i)};
            need(line[i] != '\t', "E_INDENT", indent);
            if (int(i) > ind.back()) {
                need(ind.size() < 64, "E_DEPTH", indent);
                ind.push_back(int(i));
                tokens.push_back({"<indent>", indent, 'i'});
            } else {
                while (int(i) < ind.back()) {
                    tokens.push_back({"<end>", indent, 'i'});
                    ind.pop_back();
                }
                need(int(i) == ind.back(), "E_INDENT", indent);
            }
            while (i < line.size()) {
                if (line[i] == '#')
                    break;
                if (line[i] == ' ' || line[i] == '\t') {
                    ++i;
                    continue;
                }
                auto b = i;
                int c = nextcp(line, i);
                Span w{int(offset + b), int(offset + i)};
                S s;
                char kind = 's';
                if (identifier(c, true)) {
                    while (i < line.size()) {
                        size_t k = i;
                        if (!identifier(nextcp(line, k), false))
                            break;
                        i = k;
                    }
                    s = normalize(line.substr(b, i - b));
                    if (keywords.contains(s))
                        s = keywords.at(s);
                    kind = 'w';
                } else if (c < 128 && isdigit(c)) {
                    while (i < line.size()) {
                        char a = line[i];
                        if (isdigit((unsigned char)a)) {
                            ++i;
                            continue;
                        }
                        if (a == '_') {
                            need(i + 1 < line.size() && isdigit((unsigned char)line[i + 1]) &&
                                     isdigit((unsigned char)line[i - 1]),
                                 "E_LITERAL", w);
                            ++i;
                            continue;
                        }
                        if (a == '.' && !line.substr(i, 2).starts_with("..")) {
                            ++i;
                            continue;
                        }
                        if (a == 'e' || a == 'E') {
                            ++i;
                            if (i < line.size() && (line[i] == '+' || line[i] == '-'))
                                ++i;
                            continue;
                        }
                        break;
                    }
                    s = line.substr(b, i - b);
                    erase(s, '_');
                    kind = 'n';
                } else if (c == '"') {
                    kind = 't';
                    while (i < line.size() && line[i] != '"') {
                        char a = line[i++];
                        if (a == '\\') {
                            need(i < line.size(), "E_STRING", w);
                            auto k = S("nt\"\\").find(line[i++]);
                            need(k != S::npos, "E_STRING", w);
                            a = "\n\t\"\\"[k];
                        }
                        s += a;
                    }
                    need(i < line.size(), "E_STRING", w);
                    ++i;
                } else {
                    need(c < 128 && S("(),:+-*/%<>!=.[]").find(char(c)) != S::npos, "E_CHARACTER", w);
                    s = line.substr(b, 1);
                    S two = line.substr(b, 2);
                    if (two == "->" || two == "==" || two == "!=" || two == "<=" || two == ">=" ||
                        two == "..") {
                        s = two;
                        ++i;
                    }
                }
                w.b = int(i + offset);
                tokens.push_back({s, w, kind});
                need(tokens.size() <= 300000, "E_SOURCE_LIMIT");
            }
            tokens.push_back({"\n", {int(end), int(end)}, 'i'});
        }
        while (ind.size() > 1) {
            ind.pop_back();
            tokens.push_back({"<end>", {}, 'i'});
        }
        tokens.push_back({"<eof>", {}, 'i'});
    }
    size_t pos = 0;
    const Token &tok() const { return tokens.at(pos); }
    bool at(const S &name) const { return tok().kind != 't' && tok().s == name; }
    bool eat(const S &name) {
        if (!at(name))
            return false;
        ++pos;
        return true;
    }
    void expect(const S &s) { need(eat(s), "E_PARSE", tok().w, "expected " + s); }
    S name() {
        need(tok().kind == 'w', "E_PARSE", tok().w, "name");
        return tokens[pos++].s;
    }
    Ty type() {
        if (eat("Array")) {
            expect("<");
            expect("I64");
            expect(">");
            return Arr;
        }
        for (int i = 0; i <= Unit; i++)
            if (eat(types[i]))
                return Ty(i);
        throw Error("E_PARSE", "unknown type", tok().w);
    }
    Program p;
    map<S, int> index;
    vector<size_t> bodies;
    Function *f = nullptr;
    void headers() {
        while (!at("<eof>")) {
            auto w = tok().w;
            expect("fn");
            S n = name();
            need(!index.contains(n) && !aliases.contains(n) && (n == "main" || !reserved.contains(n)),
                 "E_NAME", w, n);
            need(p.functions.size() < 256, "E_PARSE", w);
            index[n] = int(p.functions.size());
            p.functions.emplace_back();
            f = &p.functions.back();
            f->name = n;
            expect("(");
            if (!at(")"))
                do {
                    Mode m = Read;
                    if (eat("mut"))
                        m = Mut;
                    else if (eat("take"))
                        m = Take;
                    else
                        eat("read");
                    auto arg = name();
                    expect(":");
                    Ty t = type();
                    need(!reserved.contains(arg) && !aliases.contains(arg) &&
                             none_of(f->slots.begin(), f->slots.end(),
                                     [&](auto &v) { return v.name == arg; }),
                         "E_NAME", w, arg);
                    if (t != Arr) {
                        need(m == Read, "E_PARSE", w);
                        m = Copy;
                    }
                    f->params.push_back(int(f->slots.size()));
                    f->slots.push_back({arg, t, m, m == Mut});
                } while (eat(","));
            expect(")");
            if (eat("->"))
                f->result = type();
            bodies.push_back(pos);
            expect(":");
            expect("\n");
            expect("<indent>");
            int depth = 1;
            while (depth) {
                need(!at("<eof>"), "E_PARSE", tok().w);
                if (at("<indent>"))
                    ++depth;
                if (at("<end>"))
                    --depth;
                ++pos;
            }
        }
        need(index.contains("main"), "E_ENTRY");
        p.entry = index.at("main");
        auto &e = p.functions[p.entry];
        need(e.result == Unit && e.params.empty(), "E_ENTRY");
    }
    struct Expr {
        S kind, s;
        Span w;
        Ids args;
        int height;
    };
    vector<Expr> arena;
    int node(S k, S v, Span w, Ids args = {}) {
        int h = 1;
        for (int a : args)
            h = max(h, 1 + arena[a].height);
        need(h <= 64 && arena.size() < 65536, "E_AST_DEPTH", w);
        arena.push_back({move(k), move(v), w, move(args), h});
        return int(arena.size() - 1);
    }
    int expr(int low = 1, int depth = 0) {
        auto t = tok();
        need(depth < 64, "E_PARSE", t.w);
        int l;
        auto nested = [&](int level = 1) { return expr(level, depth + 1); };
        auto sequence = [&](S close) {
            Ids ids;
            if (!at(close))
                do {
                    ids.push_back(nested());
                } while (eat(","));
            expect(close);
            return ids;
        };
        if (eat("take") || eat("mut"))
            l = node(t.s, name(), t.w);
        else if (eat("-") || eat("not")) {
            if (t.s == "-" && tok().kind == 'n') {
                S raw = tokens[pos++].s;
                l = node("num", "-" + raw, t.w);
            } else
                l = node("unary", t.s, t.w, {nested(7)});
        } else if (eat("(")) {
            l = node("group", "", t.w, {nested()});
            expect(")");
        } else if (eat("["))
            l = node("array", "", t.w, sequence("]"));
        else {
            ++pos;
            if (t.kind == 'n')
                l = node("num", t.s, t.w);
            else if (t.kind == 't')
                l = node("text", t.s, t.w);
            else if (t.kind == 'w')
                l = node(t.s == "true" || t.s == "false" ? "bool" : "var", t.s, t.w);
            else
                throw Error("E_PARSE", "expected expression", t.w);
        }
        for (;;) {
            if (eat("(")) {
                need(arena[l].kind == "var", "E_PARSE", t.w);
                S key = arena[l].s;
                l = node("call", key, t.w, sequence(")"));
                continue;
            }
            if (eat("[")) {
                int ix = nested();
                expect("]");
                l = node("index", "", t.w, {l, ix});
                continue;
            }
            int rank = tok().kind == 't' ? 0 : priority(tok().s);
            if (rank < low)
                break;
            S op = tokens[pos++].s;
            need(!(rank == 4 && arena[l].kind == "bin" && priority(arena[l].s) == 4), "E_PARSE", t.w);
            int right = nested(rank + 1);
            l = node("bin", op, t.w, {l, right});
        }
        return l;
    }
    using Env = map<S, pair<int, bool>>;
    Env env;
    map<int, int> borrows;
    int cur = 0;
    int block() {
        need(f->blocks.size() < 4096, "E_IR");
        f->blocks.emplace_back();
        return int(f->blocks.size() - 1);
    }
    int reg(Ty t, Mode mode = Copy) {
        need(f->regs.size() < 65536, "E_IR");
        f->regs.push_back({t, mode});
        return int(f->regs.size() - 1);
    }
    int emit(Op o) {
        int r = o.d;
        f->blocks[cur].ops.push_back(move(o));
        return r;
    }
    void end(Op op) { f->blocks[cur].term = move(op); }
    void jump(int x) { end({Jump, {}, -1, x}); }
    int literal(Span w, Ty type, I value, S s = "") {
        Op op(Constant, w, reg(type), -1, -1, move(s));
        op.literal = value;
        return emit(move(op));
    }
    int declare(S n, Ty t, bool writable, Span w) {
        need(!env.contains(n) && !aliases.contains(n) && !reserved.contains(n), "E_NAME", w, n);
        need(f->slots.size() < 65536, "E_IR");
        int a = int(f->slots.size());
        f->slots.push_back({n, t, owned(t), writable});
        env[n] = {a, true};
        return a;
    }
    int load(const S &n, Mode mode, bool mark, Span w) {
        need(env.contains(n), "E_NAME", w, n);
        auto &[ix, live] = env.at(n);
        auto &s = f->slots[ix];
        need(live, "E_MOVED", w, n);
        if (s.type != Arr) {
            need(!mark, "E_CALL_MODE", w);
            mode = Copy;
        } else {
            int &b = borrows[ix];
            if (mode == Take) {
                need(mark, "E_MOVE_EXPLICIT", w, n);
                need(s.mode == Take, "E_TAKE_BORROWED", w);
                need(b == 0, "E_BORROW", w);
                live = false;
            } else if (mode == Mut) {
                need(mark && s.writable, "E_MUTABILITY", w);
                need(b == 0, "E_BORROW", w);
                b = -1;
            } else {
                need(b >= 0, "E_BORROW", w);
                ++b;
                mode = Read;
            }
        }
        return emit({Load, w, reg(s.type, mode), ix});
    }
    void merge(const Env &other) {
        for (auto &[n, v] : env)
            v.second &= other.at(n).second;
    }
    int typed(int e, Ty t, Mode want = Copy) {
        int r = lower(e, want);
        need(f->regs[r].type == t, "E_TYPE", arena[e].w);
        return r;
    }
    int lower(int id, Mode want) {
        auto &e = arena[id];
        auto &k = e.kind;
        auto &s = e.s;
        auto w = e.w;
        auto &args = e.args;
        if (k == "group")
            return lower(args[0], want);
        need(want != Mut || k == "mut", "E_CALL_MODE", w);
        if (k == "var")
            return load(s, want, false, w);
        if (k == "mut" || k == "take") {
            need(want == (k == "mut" ? Mut : Take), "E_CALL_MODE", w);
            return load(s, want, true, w);
        }
        if (k == "bool")
            return literal(w, Flag, s == "true");
        if (k == "text")
            return literal(w, Text, 0, s);
        if (k == "num") {
            if (s.find_first_of(".eE") == S::npos)
                return literal(w, Int, decimal<I>(s, "E_LITERAL", w));
            double v = decimal<double>(s, "E_LITERAL", w);
            need(isfinite(v), "E_LITERAL", w);
            return literal(w, Real, bit_cast<I>(v));
        }
        if (k == "array") {
            Ids items;
            for (int i : args)
                items.push_back(typed(i, Int));
            return emit({Array, w, reg(Arr, Take), -1, -1, "", move(items)});
        }
        if (k == "unary") {
            int a = lower(args[0], Copy);
            Ty t = f->regs[a].type;
            need(s == "not" ? t == Flag : t == Int || t == Real, "E_TYPE", w);
            return emit({Unary, w, reg(t), a, -1, s});
        }
        if (k == "bin") {
            if (s == "..") {
                int a = typed(args[0], Int);
                int b = typed(args[1], Int);
                return emit({Range, w, reg(Arr, Take), a, b});
            }
            if (s == "and" || s == "or") {
                int a = typed(args[0], Flag);
                auto saved = env;
                int rhs = block(), skip = block(), join = block();
                int slot = int(f->slots.size());
                f->slots.push_back({"$logic", Flag, Copy, true});
                end({Branch, {}, a, s == "and" ? rhs : skip, s == "and" ? skip : rhs});
                cur = rhs;
                int b = typed(args[1], Flag);
                emit({Store, w, -1, slot, b});
                jump(join);
                merge(saved);
                cur = skip;
                int r = literal(w, Flag, s == "or");
                emit({Store, w, -1, slot, r});
                jump(join);
                cur = join;
                return emit({Load, w, reg(Flag), slot});
            }
            int a = lower(args[0], Copy);
            int b = lower(args[1], Copy);
            Ty t = f->regs[a].type;
            need(t == f->regs[b].type && binary_ok(t, s), "E_TYPE", w, s);
            return emit({Binary, w, reg(priority(s) == 4 ? Flag : t), a, b, s});
        }
        S builtin;
        int fn = -1;
        Signature sig;
        if (k == "index" || aliases.contains(s)) {
            builtin = k == "index" ? "core.array.get" : aliases.at(s);
            need(!builtin.empty(), "E_ALIAS_AMBIGUOUS", w, s);
            sig = builtins.at(builtin);
            if (builtin == "core.input.read_i64")
                p.input = true;
        } else {
            need(index.contains(s), "E_NAME", w, s);
            fn = index.at(s);
            sig = p.functions[fn].sig();
        }
        need(args.size() == sig.args.size(), "E_ARGUMENTS", w, s);
        auto prior = borrows;
        Ids regs;
        for (size_t j = 0; j < args.size(); ++j)
            regs.push_back(builtin == "core.io.print" ? lower(args[j], Read)
                                                      : typed(args[j], sig.args[j].type, sig.args[j].mode));
        borrows = move(prior);
        return emit({Call, w, reg(sig.result, owned(sig.result)), fn, -1, builtin, move(regs)});
    }
    bool body() {
        expect(":");
        expect("\n");
        expect("<indent>");
        bool terminal = false;
        Strings locals;
        Span w;
        while (!eat("<end>")) {
            w = tok().w;
            need(!terminal, "E_UNREACHABLE", w);
            need(!at("<eof>"), "E_PARSE", w);
            if (eat("if")) {
                int r = typed(expr(), Flag);
                auto saved = env;
                int yes = block(), no = block(), join = block();
                end({Branch, {}, r, yes, no});
                cur = yes;
                bool a = body();
                auto left = env;
                if (!a)
                    jump(join);
                env = saved;
                cur = no;
                bool b = eat("else") && body();
                if (!b)
                    jump(join);
                cur = join;
                terminal = a && b;
                if (!a && b)
                    env = left;
                else if (!a)
                    merge(left);
                continue;
            }
            if (eat("while")) {
                auto saved = env;
                int head = block(), run = block(), done = block();
                jump(head);
                cur = head;
                int r = typed(expr(), Flag);
                auto after = env;
                end({Branch, {}, r, run, done});
                cur = run;
                if (!body()) {
                    need(env == saved, "E_LOOP_MOVE", w);
                    jump(head);
                }
                env = move(after);
                cur = done;
                continue;
            }
            if (eat("for")) {
                S n = name();
                expect("in");
                int range = expr();
                auto &e = arena[range];
                need(e.kind == "bin" && e.s == "..", "E_PARSE", w);
                int a = typed(e.args[0], Int);
                int b = typed(e.args[1], Int);
                int slot = declare(n, Int, false, w);
                emit({Store, w, -1, slot, a});
                auto saved = env;
                int head = block(), run = block(), done = block();
                jump(head);
                cur = head;
                int i = load(n, Copy, false, w);
                int test = emit({Binary, w, reg(Flag), i, b, "<"});
                end({Branch, {}, test, run, done});
                cur = run;
                if (!body()) {
                    need(env == saved, "E_LOOP_MOVE", w);
                    int k = load(n, Copy, false, w);
                    int one = literal(w, Int, 1);
                    int next = emit({Binary, w, reg(Int), k, one, "+"});
                    emit({Store, w, -1, slot, next});
                    jump(head);
                }
                env = move(saved);
                env.erase(n);
                cur = done;
                emit({Clear, w, -1, -1, -1, "", {slot}});
                continue;
            }
            if (at("let") || at("var")) {
                bool mut = eat("var");
                if (!mut)
                    expect("let");
                auto n = name();
                int annotation = eat(":") ? int(type()) : -1;
                expect("=");
                int r = lower(expr(), Take);
                auto ty = f->regs[r].type;
                need(annotation < 0 || annotation == ty, "E_TYPE", w);
                int slot = declare(n, ty, mut, w);
                locals.push_back(n);
                emit({Store, w, -1, slot, r});
            } else if (eat("return")) {
                int r = -1;
                if (!at("\n"))
                    r = typed(expr(), f->result, Take);
                else
                    need(f->result == Unit, "E_RETURN", w);
                end({Return, {}, -1, r});
                terminal = true;
            } else if (tok().kind == 'w' && tokens.at(pos + 1).s == "=") {
                S n = name();
                expect("=");
                need(env.contains(n), "E_NAME", w);
                int slot = env.at(n).first;
                auto s = f->slots[slot];
                need(s.writable && (s.type != Arr || s.mode == Take), "E_MUTABILITY", w);
                int r = typed(expr(), s.type, Take);
                emit({Store, w, -1, slot, r});
                env.at(n).second = true;
            } else {
                int r = lower(expr(), Take);
                emit({Drop, w, -1, r});
            }
            expect("\n");
        }
        Ids dead;
        for (auto it = locals.rbegin(); it != locals.rend(); ++it) {
            dead.push_back(env.at(*it).first);
            env.erase(*it);
        }
        if (!terminal && !dead.empty())
            emit({Clear, w, -1, -1, -1, "", move(dead)});
        return terminal;
    }
    Program run(const S &src, const S &locale) {
        lex(src, locale);
        headers();
        for (size_t i = 0; i < bodies.size(); i++) {
            f = &p.functions[i];
            cur = block();
            pos = bodies[i];
            env.clear();
            borrows.clear();
            for (int j : f->params)
                env[f->slots[j].name] = {j, true};
            if (!body()) {
                need(f->result == Unit, "E_RETURN", tokens[bodies[i]].w);
                end({Return});
            }
        }
        verify(p);
        return move(p);
    }
};
Program compile(const S &src, S locale = "en") { return Front{}.run(src, locale); }
} // namespace seed
