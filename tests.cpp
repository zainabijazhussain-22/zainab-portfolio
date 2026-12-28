// Build and run:  g++ -std=c++17 -Wall -Wextra -o tests tests.cpp && ./tests
#define CSVCHECK_NO_MAIN
#include "csvcheck.cpp"

int failed = 0, total = 0;

void expect(bool ok, const std::string& name) {
    ++total;
    if (!ok) ++failed;
    std::cout << (ok ? "pass  " : "FAIL  ") << name << "\n";
}

bool only(const std::string& csv, const std::string& kind, int row) {
    const auto issues = check(parseCsv(csv));
    return issues.size() == 1 && issues[0].kind == kind && issues[0].row == row;
}

int main() {
    expect(check(parseCsv("a,b\n1,2\n3,4\n")).empty(), "clean file has no problems");
    expect(only("a,b\n1,2\n,4\n", "missing", 3), "empty cell is reported as missing");
    expect(only("a,b\n1,2\nNA,4\n", "missing", 3), "NA is reported as missing");
    expect(only("a,b\n1,2\n1,2\n", "duplicate", 3), "repeated row is reported");
    expect(only("a,b\n1,2\n3\n", "column count", 3), "short row is reported");
    expect(only("a\n1\n2\n3\nfour\n", "not a number", 5), "word in a numeric column is reported");
    expect(parseCsv("name,city\nAli,\"Lahore, Pakistan\"\n")[1].size() == 2, "comma inside quotes does not split");
    expect(parseCsv("q\n\"say \"\"hi\"\"\"\n")[1][0] == "say \"hi\"", "doubled quotes become one");
    expect(parseCsv("a\n\"two\nlines\"\n").size() == 2, "new line inside quotes stays in the cell");
    expect(check(parseCsv("a,b\r\n1,2\r\n")).empty(), "Windows line endings are accepted");
    expect(!isNumber("-") && !isNumber("1.2.3") && isNumber("-4.5"), "number rules");
    expect(check(parseCsv("")).empty(), "empty text does not crash");
    std::cout << total - failed << " of " << total << " passed\n";
    return failed ? 1 : 0;
}
