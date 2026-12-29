#pragma once
#define NOMINMAX
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <bcrypt.h>
#include <fcntl.h>
#include <io.h>
#include <algorithm>
#include <bit>
#include <charconv>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <limits>
#include <map>
#include <optional>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <variant>
#include <vector>
#include "sources.hpp"

namespace seed {
using namespace std;
namespace fs = std::filesystem;
using S = string;
using I = int64_t;
using U = uint64_t;
using Words = vector<I>;
using Strings = vector<S>;
using Ids = vector<int>;
struct Span {
    int a = 0, b = 0;
};
struct Error {
    S code, detail;
    Span where;
    vector<Span> trace;
    int line = 0;
    Error(S c, S d = {}, Span w = {}) : code(move(c)), detail(move(d)), where(w) {}
};
void need(bool ok, S code = "E_IR", Span w = {}, S why = "") {
    if (!ok)
        throw Error(code, why, w);
}
template <class T> T decimal(const S &s, S code = "E_IR", Span w = {}) {
    T x{};
    auto [end, err] = from_chars(s.data(), s.data() + s.size(), x);
    need(err == errc{} && end == s.data() + s.size(), code, w, s.substr(0, 60));
    return x;
}
wstring wide(const S &s) {
    if (s.empty())
        return {};
    auto n = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, s.data(), int(s.size()), nullptr, 0);
    need(n > 0, "E_ENCODING");
    wstring r(n, 0);
    MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, s.data(), int(s.size()), r.data(), n);
    return r;
}
S utf8(const wstring &s) {
    if (s.empty())
        return {};
    auto n = WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, s.data(), int(s.size()), nullptr, 0,
                                 nullptr, nullptr);
    need(n > 0, "E_ENCODING");
    S r(n, 0);
    WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, s.data(), int(s.size()), r.data(), n, nullptr,
                        nullptr);
    return r;
}
S normalize(const S &s) {
    if (s.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789") == S::npos)
        return s;
    auto a = wide(s);
    int n = NormalizeString(NormalizationC, a.data(), a.size(), nullptr, 0);
    need(n > 0, "E_ENCODING");
    wstring b(n, 0);
    n = NormalizeString(NormalizationC, a.data(), a.size(), b.data(), n);
    need(n > 0, "E_ENCODING");
    b.resize(n);
    return utf8(b);
}
int nextcp(const S &s, size_t &pos) {
    unsigned c = (unsigned char)s.at(pos++);
    if (c < 128)
        return int(c);
    int k = c < 224 ? 1 : c < 240 ? 2 : 3;
    need(c >= 194 && c <= 244 && pos + k <= s.size(), "E_ENCODING");
    c &= (1u << (6 - k)) - 1;
    for (int i = 0; i < k; ++i) {
        unsigned b = (unsigned char)s[pos++];
        need((b & 192) == 128, "E_ENCODING");
        c = c * 64 + (b & 63);
    }
    need((k == 1 || c >= 2048) && (k != 3 || c >= 65536) && c <= 0x10ffff && (c < 0xd800 || c > 0xdfff),
         "E_ENCODING");
    return int(c);
}
Words scalars(const S &s) {
    Words result;
    for (size_t i = 0; i < s.size();)
        result.push_back(nextcp(s, i));
    return result;
}
S scalar(I x) {
    need(x >= 0 && x <= 0x10ffff && (x < 0xd800 || x > 0xdfff), "E_ENCODING");
    if (x < 128)
        return S(1, char(x));
    if (x < 65536)
        return utf8(wstring(1, wchar_t(x)));
    x -= 65536;
    return utf8(wstring{wchar_t(0xd800 + x / 1024), wchar_t(0xdc00 + x % 1024)});
}
S trim(const S &s) {
    auto i = s.find_first_not_of(" \t\r\n");
    return i == S::npos ? "" : s.substr(i, s.find_last_not_of(" \t\r\n") - i + 1);
}
S nobom(const S &s) { return s.starts_with("\xef\xbb\xbf") ? s.substr(3) : s; }
S readfile(const fs::path &path, size_t bytes, S code = "E_IO", S limit = "E_SOURCE_LIMIT") {
    error_code ec;
    need(fs::is_regular_file(path, ec), code, {}, utf8(path.wstring()));
    ifstream f(path, ios::binary);
    need(bool(f), code);
    S data;
    char buf[16384];
    while (f) {
        f.read(buf, sizeof(buf));
        data.append(buf, f.gcount());
        need(data.size() <= bytes, limit);
    }
    need(f.eof() && !f.bad(), code);
    return data;
}
struct Handle {
    HANDLE h = INVALID_HANDLE_VALUE;
    Handle() = default;
    Handle(const Handle &) = delete;
    Handle &operator=(const Handle &) = delete;
    ~Handle() {
        if (h != INVALID_HANDLE_VALUE)
            CloseHandle(h);
    }
};
void exclusive(const fs::path &p, const S &data) {
    Handle f;
    f.h = CreateFileW(p.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_NEW, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (f.h == INVALID_HANDLE_VALUE)
        throw Error(GetLastError() == ERROR_FILE_EXISTS ? "E_OUTPUT_EXISTS" : "E_IO", utf8(p.wstring()));
    DWORD n = 0;
    need(WriteFile(f.h, data.data(), DWORD(data.size()), &n, nullptr) && n == data.size() &&
             FlushFileBuffers(f.h),
         "E_IO");
}
S quote(const S &s) {
    S r = "\"";
    const char *d = "0123456789abcdef";
    for (unsigned char c : s) {
        switch (c) {
        case '"':
        case '\\':
            r += '\\';
            r += char(c);
            break;
        case '\n':
            r += "\\n";
            break;
        case '\r':
            r += "\\r";
            break;
        case '\t':
            r += "\\t";
            break;
        case '\b':
            r += "\\b";
            break;
        case '\f':
            r += "\\f";
            break;
        default:
            if (c < 32) {
                r += "\\u00";
                r += d[c >> 4];
                r += d[c % 16];
            } else
                r += char(c);
        }
    }
    return r + "\"";
}
// The wire formats contain integers only. Floating literals use unsigned bit patterns.
struct J;
using Obj = map<S, J>;
using List = vector<J>;
struct J {
    variant<nullptr_t, bool, I, U, S, List, Obj> v;
    J() : v(nullptr) {}
    J(bool b) : v(b) {}
    J(const char *s) : v(S(s)) {}
    J(S s) : v(move(s)) {}
    J(I x) : v(x) {}
    J(int x) : v(I(x)) {}
    J(U x) : v(x) {}
    J(Obj x) : v(move(x)) {}
    J(List x) : v(move(x)) {}
    template <class T> bool is() const { return holds_alternative<T>(v); }
    template <class T> const T &as() const {
        need(is<T>());
        return get<T>(v);
    }
    const S &str() const { return as<S>(); }
    I num() const {
        if (is<U>()) {
            need(as<U>() <= U(INT64_MAX));
            return I(as<U>());
        }
        return as<I>();
    }
    int index() const {
        I n = num();
        need(n >= 0 && n <= INT32_MAX);
        return int(n);
    }
    U bits() const {
        if (is<U>())
            return as<U>();
        need(num() >= 0);
        return U(num());
    }
    const Obj &obj() const { return as<Obj>(); }
    const List &list() const { return as<List>(); }
    const J &operator[](const S &k) const {
        auto &i = obj();
        auto a = i.find(k);
        need(a != i.end(), "E_IR", {}, "missing " + k);
        return a->second;
    }
    void fields(initializer_list<S> names) const {
        need(names.size() == obj().size());
        for (auto &k : names)
            need(obj().contains(k));
    }
    void write(S &out, bool canonical = false) const {
        if (is<nullptr_t>())
            out += "null";
        else if (is<bool>())
            out += as<bool>() ? "true" : "false";
        else if (is<I>())
            out += to_string(as<I>());
        else if (is<U>())
            out += to_string(as<U>());
        else if (is<S>())
            out += quote(str());
        else if (is<List>()) {
            out += '[';
            bool first = true;
            for (auto &x : list()) {
                if (!first)
                    out += ',';
                first = false;
                x.write(out, canonical);
            }
            out += ']';
        } else {
            out += '{';
            bool first = true;
            for (auto &[k, x] : obj()) {
                if (canonical && (k == "display" || k == "span"))
                    continue;
                if (!first)
                    out += ',';
                first = false;
                out += quote(k) + ":";
                x.write(out, canonical);
            }
            out += '}';
        }
    }
    S dump(bool canonical = false) const {
        S out;
        write(out, canonical);
        return out;
    }
};
template <class T> List values(const vector<T> &v) { return List(v.begin(), v.end()); }
J span(Span s) { return Obj{{"start", s.a}, {"end", s.b}}; }
struct Reader {
    const S &src;
    size_t p = 0, nodes = 0;
    char at() const { return p < src.size() ? src[p] : '\0'; }
    void gap() {
        while (at() == ' ' || at() == '\n' || at() == '\r' || at() == '\t')
            ++p;
    }
    bool eat(char c) {
        gap();
        if (at() != c)
            return false;
        ++p;
        return true;
    }
    int hex() {
        int x = 0;
        for (int i = 0; i < 4; i++) {
            int d = at();
            ++p;
            d = d >= '0' && d <= '9'   ? d - '0'
                : d >= 'a' && d <= 'f' ? d - 'a' + 10
                : d >= 'A' && d <= 'F' ? d - 'A' + 10
                                       : -1;
            need(d >= 0);
            x = 16 * x + d;
        }
        return x;
    }
    S stringval() {
        need(eat('"'));
        S r;
        while (at() != '"') {
            need((unsigned char)at() >= 32);
            char c = src[p++];
            if (c != '\\') {
                r += c;
                continue;
            }
            c = at();
            ++p;
            if (c == 'u') {
                int a = hex();
                if (a >= 0xd800 && a <= 0xdbff) {
                    need(src.compare(p, 2, "\\u") == 0);
                    p += 2;
                    int b = hex();
                    need(b >= 0xdc00 && b <= 0xdfff);
                    a = 65536 + (a - 0xd800) * 1024 + b - 0xdc00;
                }
                r += scalar(a);
            } else {
                size_t k = S("\"\\/bfnrt").find(c);
                need(k != S::npos);
                r += "\"\\/\b\f\n\r\t"[k];
            }
        }
        ++p;
        return r;
    }
    J value(int depth) {
        need(depth < 64 && ++nodes <= 1500000);
        gap();
        if (at() == '"')
            return stringval();
        if (eat('{')) {
            Obj o;
            if (!eat('}')) {
                do {
                    auto k = stringval();
                    need(eat(':') && !o.contains(k));
                    o.emplace(move(k), value(depth + 1));
                } while (eat(','));
                need(eat('}'));
            }
            return o;
        }
        if (eat('[')) {
            List a;
            if (!eat(']')) {
                do {
                    a.push_back(value(depth + 1));
                } while (eat(','));
                need(eat(']'));
            }
            return a;
        }
        if (src.compare(p, 4, "null") == 0) {
            p += 4;
            return {};
        }
        if (src.compare(p, 4, "true") == 0) {
            p += 4;
            return true;
        }
        if (src.compare(p, 5, "false") == 0) {
            p += 5;
            return false;
        }
        auto b = p;
        if (at() == '-')
            ++p;
        need(isdigit((unsigned char)at()));
        if (at() == '0')
            ++p;
        else
            while (isdigit((unsigned char)at()))
                ++p;
        S n = src.substr(b, p - b);
        return n[0] == '-' ? J(decimal<I>(n)) : J(decimal<U>(n));
    }
    J parse() {
        wide(src);
        auto r = value(0);
        gap();
        need(p == src.size());
        return r;
    }
};
J parse(const S &s) { return Reader{s}.parse(); }
S join(const Strings &x, S sep) {
    S r;
    for (size_t i = 0; i < x.size(); ++i) {
        if (i)
            r += sep;
        r += x[i];
    }
    return r;
}
struct Limits {
    U steps = 1000000, quota = 8000000, depth = 64, output = 65536, fail = 0;
};
struct Stats {
    U steps = 0, attempts = 0, alloc = 0, live = 0, peak = 0, freed = 0, copies = 0;
    Strings events;
    J json() const {
        return Obj{{"steps", steps},
                   {"allocation_attempts", attempts},
                   {"allocations", alloc},
                   {"live_buffers", alloc - freed},
                   {"live_bytes", live},
                   {"peak_bytes", peak},
                   {"freed_buffers", freed},
                   {"explicit_copy_elements", copies},
                   {"resource_events", values(events)}};
    }
};
J diagnostic(const Error &e, const S &input = "") {
    List trace;
    for (auto w : e.trace)
        trace.push_back(span(w));
    Obj d{{"code", e.code},
          {"message", e.detail.empty() ? e.code : e.detail},
          {"span", span(e.where)},
          {"trace", move(trace)}};
    if (e.code.starts_with("E_INPUT_") && e.code != "E_INPUT_KIND")
        d["input"] = Obj{{"file", input.empty() ? J{} : J(input)}, {"line", e.line ? J(e.line) : J{}}};
    return d;
}
} // namespace seed
