// csvcheck: finds common data-quality problems in a CSV file before analysis.
//
// Build:  g++ -std=c++17 -Wall -Wextra -o csvcheck csvcheck.cpp
// Use:    ./csvcheck samples/messy.csv
// Exit codes: 0 = clean, 1 = problems found, 2 = file could not be read
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

using Row = std::vector<std::string>;

struct Issue {
    int row;  // 1 is the header, so the first data row is 2
    std::string kind, detail;
};

std::string trim(const std::string& s) {
    const char* blanks = " \t\r\n";
    const auto start = s.find_first_not_of(blanks);
    if (start == std::string::npos) return "";
    return s.substr(start, s.find_last_not_of(blanks) - start + 1);
}

// Reads the text one character at a time, because a comma or a new line inside
// quotes belongs to the value and must not split it. "" inside quotes means one ".
std::vector<Row> parseCsv(const std::string& text) {
    std::vector<Row> rows;
    Row row;
    std::string cell;
    bool quoted = false;
    auto endRow = [&] {
        row.push_back(trim(cell));
        cell.clear();
        if (row.size() > 1 || !row[0].empty()) rows.push_back(row);
        row.clear();
    };
    for (size_t i = 0; i < text.size(); ++i) {
        const char c = text[i];
        if (quoted) {
            if (c == '"' && i + 1 < text.size() && text[i + 1] == '"') { cell += '"'; ++i; }
            else if (c == '"') quoted = false;
            else cell += c;
        }
        else if (c == '"') quoted = true;
        else if (c == ',') { row.push_back(trim(cell)); cell.clear(); }
        else if (c == '\n') endRow();
        else cell += c;
    }
    if (!cell.empty() || !row.empty()) endRow();
    return rows;
}

bool isMissing(const std::string& s) {
    return s.empty() || s == "NA" || s == "N/A" || s == "null" || s == "-";
}

// Accepts an optional sign, digits and at most one decimal point.
bool isNumber(const std::string& s) {
    bool digit = false, dot = false;
    for (size_t i = 0; i < s.size(); ++i) {
        if (s[i] >= '0' && s[i] <= '9') digit = true;
        else if (s[i] == '.' && !dot) dot = true;
        else if (i == 0 && (s[i] == '-' || s[i] == '+')) continue;
        else return false;
    }
    return digit;
}

std::vector<Issue> check(const std::vector<Row>& rows) {
    std::vector<Issue> issues;
    if (rows.empty()) return issues;
    const Row& header = rows[0];

    // A column counts as numeric when at least 70% of its filled cells are numbers.
    std::vector<bool> numeric(header.size(), false);
    for (size_t c = 0; c < header.size(); ++c) {
        int filled = 0, numbers = 0;
        for (size_t r = 1; r < rows.size(); ++r) {
            if (rows[r].size() != header.size() || isMissing(rows[r][c])) continue;
            ++filled;
            if (isNumber(rows[r][c])) ++numbers;
        }
        numeric[c] = filled > 0 && numbers * 10 >= filled * 7;
    }

    std::map<Row, int> firstSeen;
    for (size_t r = 1; r < rows.size(); ++r) {
        const int line = static_cast<int>(r) + 1;
        if (rows[r].size() != header.size()) {
            issues.push_back({line, "column count", "expected " + std::to_string(header.size()) +
                              " values, found " + std::to_string(rows[r].size())});
            continue;  // the cells cannot be matched to columns, so stop here for this row
        }
        const auto seen = firstSeen.emplace(rows[r], line);
        if (!seen.second) issues.push_back({line, "duplicate", "same as row " + std::to_string(seen.first->second)});
        for (size_t c = 0; c < header.size(); ++c) {
            if (isMissing(rows[r][c])) issues.push_back({line, "missing", header[c]});
            else if (numeric[c] && !isNumber(rows[r][c]))
                issues.push_back({line, "not a number", header[c] + " = \"" + rows[r][c] + "\""});
        }
    }
    return issues;
}

#ifndef CSVCHECK_NO_MAIN
int main(int argc, char* argv[]) {
    if (argc != 2) {
        std::cerr << "Usage: csvcheck <file.csv>\n";
        return 2;
    }
    std::ifstream file(argv[1]);
    if (!file) {
        std::cerr << "Cannot open " << argv[1] << "\n";
        return 2;
    }
    std::stringstream text;
    text << file.rdbuf();
    const auto rows = parseCsv(text.str());
    if (rows.empty()) {
        std::cerr << "The file is empty\n";
        return 2;
    }
    const auto issues = check(rows);
    std::cout << rows.size() - 1 << " data rows, " << rows[0].size() << " columns, "
              << issues.size() << " problem(s)\n";
    for (const auto& issue : issues)
        std::cout << "row " << issue.row << "  " << issue.kind << ": " << issue.detail << "\n";
    return issues.empty() ? 0 : 1;
}
#endif
