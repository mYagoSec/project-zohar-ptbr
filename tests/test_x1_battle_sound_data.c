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
               i, (unsigned int)file_id, (unsigned int)effect_count, (unsigned int)bank_id,\n               (unsigned int)wave_bank_id);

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
    printf("SED/SWD container inspection completed. No game files were modified.\n");
    return 0;
}
