/* Read the battle sound containers from the user's converted main.zpk without
 * starting the game or linking the game sound driver. This path is portable to Windows:
 * it uses only the project's ZFS pack reader and checks the SED/SWD headers directly. */
#include "zohar/zfs.h"
#include "x1_test_data.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint32_t u32_at(const unsigned char *bytes, size_t offset) {
    return (uint32_t)bytes[offset] | ((uint32_t)bytes[offset + 1] << 8) |
           ((uint32_t)bytes[offset + 2] << 16) | ((uint32_t)bytes[offset + 3] << 24);
}

static uint16_t u16_at(const unsigned char *bytes, size_t offset) {
    return (uint16_t)((uint16_t)bytes[offset] | ((uint16_t)bytes[offset + 1] << 8));
}

/* Returns 1 when parsed, 0 for malformed data, and -1 when an optional file is absent. */
static int inspect_container(ZfsSystem *files, const char *name, int required) {
    char path[128];
    ZfsFile *file;
    unsigned char *bytes = 0;
    int64_t size;
    uint32_t offset_words;
    unsigned int banks;
    int found_2110 = 0;
    int path_length;
    unsigned int i;

    path_length = snprintf(path, sizeof(path), "data\\yamamoto\\snd\\sed\\%s.bin", name);
    if (path_length < 0 || (size_t)path_length >= sizeof(path)) {
        fprintf(stderr, "%s: invalid game path\n", name);
        return 0;
    }
    file = zfs_open(files, path);
    if (file == 0) {
        printf("%s: file not present in main.zpk%s\n", name, required ? " (required)" : " (optional)");
        return required ? 0 : -1;
    }
    size = zfs_size(file);
    if (size < 8 || (uint64_t)size > UINT32_MAX) {
        fprintf(stderr, "%s: invalid container size %lld\n", name, (long long)size);
        zfs_close(file);
        return 0;
    }
    bytes = (unsigned char *)malloc((size_t)size);
    if (bytes == 0) {
        fprintf(stderr, "%s: out of memory for %lld bytes\n", name, (long long)size);
        zfs_close(file);
        return 0;
    }
    if (zfs_read(file, 0, bytes, size) != Z_OK) {
        fprintf(stderr, "%s: could not read the full container\n", name);
        zfs_close(file);
        free(bytes);
        return 0;
    }
    zfs_close(file);

    offset_words = u32_at(bytes, 0);
    if ((offset_words & 1u) != 0) {
        fprintf(stderr, "%s: odd number of container offset words (%u)\n", name, (unsigned int)offset_words);
        free(bytes);
        return 0;
    }
    banks = offset_words / 2;
    if (banks == 0 || banks > 5 || (uint64_t)8 + (uint64_t)banks * 8 > (uint64_t)size ||
        u32_at(bytes, 4) != (uint32_t)size) {
        fprintf(stderr, "%s: invalid container header (size %lld, banks %u)\n",
                name, (long long)size, banks);
        free(bytes);
        return 0;
    }

    printf("%s.bin: %lld bytes, %u SED/SWD bank pair(s)\n", name, (long long)size, banks);
    for (i = 0; i < banks; i++) {
        uint32_t sed_offset = u32_at(bytes, 8 + (size_t)i * 8);
        uint32_t swd_offset = u32_at(bytes, 12 + (size_t)i * 8);
        const unsigned char *sed;
        const unsigned char *swd;
        uint32_t sed_size;
        uint16_t file_id;
        uint16_t effect_count;
        uint16_t bank_id;
        uint16_t wave_bank_id;

        if ((i == 0 && sed_offset != 8 + banks * 8) ||
            (uint64_t)sed_offset + 0x1e > (uint64_t)size ||
            (uint64_t)swd_offset + 0x14 > (uint64_t)size) {
            fprintf(stderr, "%s bank %u: SED/SWD header outside container\n", name, i);
            free(bytes);
            return 0;
        }
        sed = bytes + sed_offset;
        swd = bytes + swd_offset;
        if (memcmp(sed, "seds", 4) != 0 || memcmp(swd, "swdm", 4) != 0) {
            fprintf(stderr, "%s bank %u: invalid SED/SWD signature\n", name, i);
            free(bytes);
            return 0;
        }
        sed_size = u32_at(sed, 8);
        if (sed_size < 0x1e || (uint64_t)sed_offset + sed_size > (uint64_t)size ||
            (uint64_t)sed_offset + sed_size != (uint64_t)swd_offset) {
            fprintf(stderr, "%s bank %u: invalid SED block size/next offset\n", name, i);
            free(bytes);
            return 0;
        }

        file_id = u16_at(sed, 0x0e);
        effect_count = u16_at(sed, 0x1a);
        bank_id = u16_at(sed, 0x1c);
        wave_bank_id = u16_at(swd, 0x12);
        printf("  bank %u: SED file_id=0x%04x effect_count=%u bank_id=0x%04x; SWD bank_id=0x%04x\n",
               i, (unsigned int)file_id, (unsigned int)effect_count, (unsigned int)bank_id, (unsigned int)wave_bank_id);

        if (file_id == 0x2110) {
            found_2110 = 1;
            printf("    observed requests: indexes 2..14; index 2 is %s, index 14 is %s",
                   effect_count > 2 ? "in range" : "out of range",
                   effect_count > 14 ? "in range" : "out of range");
            if (effect_count <= 2)
                printf("; first rejected logged index: 2 (effect_count=%u)", (unsigned int)effect_count);
            else if (effect_count <= 14)
                printf("; first rejected logged index: %u", (unsigned int)effect_count);
            else
                printf("; all logged indexes are in range");
            printf("\n");
        }
    }
    if (!found_2110)
        printf("  no SED with file_id 0x2110 in %s.bin\n", name);
    free(bytes);
    return 1;
}


