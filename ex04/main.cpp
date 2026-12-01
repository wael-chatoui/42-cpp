#include <fstream>
#include <iostream>
#include <string>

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
    char buffer[4096];
    while (input.read(buffer, sizeof(buffer)))
        text.append(buffer, sizeof(buffer));
    text.append(buffer, input.gcount());
    if (input.bad() || !input.eof()) {
        std::cerr << "Cannot read input file" << std::endl;
        return 1;
    }
    const std::string search(argv[2]);
    const std::string replacement(argv[3]);
    std::ofstream output((std::string(argv[1]) + ".replace").c_str(),
        std::ios::binary | std::ios::trunc);
    if (!output) {
        std::cerr << "Cannot open output file" << std::endl;
        return 1;
    }
    std::string::size_type start = 0;
    std::string::size_type found;
    while ((found = text.find(search, start)) != std::string::npos) {
        output.write(text.data() + start, found - start);
        output.write(replacement.data(), replacement.size());
        start = found + search.size();
    }
    output.write(text.data() + start, text.size() - start);
    output.close();
    if (!output) {
        std::cerr << "Cannot write output file" << std::endl;
        return 1;
    }
    return 0;
}
