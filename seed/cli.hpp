#pragma once
#include "run.hpp"
namespace seed {
S lower_ascii(S s) {
    for (auto &c : s)
        if (c >= 'A' && c <= 'Z')
            c += 32;
    return s;
}
S known(S s, Span where = {}) {
    need(s == "en" || s == "zh-CN", "E_LOCALE_UNKNOWN", where, s);
    return s;
}
void validate_source(const S &src) {
    for (size_t i = 0; i < src.size();) {
        int offset = int(i);
        try {
            nextcp(src, i);
        } catch (Error &e) {
            e.where = {offset, offset + 1};
            throw;
        }
    }
}
S directive(const S &src, Span &tag) {
    istringstream in(nobom(src));
    S s, v;
    int no = 0, where = -1, offset = src.starts_with("\xef\xbb\xbf") ? 3 : 0;
    Span line;
    while (getline(in, s)) {
        if (lower_ascii(trim(s)).starts_with("#!ccl")) {
            line = {offset, offset + int(s.size()) - int(s.ends_with('\r'))};
            need(where == -1, "E_LOCALE_DUPLICATE", line);
            where = no;
            v = s;
        }
        offset += int(s.size()) + 1;
        ++no;
    }
    if (where < 0)
        return "";
    need(where == 0, "E_LOCALE_POSITION", line);
    need(v.starts_with("#!ccl "), "E_LOCALE_DIRECTIVE", line);
    v = trim(v);
    auto at = v.find_first_not_of(' ', 5);
    need(at != S::npos && v.compare(at, 7, "locale=") == 0 && at + 7 < v.size(), "E_LOCALE_DIRECTIVE",
         line);
    tag = {line.a + int(at) + 7, line.a + int(v.size())};
    v = v.substr(at + 7);
    need(v.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-") == S::npos,
         "E_LOCALE_DIRECTIVE", line);
    return known(v, tag);
}
// Small manifest reader: single-line quoted strings and explicit named sections only.
S project(fs::path file, S requested, S &diagnostic_path) {
    fs::path path;
    if (!requested.empty()) {
        path = wide(requested);
        if (fs::is_directory(path))
            path /= "ccl.toml";
    } else {
        error_code ec;
        auto dir = fs::canonical(file, ec).parent_path();
        need(!ec, "E_IO");
        while (!dir.empty()) {
            if (fs::exists(dir / "ccl.toml", ec)) {
                path = dir / "ccl.toml";
                break;
            }
            need(!ec, "E_IO");
            if (fs::exists(dir / ".git", ec))
                break;
            need(!ec, "E_IO");
            auto prev = dir;
            dir = dir.parent_path();
            if (prev == dir)
                break;
        }
        if (path.empty())
            return "";
    }
    S original = exchange(diagnostic_path, utf8(path.wstring()));
    S src = readfile(path, 65536);
    validate_source(src);
    istringstream lines(nobom(src));
    S line, section, locale;
    set<S> seen;
    while (getline(lines, line)) {
        line = trim(line);
        if (line.empty() || line[0] == '#')
            continue;
        if (line[0] == '[') {
            line = trim(line.substr(0, line.find('#')));
            need(line.size() >= 3 && line.back() == ']', "E_MANIFEST_SYNTAX");
            section = trim(line.substr(1, line.size() - 2));
            need(section == "source" || section == "package", "E_MANIFEST_SCHEMA");
            need(seen.insert(section).second, "E_MANIFEST_SYNTAX");
            continue;
        }
        auto eq = line.find('=');
        need(eq != S::npos, "E_MANIFEST_SYNTAX");
        S key = section + "." + trim(line.substr(0, eq)), v = trim(line.substr(eq + 1));
        need(seen.insert(key).second && !v.empty(), "E_MANIFEST_SYNTAX");
        if (key == ".manifest_version") {
            need(trim(v.substr(0, v.find('#'))) == "1", "E_MANIFEST_SCHEMA");
            continue;
        }
        need(key == "source.default_locale" || key == "source.directory" ||
                 key == "package.language_version" || key == "package.name" || key == "package.version",
             "E_MANIFEST_SCHEMA");
        need(v[0] == '"' || v[0] == '\'', "E_MANIFEST_SCHEMA");
        auto end = v.find(v[0], 1);
        need(end != S::npos, "E_MANIFEST_SYNTAX");
        S rest = trim(v.substr(end + 1));
        need(rest.empty() || rest[0] == '#', "E_MANIFEST_SYNTAX");
        v = v.substr(1, end - 1);
        if (key == "source.default_locale")
            locale = known(v);
        if (key == "package.language_version")
            need(v == "0.1", "E_MANIFEST_SCHEMA");
    }
    need(seen.contains(".manifest_version"), "E_MANIFEST_SCHEMA");
    diagnostic_path = move(original);
    return locale;
}
void print_error(const Error &e, S path, S src = "") {
    auto at = min(size_t(e.where.a), src.size());
    size_t row = count(src.begin(), src.begin() + at, '\n') + 1;
    cerr << path << ":" << row << " [" << e.code << "] " << e.detail << "\n";
}
J rebuild() {
    Bootstrap seed;
    auto image = seed.two.at(0);
    // A true edge to block 2, false edge to 1, back edge to 0, then return.
    Words probe = execute(seed.builder, {2, 12291, 0, 2, 4, 0});
    need(probe == Words{9, 3, 4, 3, 2, 0, -1, 0, -1, -1}, "E_LAYOUT");
    auto broken = image;
    for (size_t i = 1; i + 2 < broken.size(); i += 3)
        if (broken[i] == 3 && broken[i + 1] != broken[i + 2]) {
            swap(broken[i + 1], broken[i + 2]);
            break;
        }
    need(broken != image, "E_LAYOUT");
    bool rejected = false;
    auto f = seed.builder.functions.at(0);
    try {
        install(f, broken);
    } catch (Error &e) {
        rejected = e.code == "E_LAYOUT";
    }
    need(rejected, "E_LAYOUT");
    return Obj{{"verified", true},
               {"first_fetch", "symbolic blocks"},
               {"back_edge", values(probe)},
               {"component", "CCL symbolic exits -> linear VM control tape"},
               {"descriptor", values(descriptors(f))},
               {"generation1", values(seed.one.at(0))},
               {"generation2", values(image)},
               {"bad_target_rejected", rejected}};
}
int cli(const Strings &argv) {
    if (argv.size() == 1 && argv[0] == "rebuild") {
        cout << rebuild().dump() << '\n';
        return 0;
    }
    if (argv.size() == 1 && argv[0] == "--help") {
        cout << "ccl check|run|emit-ir|check-ir FILE [--locale en|zh-CN] [--input DATA] [--json] or ccl "
                "rebuild\n";
        return 0;
    }
    const bool machine = find(argv.begin(), argv.end(), "--json") != argv.end();
    S path, src;
    try {
        need(argv.size() >= 2, "E_CLI", {}, "expected check|run|emit-ir|check-ir FILE or rebuild");
        S cmd = argv[0];
        path = argv[1];
        bool ir = cmd == "check-ir", emit = cmd == "emit-ir";
        need(ir || emit || cmd == "run" || cmd == "check", "E_CLI");
        map<S, S> opt;
        set<S> flags{"--json", "--canonical", "--no-project", "--legacy-ir"};
        Limits limits;
        map<S, U *> counts{{"--depth", &limits.depth},
                           {"--steps", &limits.steps},
                           {"--quota-bytes", &limits.quota},
                           {"--output-bytes", &limits.output},
                           {"--fail-allocation", &limits.fail}};
        for (size_t i = 2; i < argv.size(); i++) {
            auto k = argv[i];
            need(!opt.contains(k), "E_CLI");
            if (flags.contains(k)) {
                opt[k] = "1";
                continue;
            }
            need(++i < argv.size(), "E_CLI");
            if (counts.contains(k))
                *counts[k] = decimal<U>(argv[i], "E_CLI");
            else
                need(k == "--locale" || k == "--output" || k == "--input" || k == "--project", "E_CLI", {},
                     k);
            opt[k] = argv[i];
        }
        auto has = [&](S k) { return opt.contains(k); };
        need(!(has("--no-project") && has("--project")) && (!has("--canonical") || emit) &&
                 (!has("--output") || emit) && (!has("--input") || cmd == "run") &&
                 (!has("--legacy-ir") || ir) &&
                 (!ir || (!has("--no-project") && !has("--project") && !has("--locale"))),
             "E_CLI");
        fs::path file = wide(path);
        S ext = lower_ascii(utf8(file.extension().wstring()));
        bool core = ext == ".ccir" || (ir && has("--legacy-ir") && (ext == ".json" || ext == ".log"));
        need(core || ext == ".ccl" || ext == ".cclng", "E_FILETYPE");
        need(core == ir, "E_INPUT_KIND");
        src = readfile(file, ir ? 16777216 : 1048576);
        validate_source(src);
        Program p;
        if (ir) {
            p = decode(parse(nobom(src)));
            verify(p);
        } else {
            Span where;
            auto tag = directive(src, where), locale = has("--locale") ? known(opt.at("--locale")) : "";
            S def = has("--no-project") ? "" : project(file, opt["--project"], path);
            need(tag.empty() || locale.empty() || locale == tag, "E_LOCALE_CONFLICT", where);
            if (locale.empty())
                locale = tag.empty() ? def : tag;
            if (locale.empty() && ext == ".ccl")
                locale = "en";
            need(!locale.empty(), "E_LOCALE_MISSING");
            p = Bootstrap{}.build(src, locale);
        }
        if (emit) {
            auto bytes = encode(p).dump(has("--canonical")) + "\n";
            if (has("--output")) {
                auto dest = fs::path(wide(opt["--output"]));
                need(lower_ascii(utf8(dest.extension().wstring())) == ".ccir", "E_OUTPUT_KIND");
                exclusive(dest, bytes);
                if (machine)
                    cout << J(Obj{{"status", "ok"},
                                  {"output", opt["--output"]},
                                  {"canonical", has("--canonical")}})
                                .dump()
                         << '\n';
                else
                    cout << "IR written: " << opt["--output"] << '\n';
            } else
                cout << bytes;
            return 0;
        }
        if (cmd != "run") {
            if (machine)
                cout << J(Obj{{"status", "ok"}, {"schema", schema}, {"functions", U(p.functions.size())}})
                            .dump()
                     << '\n';
            else
                cout << "OK: " << schema << " (" << p.functions.size() << " functions)\n";
            return 0;
        }
        VM run(p, limits, nullopt, opt["--input"]);
        J fault;
        try {
            run.run();
        } catch (Error &e) {
            fault = diagnostic(e, opt["--input"]);
            if (!machine)
                print_error(e, path, src);
        }
        if (machine)
            cout << J(Obj{{"output", values(run.output)}, {"stats", run.stats.json()}, {"fault", fault}})
                        .dump()
                 << '\n';
        else {
            for (auto &s : run.output)
                cout << s << '\n';
            cerr << "resources: live_buffers=" << run.stats.alloc - run.stats.freed
                 << ", live_bytes=" << run.stats.live << ", explicit_copy_elements=" << run.stats.copies
                 << '\n';
        }
        return fault.is<nullptr_t>() ? 0 : 1;
    } catch (Error &e) {
        if (machine)
            cout << J(Obj{{"status", "error"}, {"file", path}, {"diagnostic", diagnostic(e)}}).dump()
                 << '\n';
        else
            print_error(e, path, src);
        return e.code == "E_CLI" ? 2 : 1;
    }
}
} // namespace seed
