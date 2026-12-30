/* Synthetic tests for the player-facing strings in Episode I's CASINO.res. */
#include "x1_table_forms.h"

#include "engine/zgc_data_table.h"
#include "engine/zgc_text_table.h"
#include "zohar/zfs.h"
#include "zohar/zmod.h"
#include "ztest.h"

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <map>
#include <string>
#include <vector>

namespace {

constexpr size_t kResourceSize = 7488;
constexpr size_t kPrizeStart = 0x8;
constexpr size_t kPrizeStride = 0x7C;
constexpr size_t kPrizeCount = 51;
constexpr size_t kOfferStart = 0x18BC;
constexpr size_t kOfferStride = 0x20;
constexpr size_t kOfferCount = 4;

const char kResourcePath[] = "data\\tanaka\\CASINO.res";
const char kPrizeTable[] = "minigames/casino-prizes.csv";
const char kOfferTable[] = "minigames/casino-offers.csv";

struct Table {
    std::vector<std::string> columns;
    std::vector<std::vector<std::string>> rows;
};

using Tables = std::map<std::string, Table>;

struct Cell {
    std::string table;
    std::string id;
    std::string column;
    std::string value;
};

struct Imported {
    std::map<std::string, std::vector<uint8_t>> files;
    std::vector<std::string> problems;
};

struct TextWrite {
    size_t offset;
    size_t room;
    std::string value;
};

void put32(std::vector<uint8_t> &data, size_t offset, uint32_t value) {
    for (int i = 0; i < 4; i++) {
        data[offset + static_cast<size_t>(i)] = static_cast<uint8_t>(value >> (i * 8));
    }
}

void put_text(std::vector<uint8_t> &data, size_t offset, size_t room, const std::string &value) {
    std::fill(data.begin() + static_cast<std::ptrdiff_t>(offset),
              data.begin() + static_cast<std::ptrdiff_t>(offset + room), 0x7E);
    std::copy(value.begin(), value.end(), data.begin() + static_cast<std::ptrdiff_t>(offset));
    data[offset + value.size()] = 0;
}

std::vector<uint8_t> fixture() {
    std::vector<uint8_t> data(kResourceSize, 0);
    put32(data, 0, 600);
    put32(data, 4, 32);

    for (size_t i = 0; i < kPrizeCount; i++) {
        const size_t base = kPrizeStart + i * kPrizeStride;
        put32(data, base, static_cast<uint32_t>(100 + i));
        put_text(data, base + 4, 40, i == 0 ? "Prize one" : "Prize " + std::to_string(i));
        put_text(data, base + 44, 80, i == 0 ? "Prize description" : "Description " + std::to_string(i));
    }

    for (size_t i = 0; i < kOfferCount; i++) {
        const size_t base = kOfferStart + i * kOfferStride;
        put32(data, base, static_cast<uint32_t>(500 + i));
        put_text(data, base + 4, 28, i == 0 ? "Buy coins" : "Offer " + std::to_string(i));
    }

    return data;
}

bool write_file(const std::string &path, const std::vector<uint8_t> &data) {
    std::error_code error;
    std::filesystem::create_directories(std::filesystem::path(path).parent_path(), error);
    if (error) {
        return false;
    }

    FILE *file = std::fopen(path.c_str(), "wb");
    if (!file) {
        return false;
    }

    const bool ok = std::fwrite(data.data(), 1, data.size(), file) == data.size();
    std::fclose(file);
    return ok;
}

void mount(ZfsSystem *files, const std::vector<uint8_t> &data, const std::string &directory, int priority) {
    const std::string path = directory + "/casino.bin";
    ZTEST_CHECK(write_file(path, data));

    const char *keys[] = {kResourcePath};
    const char *paths[] = {path.c_str()};
    ZTEST_CHECK_EQ(zfs_mount_files(files, keys, paths, 1, priority), Z_OK);
}

int export_tables(ZfsSystem *files, Tables &tables, char *error, size_t error_size) {
    return x1::table_export(
        files,
        [](void *user, const ZGameTable *game_table) {
            Table &table = (*static_cast<Tables *>(user))[game_table->name];
            table.columns.assign(game_table->columns, game_table->columns + game_table->column_count);

            for (int row = 0; row < game_table->row_count; row++) {
                table.rows.emplace_back(game_table->cells + row * game_table->column_count,
                                        game_table->cells + (row + 1) * game_table->column_count);
            }
        },
        &tables, error, error_size);
}

Tables export_all(ZfsSystem *files) {
    Tables tables;
    char error[512] = "";
    ZTEST_CHECK_EQ(export_tables(files, tables, error, sizeof(error)), 2);
    return tables;
}

Imported import_cells(ZfsSystem *files, const std::vector<Cell> &cells) {
    std::vector<ZGameTableCell> input;
    for (const Cell &cell : cells) {
        input.push_back({cell.table.c_str(), cell.id.c_str(), cell.column.c_str(), cell.value.c_str()});
    }

    Imported output;
    char error[512] = "";
    ZTEST_CHECK_EQ(
        x1::table_import(
            files, input.data(), static_cast<int>(input.size()),
            [](void *user, const char *key, const void *bytes, size_t size) {
                const uint8_t *begin = static_cast<const uint8_t *>(bytes);
                static_cast<Imported *>(user)->files[key].assign(begin, begin + size);
            },
            [](void *user, int, const char *message) {
                static_cast<Imported *>(user)->problems.emplace_back(message);
            },
            &output, error, sizeof(error)),
        Z_OK);
    return output;
}

std::vector<Cell> all_cells(const Tables &tables) {
    std::vector<Cell> cells;
    for (const auto &entry : tables) {
        for (const auto &row : entry.second.rows) {
            for (size_t column = 1; column < row.size(); column++) {
                cells.push_back({entry.first, row[0], entry.second.columns[column], row[column]});
            }
        }
    }
    return cells;
}

const std::string *cell(const Tables &tables, const char *table_name, const char *id, const char *column_name) {
    const auto table = tables.find(table_name);
    if (table == tables.end()) {
        return nullptr;
    }

    size_t column = 0;
    while (column < table->second.columns.size() && table->second.columns[column] != column_name) {
        column++;
    }
    if (column == table->second.columns.size()) {
        return nullptr;
    }

    for (const auto &row : table->second.rows) {
        if (row[0] == id && column < row.size()) {
            return &row[column];
        }
    }
    return nullptr;
}

void expect_cell(const Tables &tables, const char *table_name, const char *id, const char *column,
                 const char *expected) {
    const std::string *value = cell(tables, table_name, id, column);
    ZTEST_CHECK(value != nullptr);
    if (value) {
        ZTEST_CHECK_STR(value->c_str(), expected);
    }
}

void test_x1_literal_percent_after_space() {
    const std::string natural = "Rare item acquisition rate increases by 10% a turn.";
    ZTEST_CHECK_STR(zgc::text_conversions(natural, false).c_str(), "");
    ZTEST_CHECK_STR(zgc::text_conversions("10% of the total", false).c_str(), "");
    ZTEST_CHECK_STR(zgc::text_conversions("10% of the total").c_str(), "o");
    ZTEST_CHECK_STR(zgc::text_conversions("%d %s", false).c_str(), "ds");
    ZTEST_CHECK_STR(zgc::text_conversions("% d", false).c_str(), "");
    ZTEST_CHECK_STR(zgc::text_conversions("% d").c_str(), "d");
}

void expect_only_text_writes(const std::vector<uint8_t> &before, const std::vector<uint8_t> &after,
                             const std::vector<TextWrite> &writes) {
    ZTEST_CHECK_EQ(before.size(), after.size());
    if (before.size() != after.size()) {
        return;
    }

    for (const TextWrite &write : writes) {
        ZTEST_CHECK(write.value.size() + 1 <= write.room);
        ZTEST_CHECK(write.offset + write.room <= after.size());
        if (write.offset + write.room > after.size()) {
            return;
        }

        for (size_t i = 0; i < write.value.size(); i++) {
            ZTEST_CHECK_EQ(after[write.offset + i], static_cast<uint8_t>(write.value[i]));
        }
        ZTEST_CHECK_EQ(after[write.offset + write.value.size()], 0);
    }

    for (size_t i = 0; i < before.size(); i++) {
        bool written = false;
        for (const TextWrite &write : writes) {
            written = written || (i >= write.offset && i <= write.offset + write.value.size());
        }
        if (!written) {
            ZTEST_CHECK_EQ(before[i], after[i]);
        }
    }
}

void expect_bad_export(const std::vector<uint8_t> &data, const std::string &directory, const char *message) {
    ZfsSystem *files = zfs_create(1);
    ZTEST_CHECK(files != nullptr);
    if (!files) {
        return;
    }

    zfs_set_disc(files, ZFS_DISC_ALL);
    mount(files, data, directory, 0);

    Tables tables;
    char error[512] = "";
    ZTEST_CHECK_EQ(export_tables(files, tables, error, sizeof(error)), Z_ERROR_FORMAT);
    ZTEST_CHECK(std::strstr(error, message) != nullptr);
    zfs_destroy(files);
}

} // namespace

