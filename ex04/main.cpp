#include <cerrno>
#include <fstream>
#include <iostream>
#include <string>

static bool readText(std::istream &input, std::string &text) {
    char buffer[4096];
    while (true) {
        // On macOS a directory read may set EOF while reporting an OS error.
        errno = 0;
        input.read(buffer, sizeof(buffer));
        const int readError = errno;
        text.append(buffer, input.gcount());
        if (!input)
            return input.eof() && !input.bad() && readError == 0;
    }
}

static void writeReplaced(std::ostream &output, const std::string &text,
                          const std::string &search, const std::string &replacement) {
    std::string::size_type start = 0;
    std::string::size_type found;
    while ((found = text.find(search, start)) != std::string::npos) {
        output.write(text.data() + start, found - start);
        output.write(replacement.data(), replacement.size());
        start = found + search.size();
    }
    output.write(text.data() + start, text.size() - start);
}

int main(int argc, char **argv) {
    if (argc != 4 || !argv[2][0]) {
        std::cerr << "Usage: ./replace filename nonempty_s1 s2" << std::endl;
        return 1;
    }
    std::ifstream input(argv[1], std::ios::binary);
    if (!input) {
        std::cerr << "Cannot open input file" << std::endl;
        return 1;
    }
    std::string text;
    if (!readText(input, text)) {
        std::cerr << "Cannot read input file" << std::endl;
        return 1;
    }
    std::ofstream output((std::string(argv[1]) + ".replace").c_str(),
        std::ios::binary | std::ios::trunc);
    if (!output) {
        std::cerr << "Cannot open output file" << std::endl;
        return 1;
    }
    writeReplaced(output, text, argv[2], argv[3]);
    output.close();
    if (!output) {
        std::cerr << "Cannot write output file" << std::endl;
        return 1;
    }
    return 0;
}
