#pragma once
#include "run.hpp"
namespace seed {
struct Journal {
    fs::path file;
    Handle guard;
    optional<S> prior;
    optional<S> read() const {
        if (file.empty())
            return nullopt;
        DWORD a = GetFileAttributesW(file.c_str());
        if (a == INVALID_FILE_ATTRIBUTES) {
            need(GetLastError() == ERROR_FILE_NOT_FOUND, "E_IO");
            return nullopt;
        }
        need(!(a & (FILE_ATTRIBUTE_REPARSE_POINT | FILE_ATTRIBUTE_DIRECTORY)), "E_STATE");
        auto bytes = readfile(file, 131072, "E_IO", "E_STATE_SIZE");
        need(!bytes.empty(), "E_STATE");
        return bytes;
    }
    explicit Journal(const S &name) {
        if (name.empty())
            return;
        file = fs::absolute(wide(name));
        guard.h = CreateFileW((file.wstring() + L".lock").c_str(), GENERIC_READ | GENERIC_WRITE, 0, nullptr,
                              OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
        need(guard.h != INVALID_HANDLE_VALUE, "E_LOCK");
        prior = read();
    }
    void current() const {
        if (!file.empty())
            need(read() == prior, "E_STALE");
    }
    void publish(const S &data) {
        if (!file.empty()) {
            need(!data.empty() && data.size() <= 131072, "E_STATE_SIZE");
            auto tmp = file.wstring() + L"." + to_wstring(GetCurrentProcessId()) + L".new";
            exclusive(tmp, data);
            current();
            need(MoveFileExW(tmp.c_str(), file.c_str(),
                             MOVEFILE_WRITE_THROUGH | (prior ? MOVEFILE_REPLACE_EXISTING : 0)),
                 "E_PUBLISH");
        }
        prior = data;
    }
};
S linked(const S &lib, S boundary, S app) {
    auto p = lib.find(boundary);
    need(p != S::npos && lib.find(boundary, p + 1) == S::npos, "E_LIBRARY");
    return lib.substr(0, p) + "\n" + app;
}
template <class Respond> void lines(Respond turn) {
    S line;
    for (;;) {
        int ch = cin.get();
        if (ch == EOF && line.empty())
            break;
        if (ch != EOF && ch != '\n') {
            need(line.size() < 4096, "E_LINE_LIMIT");
            line += char(ch);
            continue;
        }
        need(ch == EOF || line.size() < 4096, "E_LINE_LIMIT");
        if (line.ends_with('\r'))
            line.pop_back();
        wide(line);
        if (line == "退出")
            break;
        S response = turn(line);
        cout << response << '\n' << flush;
        need(bool(cout), "E_OUTPUT");
        line.clear();
        if (ch == EOF)
            break;
    }
}
void relay(const Bootstrap &seed, Journal &store, S start) {
    need((start == "-") == store.prior.has_value(), "E_CHECKPOINT", {},
         "--relay - resumes an existing state");
    auto input = store.prior ? *store.prior : readfile(wide(start), 131072);
    auto program = seed.build(bundle::relay);
    VM vm(program, {1500000}, input);
    vm.run();
    need(!vm.output.empty() && vm.output[0] == "312", "E_CHECKPOINT");
    auto data = join(vm.output, "\n") + "\n";
    store.publish(data);
    cout << data;
}
void live(const Bootstrap &seed, Journal &store, bool observe) {
    auto program = seed.build(linked(bundle::relay, "\nfn advance(", bundle::live));
    Words state;
    if (store.prior) {
        auto raw = parse(*store.prior);
        for (auto &v : raw.list())
            state.push_back(v.num());
        need(!state.empty() && state.size() <= 3524, "E_STATE");
    }
    auto step = [&](const S &line) -> S {
        store.current();
        Words input{I(state.size())};
        input.insert(input.end(), state.begin(), state.end());
        input.push_back(observe);
        istringstream stream(line);
        S word;
        while (stream >> word) {
            if (word.starts_with('+') && word.size() > 1 && isdigit((unsigned char)word[1]))
                word.erase(0, 1);
            input.push_back(decimal<I>(word, "E_PACKET"));
        }
        auto out = execute(program, input);
        need(out.size() >= 10 && ((out[1] == 1) == (out.size() > 10)), "E_STATE");
        if (out.size() > 10) {
            state.assign(out.begin() + 10, out.end());
            store.publish(J(values(state)).dump());
        }
        Strings response;
        for (int j = 0; j < 10; j++)
            response.push_back(to_string(out[j]));
        return join(response, " ");
    };
    step("");
    lines(step);
}
const S help =
    "初知 · 本地指认实验台\n原文 X甲X|X乙X   →   把青羽 X 改为 Y   →   第2个\n记住 第2个 / 记住 右边最外 / "
    "更正 左边最近 / 撤回 #1 / 恢复 #1\n说话人 小林 / 约定版本 2 / 历史 / 查看 / 取消 / 帮助 / "
    "退出\n只有逐字确认才会改变内存副本。仅指定 --state 文件时保存明确登记的约定。";
const Strings meanings = {"左边最近", "左边第二个", "左边最外", "右边最近", "右边第二个", "右边最外"};
bool isword(const S &s) {
    auto w = scalars(s);
    return !w.empty() && w.size() <= 16 && all_of(w.begin(), w.end(), [](I c) {
        return (c < 128 && isalnum(int(c))) || c == 183 || (c >= 19968 && c <= 40959);
    });
}
bool prefix(S &s, const S &p) {
    if (!s.starts_with(p))
        return false;
    s.erase(0, p.size());
    return true;
}
bool suffix(S &s, const S &t) {
    if (!s.ends_with(t))
        return false;
    s.resize(s.size() - t.size());
    return true;
}
int ordinal(S s) {
    return s.empty() || s.size() > 3 || s[0] == '0' || s.find_first_not_of("0123456789") != S::npos
               ? 0
               : stoi(s);
}
Words intention(S s) {
    for (auto [prefixText, op] : vector<pair<S, I>>{{"撤回", 4}, {"恢复", 5}}) {
        if (prefix(s, prefixText)) {
            s = trim(s);
            prefix(s, "#");
            int n = ordinal(s);
            if (!n)
                return {};
            return {op, 0, n};
        }
    }
    I mode = prefix(s, "记住") ? 2 : prefix(s, "更正") ? 3 : 1;
    if (mode == 1)
        prefix(s, "本次");
    s = trim(s);
    for (size_t i = 0; i < meanings.size(); i++)
        if (s == meanings[i])
            return {mode, 1, I(i)};
    prefix(s, "第");
    suffix(s, "X");
    if (!suffix(s, "个"))
        return {};
    int n = ordinal(s);
    Strings zh = {"一", "二", "三", "四", "五", "六", "七", "八", "九", "十"};
    for (int i = 0; i < 10; ++i)
        if (s == zh[i])
            n = i + 1;
    if (!n)
        return {};
    return {mode, 0, n - 1};
}
S subject(S s) {
    if (!prefix(s, "把") || !suffix(s, "Y"))
        return "";
    auto trailing = [&] {
        while (s.ends_with(' '))
            s.pop_back();
    };
    trailing();
    if (!suffix(s, "改为") && !suffix(s, "改成"))
        return "";
    trailing();
    if (!suffix(s, "X"))
        return "";
    trailing();
    return isword(s) ? s : "";
}
U checksum(const List &rows) {
    uint32_t x = 0;
    for (unsigned char c : J(rows).dump())
        x = 257 * x + c + 1;
    return x;
}
S approval() {
    unsigned char buf[8];
    need(BCryptGenRandom(nullptr, buf, sizeof(buf), BCRYPT_USE_SYSTEM_PREFERRED_RNG) == 0, "E_TOKEN");
    S s;
    const char *hex = "0123456789abcdef";
    for (auto c : buf) {
        s += hex[c / 16];
        s += hex[c % 16];
    }
    return s;
}
struct Desk {
    Journal &store;
    Program program;
    List rows;
    S speaker = "访客", alias, doc, token, preview;
    I version = 1, index = -1;
    Desk(Journal &s, const Bootstrap &seed)
        : store(s), program(seed.build(linked(bundle::sense, "\nfn main():", bundle::desk))) {
        if (store.prior) {
            auto profile = parse(*store.prior);
            profile.fields({"version", "records", "check"});
            rows = profile["records"].list();
            need(profile["version"].num() == 1 && !rows.empty() && rows.size() <= 256 &&
                     profile["check"].bits() == checksum(rows),
                 "E_PROFILE");
        }
        review({0, 0, 0});
    }
    Words review(Words request) {
        map<S, I> names;
        auto key = [&](S s) {
            auto [it, ok] = names.emplace(s, I(names.size()) + 1);
            return it->second;
        };
        I l = 0, r = 0;
        bool left = true;
        for (I c : scalars(doc)) {
            if (c == 124 || c == 0x67f3)
                left = false;
            if (c == 88)
                (left ? l : r)++;
        }
        Words frame{5, key(speaker), key(alias), version, l, r, I(rows.size())};
        for (auto &row : rows) {
            auto &v = row.list();
            need(v.size() == 7 && isword(v[1].str()) && isword(v[2].str()), "E_PROFILE");
            frame.insert(frame.end(), {v[0].num(), key(v[1].str()), key(v[2].str()), v[3].num(), v[4].num(),
                                       v[5].num(), v[6].num()});
        }
        frame.insert(frame.end(), request.begin(), request.end());
        auto result = execute(program, frame);
        need((result.size() == 1 && result[0] >= 1 && result[0] <= 4) ||
                 (result.size() >= 4 && result[0] == 0),
             "E_PROFILE");
        return result;
    }
    S edit(I nth) {
        auto body = scalars(doc);
        Words frame{6, nth};
        frame.insert(frame.end(), body.begin(), body.end());
        auto result = execute(program, frame);
        need(result.size() == body.size() + 1, "E_EDIT");
        S text;
        bool applied = false;
        for (size_t j = 0; j < body.size(); ++j) {
            if (body[j] == 'X' && nth-- == 0) {
                need(I(j) == result[0], "E_EDIT");
                body[j] = 'Y';
                applied = true;
            }
            need(body[j] == result[j + 1], "E_EDIT");
            text += scalar(body[j]);
        }
        need(applied, "E_EDIT");
        return text;
    }
    S propose(Words request, bool history = false) {
        auto out = review(request);
        if (out[0] != 0)
            return Strings{"", "没有这个位置。", "此用法超出六种解释，保留原约定。",
                           "当前范围没有这条依据。", "已达记录上限，保留原约定。"}
                .at(out[0]);
        size_t end = 2 + 7 * out[1], n = out.at(end);
        I choice = out.at(end + 1 + n);
        S msg;
        Strings basis, senses;
        set<I> active;
        for (size_t j = 0; j < n; ++j) {
            auto r = out.at(end + 1 + j);
            basis.push_back(to_string(r));
            active.insert(r);
        }
        if (end > 2) {
            List next = rows;
            for (size_t k = 2; k < end; k += 7) {
                need(out[k + 1] == 1 && out[k + 2] == (speaker == alias ? 1 : 2) && out[k + 3] == version,
                     "E_SCOPE");
                next.emplace_back(
                    List{out[k], speaker, alias, version, out[k + 4], out[k + 5], out[k + 6]});
            }
            need(next.size() <= 256, "E_PROFILE");
            // Preserve the existing versioned JSON field order and checksum.
            store.publish("{\"version\":1,\"records\":" + J(next).dump() +
                          ",\"check\":" + to_string(checksum(next)) + "}");
            rows = move(next);
            msg = "已登记 #" + to_string(rows.size()) + "。";
        }
        if (history) {
            Strings notes;
            for (size_t j = 0; j < rows.size(); j++) {
                auto &v = rows[j].list();
                if (v[0].num() >= 2 || v[1].str() != speaker || v[2].str() != alias ||
                    v[3].num() != version)
                    continue;
                S meaning = v[0].num() == 1 ? meanings.at(v[6].num())
                                            : "左" + to_string(v[4].num()) + "右" + to_string(v[5].num()) +
                                                  "时第" + to_string(v[6].num() + 1) + "个";
                notes.push_back("#" + to_string(j + 1) + " " + meaning +
                                (active.contains(I(j) + 1) ? " 有效" : " 已撤回"));
            }
            return notes.empty() ? "当前没有记录。" : join(notes, "\n");
        }
        if (!basis.empty())
            msg += "依据 [" + join(basis, ", ") + "]。";
        for (size_t k = end + 2 + n; k < out.size(); k += 2)
            senses.push_back(meanings.at(out[k]));
        auto detail = join(senses, "、");
        if (choice == -1)
            return msg + "仍有歧义。" + detail + "。请指明从左第几个 X，或明确约定。";
        if (choice == -2)
            return msg + "依据冲突，请查看历史或更正。";
        if (choice == -3)
            return msg + "没有对应位置。";
        preview = edit(choice);
        index = choice;
        token = approval();
        return msg + (detail.empty() ? "仅按本次指认" : detail) + "。从左第 " + to_string(choice + 1) +
               " 个 X。\n预览  " + preview + "\n同意请输入「确认 " + token + "」，也可取消。";
    }
    S respond(S s) {
        store.current();
        S old = exchange(token, "");
        auto cps = scalars(s);
        if (cps.size() > 400 || any_of(cps.begin(), cps.end(), [](I c) {
                return c < 32 || (c >= 127 && c < 160) || (c >= 0x200b && c <= 0x200f) ||
                       (c >= 0x202a && c <= 0x202e) || (c >= 0x2060 && c <= 0x206f) || c == 0xfeff;
            })) {
            alias.clear();
            return "请使用单行短文本。";
        }
        if (!trim(s).starts_with("原文") && !trim(s).starts_with("确认")) {
            s = trim(s);
            while (suffix(s, "。")) {
            }
            s = trim(s);
        }
        if (s == "查看") {
            token = old;
            return speaker + "，约定版本 " + to_string(version) + "，原文  " + doc;
        }
        if (s == "帮助")
            return help;
        if (s == "取消" || s == "无对应位置" || s == "没有对应位置") {
            alias.clear();
            return "已取消。";
        }
        if (s.starts_with("确认")) {
            if (old.empty() || s != "确认 " + old)
                return "确认码不匹配或已失效。";
            S actual = edit(index);
            need(actual == preview, "E_EDIT");
            alias.clear();
            doc = actual;
            return "已修改内存副本  " + doc;
        }
        if (prefix(s, "原文 ")) {
            alias.clear();
            auto data = scalars(s);
            int countX = count(data.begin(), data.end(), 88);
            if (data.size() > 240 ||
                count(data.begin(), data.end(), 124) + count(data.begin(), data.end(), 0x67f3) != 1 ||
                countX < 1 || countX > 96)
                return "需要一个 | 或柳，1 到 96 个 X，最长 240 字。";
            doc = s;
            return "已载入内存副本。";
        }
        if (s.starts_with("说话人 ") && isword(s.substr(10))) {
            speaker = s.substr(10);
            alias.clear();
            return "当前说话人 " + speaker;
        }
        if (s.starts_with("约定版本 ") && ordinal(s.substr(13))) {
            version = ordinal(s.substr(13));
            alias.clear();
            return "约定版本 " + to_string(version);
        }
        if (doc.empty())
            return "请先载入原文。";
        auto target = subject(s);
        if (!target.empty()) {
            alias = target;
            return propose({0, 0, 0});
        }
        if (!alias.empty()) {
            if (s == "历史") {
                token = old;
                return propose({0, 0, 0}, true);
            }
            auto req = intention(s);
            if (!req.empty())
                return propose(move(req));
        }
        alias.clear();
        return "请重新提出目标，例如“把青羽 X 改为 Y”。";
    }
};
int session(const Strings &args) {
    S path, start;
    bool machine = false, observe = false, demo = false;
    set<S> seen;
    for (size_t j = 0; j < args.size(); j++) {
        auto a = args[j];
        need(seen.insert(a).second, "E_CLI");
        if (a == "--help") {
            cout << "chuzhi [--state FILE] [--live [--observe] | --relay INPUT_OR_DASH] | --demo\n"
                 << help << "\n";
            return 0;
        }
        if (a == "--live")
            machine = true;
        else if (a == "--observe")
            observe = true;
        else if (a == "--demo")
            demo = true;
        else {
            need((a == "--state" || a == "--relay") && ++j < args.size() && !args[j].empty(), "E_CLI");
            (a == "--state" ? path : start) = args[j];
        }
    }
    need(!(demo && (machine || !path.empty() || !start.empty())) && (!observe || machine) &&
             !(machine && !start.empty()),
         "E_CLI");
    Bootstrap seed;
    Journal store(path);
    if (!start.empty())
        relay(seed, store, start);
    else if (machine)
        live(seed, store, observe);
    else {
        Desk desk(store, seed);
        if (demo) {
            for (S s : Strings{"原文 |XX", "把青羽 X 改为 Y", "记住 第2个", "原文 |XXX", "把青羽 X 改为 Y",
                               "记住 右边最外", "原文 |XXXX", "把青羽 X 改为 Y", "查看", "取消"})
                cout << "› " << s << '\n' << desk.respond(s) << '\n';
        } else {
            cout << help << '\n' << flush;
            lines([&](S text) { return desk.respond(text); });
        }
    }
    return 0;
}
} // namespace seed
