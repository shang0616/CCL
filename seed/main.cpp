#include "cli.hpp"
#include "session.hpp"
int wmain(int argc, wchar_t **argv) {
    using namespace seed;
    _setmode(_fileno(stdin), _O_BINARY);
    _setmode(_fileno(stdout), _O_BINARY);
    auto input = GetConsoleCP(), output = GetConsoleOutputCP();
    if (input)
        SetConsoleCP(CP_UTF8);
    if (output)
        SetConsoleOutputCP(CP_UTF8);
    int status = 1;
    try {
        Strings args;
        for (int i = 1; i < argc; i++)
            args.push_back(utf8(argv[i]));
        auto name = lower_ascii(utf8(fs::path(argv[0]).stem().wstring()));
        status = name == "chuzhi" ? session(args) : cli(args);
    } catch (const Error &e) {
        print_error(e, "seed");
    } catch (const std::exception &e) {
        std::cerr << "[E_HOST] " << e.what() << '\n';
    }
    std::cout.flush();
    std::cerr.flush();
    if (input)
        SetConsoleCP(input);
    if (output)
        SetConsoleOutputCP(output);
    return status;
}
