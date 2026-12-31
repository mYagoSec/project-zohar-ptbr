/* The packed file coder, the resumable pack writer and a whole conversion of a synthetic disc. */
#include "synthetic_iso.h"
#include "conversion.h"
#include "engine/zgc_arx.h"
#include "x1_convert.h"
#include "zohar/zfs.h"
#include "ztest.h"

#include <filesystem>
#include <fstream>
#include <string>
#include <vector>

static void write_file(const std::filesystem::path &path, const std::vector<uint8_t> &data) {
    std::ofstream out(path, std::ios::binary);
    out.write(reinterpret_cast<const char *>(data.data()), static_cast<std::streamsize>(data.size()));
}

static void dir_record(std::vector<uint8_t> &d, int up, const char *name) {
    d.push_back(static_cast<uint8_t>(0x80 | (2 + std::strlen(name))));
    d.push_back(static_cast<uint8_t>(up));
    d.insert(d.end(), name, name + std::strlen(name));
}
static void file_record(std::vector<uint8_t> &d, const char *name, uint32_t sector, uint32_t stored, int unpacked) {
    d.push_back(static_cast<uint8_t>((unpacked >= 0 ? 0x40 : 0) | (1 + std::strlen(name))));
    d.insert(d.end(), name, name + std::strlen(name));
    for (int i = 0; i < 3; i++)
        d.push_back(static_cast<uint8_t>(sector >> (8 * i)));
    for (int i = 0; i < 4; i++)
        d.push_back(static_cast<uint8_t>(stored >> (8 * i)));
    if (unpacked >= 0)
        for (int i = 0; i < 3; i++)
            d.push_back(static_cast<uint8_t>(unpacked >> (8 * i)));
}

/* Model-like data: many repeated words, some unique ones. */
static std::vector<uint8_t> wordy(size_t words, uint32_t seed) {
    std::vector<uint8_t> data(words * 4);
    uint32_t x = seed;
    for (size_t i = 0; i < words; i++) {
        x = x * 1664525u + 1013904223u;
        uint32_t pick = (x >> 16) % 48; /* 40 frequent values of varying frequency, the rest unique */
        uint32_t value = pick < 40 ? 0x3F800000u + (pick * pick % 37) * 0x1000u : x;
        std::memcpy(&data[i * 4], &value, 4);
    }
    return data;
}

struct Group {
    std::vector<uint8_t> directory, data;
    uint32_t next_sector = 1;
    void add(const char *name, const std::vector<uint8_t> &stored, int unpacked) {
        file_record(directory, name, next_sector, static_cast<uint32_t>(stored.size()), unpacked);
        size_t at = data.size();
        data.resize(at + (stored.size() + 2047) / 2048 * 2048, 0);
        std::memcpy(&data[at], stored.data(), stored.size());
        next_sector += static_cast<uint32_t>((stored.size() + 2047) / 2048);
    }
    void write(const std::filesystem::path &dir, int group) {
        directory.push_back(0);
        directory.resize(2048, 0);
        write_file(dir / ("ARCHIVE." + std::to_string(group) + "0"), directory);
        write_file(dir / ("ARCHIVE." + std::to_string(group) + "1"), data);
    }
    Group() { directory.push_back(1); }
};