typedef struct FileId2110Variant {
    char path[256];
    uint32_t tag;
    unsigned int bank;
    uint16_t effect_count;
    uint32_t size;
    uint64_t hash;
    unsigned char *bytes;
    uint32_t swd_size;
    uint64_t swd_hash;
    unsigned char *swd_bytes;
} FileId2110Variant;

static uint64_t hash_bytes(const unsigned char *bytes, size_t size) {
    uint64_t hash = UINT64_C(14695981039346656037);
    size_t i;

    for (i = 0; i < size; i++) {
        hash ^= bytes[i];
        hash *= UINT64_C(1099511628211);
    }
    return hash;
}


static int record_2110_variant(FileId2110Variant **variants, size_t *variant_count,
                               size_t *variant_capacity, unsigned int *conflicts,
                               const char *path, uint32_t tag, unsigned int bank,
                               uint16_t effect_count, const unsigned char *sed, uint32_t sed_size,
                               const unsigned char *swd, uint32_t swd_size) {
    uint64_t hash = hash_bytes(sed, sed_size);
    uint64_t swd_hash = swd != 0 && swd_size != 0 ? hash_bytes(swd, swd_size) : 0;
    size_t previous;

    for (previous = 0; previous < *variant_count; previous++) {
        FileId2110Variant *other = &(*variants)[previous];
        int sed_identical = other->size == sed_size && memcmp(other->bytes, sed, sed_size) == 0;
        int swd_comparable = other->swd_bytes != 0 && swd != 0;
        int swd_identical = swd_comparable && other->swd_size == swd_size &&
                            memcmp(other->swd_bytes, swd, swd_size) == 0;
        const char *swd_result = !swd_comparable
                                     ? (other->swd_bytes == 0 && swd == 0 ? "not paired" : "not comparable")
                                     : (swd_identical ? "identical SWD bytes" : "DIFFERENT SWD CONTENT");

        printf("    duplicate 0x2110 with %s [tag=0x%08x] bank %u "
               "(%s tag, effect_count=%u, SED size=%u, FNV64=0x%016llx): %s; %s\n",
               other->path, (unsigned int)other->tag, other->bank,
               other->tag == tag ? "same" : "different",
               (unsigned int)other->effect_count, (unsigned int)other->size,
               (unsigned long long)other->hash,
               sed_identical ? "identical SED bytes" : "DIFFERENT SED CONTENT",
               swd_result);
        if (!sed_identical || (swd_comparable && !swd_identical))
            (*conflicts)++;
    }

    if (*variant_count == *variant_capacity) {
        size_t next_capacity = *variant_capacity == 0 ? 4 : *variant_capacity * 2;
        FileId2110Variant *next =
            (FileId2110Variant *)realloc(*variants, next_capacity * sizeof(**variants));
        if (next == 0) {
            fprintf(stderr, "out of memory recording duplicate SED identifiers\n");
            return 0;
        }
        *variants = next;
        *variant_capacity = next_capacity;
    }

    (*variants)[*variant_count].bytes = (unsigned char *)malloc(sed_size);
    if ((*variants)[*variant_count].bytes == 0) {
        fprintf(stderr, "out of memory recording SED 0x2110\n");
        return 0;
    }
    memcpy((*variants)[*variant_count].bytes, sed, sed_size);
    (*variants)[*variant_count].swd_bytes = 0;
    if (swd != 0 && swd_size != 0) {
        (*variants)[*variant_count].swd_bytes = (unsigned char *)malloc(swd_size);
        if ((*variants)[*variant_count].swd_bytes == 0) {
            free((*variants)[*variant_count].bytes);
            (*variants)[*variant_count].bytes = 0;
            fprintf(stderr, "out of memory recording SWD 0x2110\n");
            return 0;
        }
        memcpy((*variants)[*variant_count].swd_bytes, swd, swd_size);
    }
    snprintf((*variants)[*variant_count].path, sizeof((*variants)[*variant_count].path), "%s", path);
    (*variants)[*variant_count].tag = tag;
    (*variants)[*variant_count].bank = bank;
    (*variants)[*variant_count].effect_count = effect_count;
    (*variants)[*variant_count].size = sed_size;
    (*variants)[*variant_count].hash = hash;
    (*variants)[*variant_count].swd_size = swd_size;
    (*variants)[*variant_count].swd_hash = swd_hash;
    (*variant_count)++;
    return 1;
}