int main(int argc, char **argv) {
    const std::string output = argc > 1 ? argv[1] : ".";
    test_x1_literal_percent_after_space();
    const std::vector<uint8_t> original = fixture();

    ZfsSystem *files = zfs_create(1);
    ZTEST_CHECK(files != nullptr);
    if (!files) {
        return 1;
    }

    zfs_set_disc(files, ZFS_DISC_ALL);
    mount(files, original, output + "/seed", 0);

    const Tables tables = export_all(files);
    ZTEST_CHECK_EQ(tables.size(), 2u);
    ZTEST_CHECK_EQ(tables.at(kPrizeTable).columns.size(), 3u);
    ZTEST_CHECK_EQ(tables.at(kOfferTable).columns.size(), 2u);
    ZTEST_CHECK_EQ(tables.at(kPrizeTable).rows.size(), kPrizeCount);
    ZTEST_CHECK_EQ(tables.at(kOfferTable).rows.size(), kOfferCount);
    expect_cell(tables, kPrizeTable, "prize:0", "name", "Prize one");
    expect_cell(tables, kPrizeTable, "prize:50", "description", "Description 50");
    expect_cell(tables, kOfferTable, "offer:0", "description", "Buy coins");
    expect_cell(tables, kOfferTable, "offer:3", "description", "Offer 3");

    const Imported unchanged = import_cells(files, all_cells(tables));
    ZTEST_CHECK(unchanged.files.empty());
    ZTEST_CHECK(unchanged.problems.empty());

    const std::vector<Cell> edits = {
        {kPrizeTable, "prize:0", "name", "Prize update"},
        {kPrizeTable, "prize:0", "description", "Updated prize details"},
        {kPrizeTable, "prize:50", "name", "Final Prize"},
        {kPrizeTable, "prize:50", "description", "Final prize information"},
        {kOfferTable, "offer:0", "description", "Buy extra coins"},
        {kOfferTable, "offer:3", "description", "Purchase one thousand coins"},
    };
    const Imported changed = import_cells(files, edits);
    ZTEST_CHECK(changed.problems.empty());
    ZTEST_CHECK_EQ(changed.files.size(), 1u);

    const auto changed_file = changed.files.find(kResourcePath);
    ZTEST_CHECK(changed_file != changed.files.end());
    if (changed_file != changed.files.end()) {
        const size_t prize0 = kPrizeStart;
        const size_t prize50 = kPrizeStart + 50 * kPrizeStride;
        const size_t offer0 = kOfferStart;
        const size_t offer3 = kOfferStart + 3 * kOfferStride;

        expect_only_text_writes(original, changed_file->second, {
            {prize0 + 4, 40, "Prize update"},
            {prize0 + 44, 80, "Updated prize details"},
            {prize50 + 4, 40, "Final Prize"},
            {prize50 + 44, 80, "Final prize information"},
            {offer0 + 4, 28, "Buy extra coins"},
            {offer3 + 4, 28, "Purchase one thousand coins"},
        });

        mount(files, changed_file->second, output + "/edited", 10);
        const Tables round_trip = export_all(files);
        expect_cell(round_trip, kPrizeTable, "prize:0", "name", "Prize update");
        expect_cell(round_trip, kPrizeTable, "prize:0", "description", "Updated prize details");
        expect_cell(round_trip, kPrizeTable, "prize:50", "name", "Final Prize");
        expect_cell(round_trip, kPrizeTable, "prize:50", "description", "Final prize information");
        expect_cell(round_trip, kOfferTable, "offer:0", "description", "Buy extra coins");
        expect_cell(round_trip, kOfferTable, "offer:3", "description", "Purchase one thousand coins");
        expect_cell(round_trip, kPrizeTable, "prize:1", "name", "Prize 1");
        expect_cell(round_trip, kOfferTable, "offer:1", "description", "Offer 1");
    }

    const Imported oversized = import_cells(files, {
        {kPrizeTable, "prize:0", "name", std::string(40, 'X')},
        {kOfferTable, "offer:0", "description", std::string(28, 'Y')},
    });
    ZTEST_CHECK(oversized.files.empty());
    ZTEST_CHECK_EQ(oversized.problems.size(), 2u);

    const Imported invalid = import_cells(files, {
        {kPrizeTable, "prize:51", "name", "No such prize"},
        {kPrizeTable, "prize:00", "name", "Non-canonical ID"},
        {kOfferTable, "offer:4", "description", "No such offer"},
        {kOfferTable, "offer:0", "name", "No such column"},
    });
    ZTEST_CHECK(invalid.files.empty());
    ZTEST_CHECK_EQ(invalid.problems.size(), 4u);

    std::vector<uint8_t> short_file = original;
    short_file.pop_back();
    expect_bad_export(short_file, output + "/short", "7488");

    std::vector<uint8_t> long_file = original;
    long_file.push_back(0);
    expect_bad_export(long_file, output + "/long", "7488");

    std::vector<uint8_t> unterminated = original;
    std::fill(unterminated.begin() + static_cast<std::ptrdiff_t>(kPrizeStart + 4),
              unterminated.begin() + static_cast<std::ptrdiff_t>(kPrizeStart + 44), 'X');
    expect_bad_export(unterminated, output + "/unterminated", "unterminated");

    ZfsSystem *short_files = zfs_create(1);
    ZTEST_CHECK(short_files != nullptr);
    if (short_files) {
        zfs_set_disc(short_files, ZFS_DISC_ALL);
        mount(short_files, short_file, output + "/short-import", 0);

        const Imported refused = import_cells(short_files, {
            {kPrizeTable, "prize:0", "name", "Should be refused"},
        });
        ZTEST_CHECK(refused.files.empty());
        ZTEST_CHECK_EQ(refused.problems.size(), 1u);
        zfs_destroy(short_files);
    }

    zfs_destroy(files);
    std::puts("X1 Casino fixed text tables: OK");
    return 0;
}