int main(int argc, char **argv) {
    std::filesystem::path dir = std::filesystem::path(argc > 1 ? argv[1] : ".") / "test_x1_convert_work";
    std::filesystem::remove_all(dir);
    std::filesystem::create_directories(dir / "disc");
    std::filesystem::create_directories(dir / "out");

    /* ---- The packed file coder ---- */
    for (size_t words : {1u, 2u, 31u, 1000u, 50000u}) {
        std::vector<uint8_t> plain = wordy(words, static_cast<uint32_t>(words)), expanded;
        std::vector<uint8_t> packed = zgc::arx_pack(plain.data(), plain.size());
        ZTEST_CHECK(zgc::arx_is_packed(packed.data(), packed.size()));
        ZTEST_CHECK(zgc::arx_header_matches_game(packed.data(), packed.size()));
        ZTEST_CHECK_EQ(zgc::arx_expanded_size(packed.data()), plain.size());
        ZTEST_CHECK_EQ(zgc::arx_packed_size(packed.data()), packed.size());
        ZTEST_CHECK(zgc::arx_expand(packed.data(), packed.size(), expanded));
        ZTEST_CHECK(expanded == plain);
        /* A size that is not a multiple of four, as some volumes on the disc have. */
        plain.resize(plain.size() - 2);
        packed = zgc::arx_pack(plain.data(), plain.size());
        ZTEST_CHECK_EQ(zgc::arx_expanded_size(packed.data()), plain.size());
        ZTEST_CHECK_EQ(zgc::arx_packed_size(packed.data()), packed.size());
        ZTEST_CHECK(zgc::arx_expand(packed.data(), packed.size(), expanded));
        ZTEST_CHECK(expanded == plain);
        if (words == 50000)
            ZTEST_CHECK(packed.size() < plain.size() / 2); /* frequent words cost a few bits */
    }
    {
        std::vector<uint8_t> packed_input = wordy(32, 0xA17u);
        std::vector<uint8_t> packed = zgc::arx_pack(packed_input.data(), packed_input.size());
        ZTEST_CHECK(zgc::arx_header_matches_game(packed.data(), packed.size()));
        /* The runtime's exact gate includes the fourth word, not just the ARX signature. */
        packed[12] = 1;
        ZTEST_CHECK(!zgc::arx_header_matches_game(packed.data(), packed.size()));
        ZTEST_CHECK(!zgc::arx_is_packed(packed.data(), packed.size()));
    }

    {
        /* A stream cut short, as on a disc rebuilt by other tools: refused, unless the caller lets
         * it read zero words past the end, which a trailing run of zero words then decodes to. */
        std::vector<uint8_t> plain = wordy(1000, 7), expanded;
        plain.resize(plain.size() + 64, 0);
        std::vector<uint8_t> packed = zgc::arx_pack(plain.data(), plain.size());
        std::vector<uint8_t> cut(packed.begin(), packed.end() - 4);
        size_t past_end = 99;
        zgc::ArxError failure = zgc::ArxError::InvalidHeader;
        ZTEST_CHECK(zgc::arx_expand(packed.data(), packed.size(), expanded, &past_end, &failure) &&
                    failure == zgc::ArxError::None && past_end == 0);
        ZTEST_CHECK(!zgc::arx_expand(cut.data(), cut.size(), expanded, nullptr, &failure) &&
                    failure == zgc::ArxError::TruncatedStream);
        ZTEST_CHECK(zgc::arx_expand(cut.data(), cut.size(), expanded, &past_end, &failure) &&
                    failure == zgc::ArxError::None);
        ZTEST_CHECK(past_end >= 1 && expanded.size() == plain.size());
        /* More than a sector short. */
        std::vector<uint8_t> large = wordy(20000, 8);
        packed = zgc::arx_pack(large.data(), large.size());
        std::vector<uint8_t> far(packed.begin(), packed.begin() + 34 * 4 + 8);
        ZTEST_CHECK(packed.size() > far.size() + 4096);
        ZTEST_CHECK(!zgc::arx_expand(far.data(), far.size(), expanded, &past_end, &failure));
        ZTEST_CHECK(failure == zgc::ArxError::TruncatedStream);
    }
    {
        /* A hand-built stream: table entry 0 (code 1 0 0), a literal, table entry 29 (code 1 1 1 1 0 1111). */
        std::vector<uint8_t> packed(34 * 4 + 8, 0);
        auto put = [&](size_t word, uint32_t v) { std::memcpy(&packed[word * 4], &v, 4); };
        put(0, 0x00585241);
        put(1, 12);
        put(2, static_cast<uint32_t>(packed.size()));
        for (uint32_t i = 0; i < 30; i++)
            put(4 + i, 0x1000 + i);
        /* bits: 100 0 111101111 -> 1000 1111 0111 1000 ... */
        put(34, 0x8F780000u);
        put(35, 0xCAFEF00Du);
        std::vector<uint8_t> expanded;
        ZTEST_CHECK(zgc::arx_expand(packed.data(), packed.size(), expanded));
        uint32_t words[3] = {};
        if (expanded.size() == 12)
            std::memcpy(words, expanded.data(), 12);
        ZTEST_CHECK_EQ(words[0], 0x1000);
        ZTEST_CHECK_EQ(words[1], 0xCAFEF00Du);
        ZTEST_CHECK_EQ(words[2], 0x1000 + 29);
        /* Damage: a stream that ends early, and a file that is not packed. */
        packed.resize(34 * 4 + 4);
        zgc::ArxError failure = zgc::ArxError::None;
        ZTEST_CHECK(!zgc::arx_expand(packed.data(), packed.size(), expanded, nullptr, &failure));
        ZTEST_CHECK(failure == zgc::ArxError::TruncatedStream);
        std::vector<uint8_t> plain = wordy(100, 1);
        ZTEST_CHECK(!zgc::arx_is_packed(plain.data(), plain.size()));
        ZTEST_CHECK(!zgc::arx_expand(plain.data(), plain.size(), expanded, nullptr, &failure));
        ZTEST_CHECK(failure == zgc::ArxError::InvalidHeader);
    }

    {
        /* The decoder refuses a header that asks for more than its documented output limit. */
        std::vector<uint8_t> plain = wordy(8, 17);
        std::vector<uint8_t> packed = zgc::arx_pack(plain.data(), plain.size()), expanded;
        const uint32_t too_large = (64u << 20) + 4;
        for (size_t i = 0; i < 4; i++)
            packed[4 + i] = static_cast<uint8_t>(too_large >> (8 * i));
        zgc::ArxError failure = zgc::ArxError::None;
        ZTEST_CHECK(!zgc::arx_expand(packed.data(), packed.size(), expanded, nullptr, &failure));
        ZTEST_CHECK(failure == zgc::ArxError::ExpandedSizeTooLarge);
    }

    /* ---- The resumable pack writer ---- */
    {
        std::string path = (dir / "resume.zpk").string();
        std::vector<uint8_t> a = synthetic_iso::pattern(700000, 1), b = synthetic_iso::pattern(50000, 2),
                             c = synthetic_iso::pattern(300000, 3);
        ZpkWriter *w = zpk_writer_open_resumable(path.c_str(), ZPK_KIND_MAIN, nullptr, 3);
        ZTEST_CHECK(w != nullptr);
        ZTEST_CHECK_EQ(zpk_writer_add(w, "a", a.data(), a.size(), 0, 0), Z_OK);
        ZTEST_CHECK_EQ(zpk_writer_add(w, "b", b.data(), b.size(), 0, 0), Z_OK);
        /* The run stops inside the third entry: the writer is never finished. */
        zpk_writer_begin(w, "c", 0, 0);
        zpk_writer_append(w, c.data(), 280000);
        ZTEST_CHECK(!std::filesystem::exists(path));
        ZTEST_CHECK(std::filesystem::exists(path + ".part") && std::filesystem::exists(path + ".journal"));
        /* (The writer's files are closed and kept, as a process that was killed leaves them.) */
        zpk_writer_suspend(w);

        w = zpk_writer_open_resumable(path.c_str(), ZPK_KIND_MAIN, nullptr, 3);
        ZTEST_CHECK_EQ(zpk_writer_entry_count(w), 2);
        ZTEST_CHECK(zpk_writer_has(w, "a", 0) && zpk_writer_has(w, "b", 0) && !zpk_writer_has(w, "c", 0));
        ZTEST_CHECK_EQ(zpk_writer_add(w, "c", c.data(), c.size(), 0, 0), Z_OK);
        ZTEST_CHECK_EQ(zpk_writer_finish(w), Z_OK);
        ZTEST_CHECK(std::filesystem::exists(path) && !std::filesystem::exists(path + ".part") &&
                    !std::filesystem::exists(path + ".journal"));
        int error = 0;
        ZpkPack *pack = zpk_open(path.c_str(), &error);
        ZTEST_CHECK(pack != nullptr);
        if (pack) {
            ZTEST_CHECK_EQ(zpk_entry_count(pack), 3);
            for (uint64_t i = 0; i < 3; i++)
                ZTEST_CHECK_EQ(zpk_verify_entry(pack, i), Z_OK);
            std::vector<uint8_t> got(c.size());
            ZTEST_CHECK_EQ(zpk_read(pack, static_cast<uint64_t>(zpk_find(pack, "c", 0)), 0, got.data(), got.size()),
                           Z_OK);
            ZTEST_CHECK(got == c);
            zpk_close(pack);
        }
    }

    /* ---- A whole conversion of a synthetic disc, interrupted and resumed ---- */
    std::string cnf = "BOOT2 = cdrom0:\\TEST_000.01;1\r\n";
    write_file(dir / "disc" / "SYSTEM.CNF", std::vector<uint8_t>(cnf.begin(), cnf.end()));
    write_file(dir / "disc" / "TEST_000.01", synthetic_iso::pattern(4000, 9));
    std::vector<uint8_t> font = synthetic_iso::pattern(10000, 1), model = wordy(6000, 5),
                         movie = synthetic_iso::pattern(600000, 7), script = synthetic_iso::pattern(3333, 8),
                         voice = wordy(2500, 6), think = synthetic_iso::pattern(4096, 15);
    std::vector<uint8_t> model_packed = zgc::arx_pack(model.data(), model.size());
    std::vector<uint8_t> voice_packed = zgc::arx_pack(voice.data(), voice.size());
    /* A minimal raw XTX whose own size is valid, but whose directory record retains the packed
     * bit and a stale expanded size. The game's extract() copies this payload unchanged. */
    std::vector<uint8_t> raw_xtx = {'X', 'T', 'X', 0, 16, 0, 0, 0, 0, 0, 0, 0, 16, 0, 0, 0};
    Group g0, g1, g2;
    g0.add("font1.tex", font, -1);
    dir_record(g0.directory, 0, "chr");
    g0.add("pc01.chr", model_packed, static_cast<int>(model.size()));
    dir_record(g0.directory, 1, "char");
    dir_record(g0.directory, 0, "citi");
    g0.add("bar_m.xtx", raw_xtx, static_cast<int>(model.size()));
    g0.write(dir / "disc", 0);
    dir_record(g1.directory, 0, "mov");
    g1.add("op.pss", movie, -1);
    dir_record(g1.directory, 1, "sce");
    g1.add("ev01.evt", script, -1);
    /* Think bytecode is a raw archive resource, not a converted text table or render twin. */
    dir_record(g1.directory, 1, "yamamoto");
    dir_record(g1.directory, 0, "think");
    g1.add("think001.bin", think, -1);
    g1.write(dir / "disc", 1);
    dir_record(g2.directory, 0, "snd");
    g2.add("v.vds", voice_packed, static_cast<int>(voice.size()));
    g2.write(dir / "disc", 2);

    int error = 0;
    ZdDisc *disc = zd_open((dir / "disc").string().c_str(), &error);
    ZTEST_CHECK(disc != nullptr);
    x1::DiscIdentity id;
    ZTEST_CHECK_EQ(x1::identify(disc, id), Z_OK);
    /* A boot program of no release of the game, whose data the catalog does not name. */
    ZTEST_CHECK(!id.release && !id.complete && !id.missing.empty());
    ZTEST_CHECK(id.variant.empty() && !id.difference.empty());
    ZTEST_CHECK_EQ(id.file_count[0] + id.file_count[1] + id.file_count[2], 7);

    x1::ConvertOptions options;
    options.output_dir = (dir / "out").string();
    x1::ConvertReport report;
    /* A disc that is not complete is refused unless the caller skips the checks. */
    ZTEST_CHECK_EQ(x1::convert_main_pack(disc, options, report), Z_ERROR_UNSUPPORTED);
    options.skip_checks = true;
    options.stop_after_files = 2;
    report = {};
    ZTEST_CHECK_EQ(x1::convert_main_pack(disc, options, report), Z_ERROR_BUSY);
    ZTEST_CHECK_EQ(report.files_written, 2);
    /* The packed model was expanded before the interruption. */
    ZTEST_CHECK_EQ(report.files_expanded, 1);
    ZTEST_CHECK(!std::filesystem::exists(dir / "out" / "main.zpk"));
    options.stop_after_files = 0;
    int progress_calls = 0;
    options.progress = [&](const x1::ConvertProgress &) { progress_calls++; };
    report = {};
    ZTEST_CHECK_EQ(x1::convert_main_pack(disc, options, report), Z_OK);
    ZTEST_CHECK_EQ(report.files_resumed, 2);
    ZTEST_CHECK_EQ(report.files_written, 5);
    ZTEST_CHECK_EQ(progress_calls, 5);
    /* The resumed model is reused; only the remaining packed voice file is expanded now. */
    ZTEST_CHECK_EQ(report.files_expanded, 1);
    ZTEST_CHECK(report.notes.size() == 1 &&
                report.notes[0].find("data\\char\\citi\\bar_m.xtx") != std::string::npos &&
                report.notes[0].find("kept stored bytes unchanged") != std::string::npos);
    zd_close(disc);

    /* A payload can change without changing the archive directory hash. Such a partial
     * conversion must not reuse the old file merely because its path is already journaled. */
    {
        const std::filesystem::path changed_disc_dir = dir / "disc_changed_payload";
        std::filesystem::copy(dir / "disc", changed_disc_dir, std::filesystem::copy_options::recursive);
        std::vector<uint8_t> changed_font = font;
        changed_font[0] ^= 0x5Au;
        const std::filesystem::path changed_data_path = changed_disc_dir / "ARCHIVE.01";
        std::ifstream changed_input(changed_data_path, std::ios::binary);
        std::vector<uint8_t> changed_archive((std::istreambuf_iterator<char>(changed_input)),
                                             std::istreambuf_iterator<char>());
        changed_input.close();
        ZTEST_CHECK(changed_archive.size() >= changed_font.size());
        if (changed_archive.size() >= changed_font.size()) {
            for (size_t i = 0; i < changed_font.size(); i++)
                changed_archive[i] = changed_font[i];
            write_file(changed_data_path, changed_archive);
        }

        int old_error = 0, changed_error = 0;
        ZdDisc *old_disc = zd_open((dir / "disc").string().c_str(), &old_error);
        ZdDisc *changed_disc = zd_open(changed_disc_dir.string().c_str(), &changed_error);
        ZTEST_CHECK(old_disc != nullptr && changed_disc != nullptr);
        if (old_disc && changed_disc) {
            x1::DiscIdentity old_identity, changed_identity;
            ZTEST_CHECK_EQ(x1::identify(old_disc, old_identity), Z_OK);
            ZTEST_CHECK_EQ(x1::identify(changed_disc, changed_identity), Z_OK);
            bool same_directories = true;
            for (int g = 0; g < 3; g++)
                same_directories = same_directories &&
                                   std::memcmp(old_identity.directory_hash[g], changed_identity.directory_hash[g], 16) == 0;
            ZTEST_CHECK(same_directories);

            std::filesystem::create_directories(dir / "out_changed");
            x1::ConvertOptions changed_options;
            changed_options.output_dir = (dir / "out_changed").string();
            changed_options.skip_checks = true;
            changed_options.stop_after_files = 2;
            x1::ConvertReport partial_report;
            ZTEST_CHECK_EQ(x1::convert_main_pack(old_disc, changed_options, partial_report), Z_ERROR_BUSY);
            ZTEST_CHECK_EQ(partial_report.files_written, 2);

            changed_options.stop_after_files = 0;
            x1::ConvertReport changed_report;
            ZTEST_CHECK_EQ(x1::convert_main_pack(changed_disc, changed_options, changed_report), Z_OK);
            ZTEST_CHECK_EQ(changed_report.files_resumed, 0);
            ZTEST_CHECK_EQ(changed_report.files_written, 7);
            ZTEST_CHECK_EQ(changed_report.files_expanded, 2);
            bool restart_note = false;
            bool raw_xtx_note = false;
            for (const std::string &note : changed_report.notes) {
                restart_note = restart_note || note.find("discarded the interrupted main pack") != std::string::npos;
                raw_xtx_note = raw_xtx_note || note.find("data\\char\\citi\\bar_m.xtx") != std::string::npos;
            }
            ZTEST_CHECK(restart_note && raw_xtx_note);

            int pack_error = 0;
            ZpkPack *changed_pack = zpk_open(changed_report.pack_path.c_str(), &pack_error);
            ZTEST_CHECK(changed_pack != nullptr);
            if (changed_pack) {
                const int64_t font_index = zpk_find(changed_pack, "data\\font1.tex", 0);
                ZTEST_CHECK(font_index >= 0);
                if (font_index >= 0) {
                    std::vector<uint8_t> stored_font(changed_font.size());
                    ZTEST_CHECK_EQ(zpk_read(changed_pack, static_cast<uint64_t>(font_index), 0, stored_font.data(),
                                            stored_font.size()),
                                   Z_OK);
                    ZTEST_CHECK(stored_font == changed_font);
                }
                zpk_close(changed_pack);
            }
        }
        if (old_disc)
            zd_close(old_disc);
        if (changed_disc)
            zd_close(changed_disc);
    }

    /* A directory size that disagrees with the ARX header reports both sizes and the result. */
    {
        const std::filesystem::path bad_disc_dir = dir / "disc_bad";
        const std::filesystem::path bad_directory_file = bad_disc_dir / "ARCHIVE.00";
        std::filesystem::copy(dir / "disc", bad_disc_dir, std::filesystem::copy_options::recursive);
        std::ifstream directory_input(bad_directory_file, std::ios::binary);
        std::string directory_data((std::istreambuf_iterator<char>(directory_input)),
                                   std::istreambuf_iterator<char>());
        directory_input.close();
        const size_t name_at = directory_data.find("pc01.chr");
        const uint32_t wrong_size = static_cast<uint32_t>(model.size() + 4);
        ZTEST_CHECK(name_at != std::string::npos);
        if (name_at != std::string::npos) {
            /* A file record stores its name, then a 3-byte sector, 4-byte stored size and
             * 3-byte unpacked size. Change only the latter; the ARX payload stays valid. */
            const size_t unpacked_at = name_at + std::strlen("pc01.chr") + 3 + 4;
            for (size_t i = 0; i < 3; i++)
                directory_data[unpacked_at + i] = static_cast<char>(wrong_size >> (8 * i));
            write_file(bad_directory_file,
                       std::vector<uint8_t>(directory_data.begin(), directory_data.end()));
        }

        std::filesystem::create_directories(dir / "out_bad");
        int bad_error = 0;
        ZdDisc *bad_disc = zd_open(bad_disc_dir.string().c_str(), &bad_error);
        ZTEST_CHECK(bad_disc != nullptr);
        if (bad_disc) {
            x1::ConvertOptions bad_options;
            bad_options.output_dir = (dir / "out_bad").string();
            bad_options.skip_checks = true;
            x1::ConvertReport bad_report;
            ZTEST_CHECK_EQ(x1::convert_main_pack(bad_disc, bad_options, bad_report), Z_ERROR_CORRUPT);
            ZTEST_CHECK(bad_report.error.find("reason=expanded size mismatch") != std::string::npos);
            ZTEST_CHECK(bad_report.error.find("header_packed=" + std::to_string(model_packed.size())) !=
                        std::string::npos);
            ZTEST_CHECK(bad_report.error.find("header_unpacked=" + std::to_string(model.size())) !=
                        std::string::npos);
            ZTEST_CHECK(bad_report.error.find("directory_unpacked=" + std::to_string(wrong_size)) !=
                        std::string::npos);
            ZTEST_CHECK(bad_report.error.find("expanded=" + std::to_string(model.size())) != std::string::npos);
            zd_close(bad_disc);
        }
    }

    /* A malformed ARX code is reported separately from a size mismatch. */
    {
        const std::filesystem::path bad_disc_dir = dir / "disc_bad_stream";
        const std::filesystem::path bad_payload_file = bad_disc_dir / "ARCHIVE.01";
        std::filesystem::copy(dir / "disc", bad_disc_dir, std::filesystem::copy_options::recursive);
        std::ifstream payload_input(bad_payload_file, std::ios::binary);
        std::vector<uint8_t> payload((std::istreambuf_iterator<char>(payload_input)),
                                     std::istreambuf_iterator<char>());
        payload_input.close();
        /* The model follows font1.tex in the same data piece. Its ARX bitstream starts at word 34.
         * 11111 is the reserved invalid five-bit prefix in the ARX code table. */
        const size_t model_offset = ((font.size() + 2047) / 2048) * 2048;
        const size_t invalid_code_at = model_offset + 34 * 4;
        ZTEST_CHECK(payload.size() >= invalid_code_at + 4);
        if (payload.size() >= invalid_code_at + 4) {
            payload[invalid_code_at] = 0x00;
            payload[invalid_code_at + 1] = 0x00;
            payload[invalid_code_at + 2] = 0x00;
            payload[invalid_code_at + 3] = 0xF8;
            write_file(bad_payload_file, payload);
        }

        std::filesystem::create_directories(dir / "out_bad_stream");
        int bad_error = 0;
        ZdDisc *bad_disc = zd_open(bad_disc_dir.string().c_str(), &bad_error);
        ZTEST_CHECK(bad_disc != nullptr);
        if (bad_disc) {
            x1::ConvertOptions bad_options;
            bad_options.output_dir = (dir / "out_bad_stream").string();
            bad_options.skip_checks = true;
            x1::ConvertReport bad_report;
            ZTEST_CHECK_EQ(x1::convert_main_pack(bad_disc, bad_options, bad_report), Z_ERROR_CORRUPT);
            ZTEST_CHECK(bad_report.error.find("reason=ARX decode failed: invalid prefix code") != std::string::npos);
            ZTEST_CHECK(bad_report.error.find("header_unpacked=" + std::to_string(model.size())) !=
                        std::string::npos);
            ZTEST_CHECK(bad_report.error.find("directory_unpacked=" + std::to_string(model.size())) !=
                        std::string::npos);
            ZTEST_CHECK(bad_report.error.find("expanded=failed") != std::string::npos);
            zd_close(bad_disc);
        }
    }

    /* A payload that passes the game's magic/flags test but lacks the complete 34-word ARX
     * header remains a hard error; raw fallback must not hide a truncated ARX stream. */
    {
        const std::filesystem::path bad_disc_dir = dir / "disc_truncated_header";
        const std::filesystem::path bad_directory_file = bad_disc_dir / "ARCHIVE.00";
        std::filesystem::copy(dir / "disc", bad_disc_dir, std::filesystem::copy_options::recursive);
        std::ifstream directory_input(bad_directory_file, std::ios::binary);
        std::string directory_data((std::istreambuf_iterator<char>(directory_input)),
                                   std::istreambuf_iterator<char>());
        directory_input.close();
        const size_t name_at = directory_data.find("pc01.chr");
        ZTEST_CHECK(name_at != std::string::npos);
        if (name_at != std::string::npos) {
            const size_t stored_at = name_at + std::strlen("pc01.chr") + 3;
            const uint32_t truncated_size = 16;
            for (size_t i = 0; i < 4; i++)
                directory_data[stored_at + i] = static_cast<char>(truncated_size >> (8 * i));
            write_file(bad_directory_file,
                       std::vector<uint8_t>(directory_data.begin(), directory_data.end()));
        }

        std::filesystem::create_directories(dir / "out_truncated_header");
        int bad_error = 0;
        ZdDisc *bad_disc = zd_open(bad_disc_dir.string().c_str(), &bad_error);
        ZTEST_CHECK(bad_disc != nullptr);
        if (bad_disc) {
            x1::ConvertOptions bad_options;
            bad_options.output_dir = (dir / "out_truncated_header").string();
            bad_options.skip_checks = true;
            x1::ConvertReport bad_report;
            ZTEST_CHECK_EQ(x1::convert_main_pack(bad_disc, bad_options, bad_report), Z_ERROR_CORRUPT);
            ZTEST_CHECK(bad_report.error.find("reason=ARX decode failed: invalid header") != std::string::npos);
            ZTEST_CHECK(bad_report.error.find("prefix=41 52 58 00") != std::string::npos);
            ZTEST_CHECK(bad_report.error.find("header_packed=" + std::to_string(model_packed.size())) !=
                        std::string::npos);
            ZTEST_CHECK(bad_report.error.find("header_unpacked=" + std::to_string(model.size())) !=
                        std::string::npos);
            ZTEST_CHECK(bad_report.error.find("directory_unpacked=" + std::to_string(model.size())) !=
                        std::string::npos);
            ZTEST_CHECK(bad_report.error.find("expanded=failed") != std::string::npos);
            zd_close(bad_disc);
        }
    }

    std::string verify_error;
    ZTEST_CHECK_EQ(verify_pack(report.pack_path, ConvertControl{}, verify_error), Z_OK);
    ZfsSystem *fs = zfs_create(1);
    ZTEST_CHECK_EQ(zfs_mount_pack(fs, report.pack_path.c_str(), 0, nullptr), Z_OK);
    auto read_all = [&](const char *key) {
        std::vector<uint8_t> data;
        ZfsFile *f = zfs_open(fs, key);
        if (f) {
            data.resize(static_cast<size_t>(zfs_size(f)));
            zfs_read(f, 0, data.data(), zfs_size(f));
            zfs_close(f);
        }
        return data;
    };
    ZTEST_CHECK(read_all("data\\font1.tex") == font);
    ZTEST_CHECK(read_all("data\\chr\\pc01.chr") == model); /* stored expanded */
    ZTEST_CHECK(read_all("data\\mov\\op.pss") == movie);
    ZTEST_CHECK(read_all("data\\sce\\ev01.evt") == script);
    ZTEST_CHECK(read_all("data\\yamamoto\\think\\think001.bin") == think);
    ZTEST_CHECK(read_all("data\\snd\\v.vds") == voice);
    ZTEST_CHECK(read_all("data\\char\\citi\\bar_m.xtx") == raw_xtx);
    ZfsFile *movie_file = zfs_open(fs, "data\\mov\\op.pss");
    ZTEST_CHECK(movie_file && (zfs_flags(movie_file) & ZPK_ENTRY_RAW));
    zfs_close(movie_file);
    std::vector<uint8_t> manifest = read_all(".manifest");
    std::string manifest_text(manifest.begin(), manifest.end());
    ZTEST_CHECK(manifest_text.find("entry_count = 7") != std::string::npos);
    ZTEST_CHECK(manifest_text.find("boot_file = \"TEST_000.01\"") != std::string::npos);
    zfs_destroy(fs);

    /* A damaged pack fails verification. */
    {
        std::ifstream in(report.pack_path, std::ios::binary);
        std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
        in.close();
        for (size_t i = 300; i < 340; i++)
            bytes[i] ^= 0xFF;
        write_file(dir / "out" / "damaged.zpk", bytes);
        ZTEST_CHECK(verify_pack((dir / "out" / "damaged.zpk").string(), ConvertControl{}, verify_error) != Z_OK);
    }
    std::filesystem::remove_all(dir);
    ZTEST_END();
}