/* Enumerates battle containers and standalone system SED files. The driver indexes SED sets
 * globally by file_id and silently reuses an already-registered set with that ID, so
 * different SED bytes under the same ID can explain index errors even when MONS007's
 * own effect_count is large enough. */
static int scan_file_id_2110(const char *pack_path) {
    static const char prefix[] = "data\\yamamoto\\snd\\sed\\";
    const size_t prefix_size = sizeof(prefix) - 1;
    ZpkPack *pack;
    FileId2110Variant *variants = 0;
    size_t variant_count = 0;
    size_t variant_capacity = 0;
    uint64_t entry_count;
    uint64_t entry_index;
    unsigned int containers = 0;
    unsigned int malformed = 0;
    unsigned int matches = 0;
    unsigned int conflicts = 0;
    int error = Z_OK;

    pack = zpk_open(pack_path, &error);
    if (pack == 0) {
        fprintf(stderr, "could not open ZPK for SED ID scan (error %d)\n", error);
        return 0;
    }
    if (zpk_kind(pack) != ZPK_KIND_MAIN) {
        fprintf(stderr, "SED ID scan requires a main.zpk pack (kind %u)\n", (unsigned int)zpk_kind(pack));
        zpk_close(pack);
        return 0;
    }

    entry_count = zpk_entry_count(pack);
    for (entry_index = 0; entry_index < entry_count; entry_index++) {
        ZpkEntryInfo info;
        unsigned char *container;
        size_t key_size;
        uint32_t offset_words;
        unsigned int bank_count;
        unsigned int bank;

        if (zpk_entry_info(pack, entry_index, &info) != Z_OK || info.key == 0)
            continue;
        key_size = strlen(info.key);
        if (key_size <= prefix_size + 4 || strncmp(info.key, prefix, prefix_size) != 0 ||
            strcmp(info.key + key_size - 4, ".bin") != 0)
            continue;
        containers++;
        if (info.size < 8 || info.size > UINT32_MAX) {
            malformed++;
            continue;
        }
        container = (unsigned char *)malloc((size_t)info.size);
        if (container == 0) {
            fprintf(stderr, "out of memory reading %s\n", info.key);
            goto fail;
        }
        if (zpk_read(pack, entry_index, 0, container, (size_t)info.size) != Z_OK) {
            fprintf(stderr, "could not read %s from the pack\n", info.key);
            free(container);
            goto fail;
        }

        offset_words = u32_at(container, 0);
        if ((offset_words & 1u) != 0) {
            malformed++;
            free(container);
            continue;
        }
        bank_count = offset_words / 2;
        if (bank_count == 0 || bank_count > 5 ||
            (uint64_t)8 + (uint64_t)bank_count * 8 > info.size ||
            u32_at(container, 4) != (uint32_t)info.size) {
            malformed++;
            free(container);
            continue;
        }

        for (bank = 0; bank < bank_count; bank++) {
            uint32_t sed_offset = u32_at(container, 8 + (size_t)bank * 8);
            uint32_t swd_offset = u32_at(container, 12 + (size_t)bank * 8);
            const unsigned char *sed;
            const unsigned char *swd;
            uint32_t sed_size;
            uint32_t swd_size;
            uint16_t file_id;
            uint16_t effect_count;
            uint16_t bank_id;
            uint16_t wave_bank_id;
            uint64_t table_end;
            unsigned int requested_in_range = 0;
            unsigned int nonempty = 0;
            unsigned int empty = 0;
            unsigned int bad_offsets = 0;
            unsigned int effect_index;

            if ((bank == 0 && sed_offset != 8 + bank_count * 8) ||
                (uint64_t)sed_offset + 0x34 > info.size ||
                (uint64_t)swd_offset + 0x14 > info.size) {
                malformed++;
                continue;
            }
            sed = container + sed_offset;
            swd = container + swd_offset;
            if (memcmp(sed, "seds", 4) != 0 || memcmp(swd, "swdm", 4) != 0) {
                malformed++;
                continue;
            }
            sed_size = u32_at(sed, 8);
            swd_size = u32_at(swd, 8);
            if (sed_size < 0x34 || (uint64_t)sed_offset + sed_size > info.size ||
                (uint64_t)sed_offset + sed_size != swd_offset ||
                swd_size < 0x14 || (uint64_t)swd_offset + swd_size > info.size) {
                malformed++;
                continue;
            }

            file_id = u16_at(sed, 0x0e);
            if (file_id != 0x2110)
                continue;

            matches++;
            effect_count = u16_at(sed, 0x1a);
            bank_id = u16_at(sed, 0x1c);
            wave_bank_id = u16_at(swd, 0x12);
            table_end = UINT64_C(0x34) + (uint64_t)effect_count * 2;
            printf("  0x2110 match: %s [tag=0x%08x] bank %u, effect_count=%u, "
                   "SED size=%u, SED bank_id=0x%04x; SWD size=%u, SWD bank_id=0x%04x, FNV64=0x%016llx\n",
                   info.key, (unsigned int)info.tag, bank, (unsigned int)effect_count,
                   (unsigned int)sed_size, (unsigned int)bank_id, (unsigned int)swd_size,
                   (unsigned int)wave_bank_id, (unsigned long long)hash_bytes(swd, swd_size));

            if (table_end > sed_size) {
                printf("    WARNING: effect offset table extends past the SED block\n");
                bad_offsets++;
            } else {
                for (effect_index = 2; effect_index <= 14 && effect_index < effect_count; effect_index++) {
                    uint16_t offset = u16_at(sed, 0x34 + (size_t)effect_index * 2);
                    unsigned int track_count;

                    requested_in_range++;
                    if (offset == 0) {
                        empty++;
                        continue;
                    }
                    if ((uint64_t)offset + 8 > sed_size || offset < table_end) {
                        bad_offsets++;
                        continue;
                    }
                    track_count = sed[offset + 3];
                    if ((uint64_t)offset + 8 + (uint64_t)track_count * 2 > sed_size) {
                        bad_offsets++;
                    } else if (track_count == 0) {
                        empty++;
                    } else {
                        nonempty++;
                    }
                }
            }
            if (effect_count <= 14)
                printf("    first out-of-range index requested by the log: %u\n", (unsigned int)effect_count);
            else
                printf("    indexes 2..14 are all within effect_count\n");
            printf("    effect entries 2..14: %u in range, %u playable, %u empty, %u malformed\n",
                   requested_in_range, nonempty, empty, bad_offsets);

            if (!record_2110_variant(&variants, &variant_count, &variant_capacity, &conflicts,
                                     info.key, info.tag, bank, effect_count, sed, sed_size, swd, swd_size)) {
                free(container);
                goto fail;
            }
        }
        free(container);
    }


    /* System effect banks live outside battle containers but share the driver's global
     * SED file-ID registry. Include them when checking whether ID 0x2110 is ambiguous. */
    {
        static const char standard_prefix[] = "data\\sound\\sed\\";
        const size_t standard_prefix_size = sizeof(standard_prefix) - 1;

        for (entry_index = 0; entry_index < entry_count; entry_index++) {
            ZpkEntryInfo info;
            unsigned char *sed;
            size_t key_size;
            uint32_t sed_size;
            uint16_t file_id;
            uint16_t effect_count;
            uint16_t bank_id;
            uint64_t table_end;
            unsigned int requested_in_range = 0;
            unsigned int nonempty = 0;
            unsigned int empty = 0;
            unsigned int bad_offsets = 0;
            unsigned int effect_index;

            if (zpk_entry_info(pack, entry_index, &info) != Z_OK || info.key == 0)
                continue;
            key_size = strlen(info.key);
            if (key_size <= standard_prefix_size + 4 ||
                strncmp(info.key, standard_prefix, standard_prefix_size) != 0)
                continue;
            if (strcmp(info.key + key_size - 4, ".SED") != 0 &&
                strcmp(info.key + key_size - 4, ".sed") != 0)
                continue;
            if (info.size < 0x34 || info.size > UINT32_MAX) {
                malformed++;
                continue;
            }
            sed = (unsigned char *)malloc((size_t)info.size);
            if (sed == 0) {
                fprintf(stderr, "out of memory reading %s\n", info.key);
                goto fail;
            }
            if (zpk_read(pack, entry_index, 0, sed, (size_t)info.size) != Z_OK) {
                fprintf(stderr, "could not read %s from the pack\n", info.key);
                free(sed);
                goto fail;
            }
            if (memcmp(sed, "seds", 4) != 0) {
                malformed++;
                free(sed);
                continue;
            }
            sed_size = u32_at(sed, 8);
            if (sed_size < 0x34 || sed_size > info.size) {
                malformed++;
                free(sed);
                continue;
            }

            file_id = u16_at(sed, 0x0e);
            if (file_id != 0x2110) {
                free(sed);
                continue;
            }

            effect_count = u16_at(sed, 0x1a);
            bank_id = u16_at(sed, 0x1c);
            table_end = UINT64_C(0x34) + (uint64_t)effect_count * 2;
            printf("  0x2110 standalone SED: %s [tag=0x%08x], effect_count=%u, "
                   "SED size=%u, bank_id=0x%04x\n",
                   info.key, (unsigned int)info.tag, (unsigned int)effect_count,
                   (unsigned int)sed_size, (unsigned int)bank_id);
            if (table_end > sed_size) {
                printf("    WARNING: effect offset table extends past the SED block\n");
                bad_offsets++;
            } else {
                for (effect_index = 2; effect_index <= 14 && effect_index < effect_count; effect_index++) {
                    uint16_t offset = u16_at(sed, 0x34 + (size_t)effect_index * 2);
                    unsigned int track_count;

                    requested_in_range++;
                    if (offset == 0) {
                        empty++;
                        continue;
                    }
                    if ((uint64_t)offset + 8 > sed_size || offset < table_end) {
                        bad_offsets++;
                        continue;
                    }
                    track_count = sed[offset + 3];
                    if ((uint64_t)offset + 8 + (uint64_t)track_count * 2 > sed_size) {
                        bad_offsets++;
                    } else if (track_count == 0) {
                        empty++;
                    } else {
                        nonempty++;
                    }
                }
            }
            if (effect_count <= 14)
                printf("    first out-of-range index requested by the log: %u\n", (unsigned int)effect_count);
            else
                printf("    indexes 2..14 are all within effect_count\n");
            printf("    effect entries 2..14: %u in range, %u playable, %u empty, %u malformed\n",
                   requested_in_range, nonempty, empty, bad_offsets);

            if (!record_2110_variant(&variants, &variant_count, &variant_capacity, &conflicts,
                                     info.key, info.tag, 0, effect_count, sed, sed_size, 0, 0)) {
                free(sed);
                goto fail;
            }
            free(sed);
        }
    }

    printf("SED ID 0x2110 scan: %u battle container(s), %u matching SED(s), %u distinct SED/SWD byte conflicts, "
           "%u malformed container/bank record(s)\n",
           containers, matches, conflicts, malformed);
    if (matches == 0)
        printf("  no SED with file_id 0x2110 exists in this main.zpk\n");
    for (entry_index = 0; entry_index < variant_count; entry_index++) {
        free(variants[entry_index].bytes);
        free(variants[entry_index].swd_bytes);
    }
    free(variants);
    zpk_close(pack);
    return 1;

fail:
    for (entry_index = 0; entry_index < variant_count; entry_index++) {
        free(variants[entry_index].bytes);
        free(variants[entry_index].swd_bytes);
    }
    free(variants);
    zpk_close(pack);
    return 0;
}

int main(int argc, char **argv) {
    const char *pack_path;
    FILE *probe;
    ZfsSystem *files;
    int target_ok;
    int control_ok;

    if (argc > 2) {
        fprintf(stderr, "usage: %s [path-to-main.zpk]\n", argv[0]);
        return 2;
    }
    pack_path = argc == 2 ? argv[1] : X1_TEST_MAIN_PACK;
    probe = fopen(pack_path, "rb");
    if (probe == 0) {
        printf("skipped: %s does not exist\n", pack_path);
        return X1_TEST_SKIP;
    }
    fclose(probe);

    files = zfs_create(2);
    if (files == 0) {
        fprintf(stderr, "could not create the pack reader\n");
        return 1;
    }
    zfs_set_disc(files, ZFS_DISC_ALL);
    if (zfs_mount_pack(files, pack_path, 0, 0) != Z_OK) {
        fprintf(stderr, "could not mount %s\n", pack_path);
        zfs_destroy(files);
        return 1;
    }

    target_ok = inspect_container(files, "mons007", 1);
    control_ok = inspect_container(files, "mons005", 0);
    zfs_destroy(files);
    if (!target_ok || control_ok == 0)
        return 1;
    if (!scan_file_id_2110(pack_path))
        return 1;
    printf("SED/SWD container inspection completed. No game files were modified.\n");
    return 0;
}
