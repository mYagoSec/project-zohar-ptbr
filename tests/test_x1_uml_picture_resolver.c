#include "tya_uml_picture_resolver.h"

#include <stdlib.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define CHECK(condition)                                                                                               \
    do {                                                                                                               \
        if (!(condition)) {                                                                                            \
            fprintf(stderr, "CHECK failed at %s:%d: %s\n", __FILE__, __LINE__, #condition);                           \
            exit(EXIT_FAILURE);                                                                                        \
        }                                                                                                              \
    } while (0)

static size_t make_jpeg(uint8_t *out, size_t capacity, uint16_t width, uint16_t height, int eoi) {
    static const uint8_t sof_tail[] = {
        0x03, 0x01, 0x11, 0x00, 0x02, 0x11, 0x00, 0x03, 0x11, 0x00
    };
    static const uint8_t sos[] = {
        0xFF, 0xDA, 0x00, 0x0C, 0x03, 0x01, 0x00, 0x02, 0x00, 0x03, 0x00, 0x00, 0x3F, 0x00
    };
    size_t pos = 0;
    CHECK(capacity >= 64);
    out[pos++] = 0xFF; out[pos++] = 0xD8;
    out[pos++] = 0xFF; out[pos++] = 0xC0;
    out[pos++] = 0x00; out[pos++] = 0x11;
    out[pos++] = 0x08;
    out[pos++] = (uint8_t)(height >> 8); out[pos++] = (uint8_t)height;
    out[pos++] = (uint8_t)(width >> 8); out[pos++] = (uint8_t)width;
    memcpy(out + pos, sof_tail, sizeof(sof_tail)); pos += sizeof(sof_tail);
    memcpy(out + pos, sos, sizeof(sos)); pos += sizeof(sos);
    out[pos++] = 0x11; out[pos++] = 0x22; out[pos++] = 0xFF; out[pos++] = 0x00; out[pos++] = 0x33;
    if (eoi) { out[pos++] = 0xFF; out[pos++] = 0xD9; }
    return pos;
}

static size_t append_segment(uint8_t *out, size_t capacity, size_t pos, uint8_t marker,
                             const uint8_t *payload, size_t payload_size) {
    size_t length = payload_size + 2;
    CHECK(length <= 0xFFFF && pos + length + 2 <= capacity);
    out[pos++] = 0xFF; out[pos++] = marker;
    out[pos++] = (uint8_t)(length >> 8); out[pos++] = (uint8_t)length;
    memcpy(out + pos, payload, payload_size);
    return pos + payload_size;
}

static void test_direct_and_nearby(void) {
    uint8_t page[512] = {0}, jpeg[128];
    size_t bytes = make_jpeg(jpeg, sizeof(jpeg), 64, 32, 1);
    X1UmlPictureSource source;

    memcpy(page + 100, jpeg, bytes);
    CHECK(x1_uml_resolve_picture(page, sizeof(page), 100, &source));
    CHECK(source.kind == X1_UML_PICTURE_SOURCE_DIRECT && source.offset == 100);
    CHECK(source.width == 64 && source.height == 32);

    memset(page, 0, sizeof(page));
    memcpy(page + 213, jpeg, bytes);
    CHECK(x1_uml_resolve_picture(page, sizeof(page), 205, &source));
    CHECK(source.kind == X1_UML_PICTURE_SOURCE_NEARBY && source.offset == 213);

    memset(page, 0, sizeof(page));
    memcpy(page + 187, jpeg, bytes);
    CHECK(x1_uml_resolve_picture(page, sizeof(page), 200, &source));
    CHECK(source.kind == X1_UML_PICTURE_SOURCE_NEARBY && source.offset == 187);
}

static size_t make_rst0_jpeg(uint8_t *out, size_t capacity) {
    static const uint8_t sos[] = {
        0xFF, 0xDA, 0x00, 0x0C, 0x03, 0x01, 0x00, 0x02, 0x00, 0x03, 0x00, 0x00, 0x3F, 0x00
    };
    size_t pos = 0;
    unsigned int i;
    CHECK(capacity >= 128);
    out[pos++] = 0xFF; out[pos++] = 0xD8;
    out[pos++] = 0xFF; out[pos++] = 0xDD;
    out[pos++] = 0x00; out[pos++] = 0x04;
    out[pos++] = 0x00; out[pos++] = 0x06; /* DRI = 6 MCUs */
    out[pos++] = 0xFF; out[pos++] = 0xC0;
    out[pos++] = 0x00; out[pos++] = 0x11;
    out[pos++] = 0x08; out[pos++] = 0x00; out[pos++] = 0x30;
    out[pos++] = 0x00; out[pos++] = 0x30;
    out[pos++] = 0x03;
    out[pos++] = 0x01; out[pos++] = 0x11; out[pos++] = 0x00;
    out[pos++] = 0x02; out[pos++] = 0x11; out[pos++] = 0x00;
    out[pos++] = 0x03; out[pos++] = 0x11; out[pos++] = 0x00;
    memcpy(out + pos, sos, sizeof(sos)); pos += sizeof(sos);
    for (i = 0; i < 5; i++) {
        out[pos++] = 0x11;
        out[pos++] = 0xFF;
        out[pos++] = (uint8_t)(0xD0 + i);
    }
    return pos;
}

static void test_rst0_direct_stream(void) {
    uint8_t page[256] = {0}, jpeg[128];
    size_t bytes = make_rst0_jpeg(jpeg, sizeof(jpeg));
    X1UmlPictureSource source;
    memcpy(page + 96, jpeg, bytes);
    CHECK(x1_uml_resolve_picture(page, sizeof(page), 96, &source));
    CHECK(source.kind == X1_UML_PICTURE_SOURCE_DIRECT);
    CHECK(source.encoded_end == 96 + bytes);
    CHECK(source.width == 48 && source.height == 48);
}

static void test_nested_app13(void) {
    uint8_t page[4096] = {0}, thumb[128], app0[14] = {0};
    uint8_t app13[406 + 784 + 20];
    size_t thumb_size = make_jpeg(thumb, sizeof(thumb), 48, 48, 1);
    size_t pos = 300;
    X1UmlPictureSource source;
    memset(app13, 0x5A, sizeof(app13));
    memcpy(app13 + 406, thumb, thumb_size);
    page[pos++] = 0xFF; page[pos++] = 0xD8;
    pos = append_segment(page, sizeof(page), pos, 0xE0, app0, sizeof(app0));
    (void)append_segment(page, sizeof(page), pos, 0xED, app13, sizeof(app13));

    CHECK(x1_uml_resolve_picture(page, sizeof(page), 305, &source));
    CHECK(source.kind == X1_UML_PICTURE_SOURCE_APP13);
    CHECK(source.offset == 300 + 2 + 18 + 4 + 406);
    CHECK(source.width == 48 && source.height == 48);
}

static void test_rejects_ambiguous_nearby_before_app13_fallback(void) {
    uint8_t page[4096] = {0}, thumbnail[128], outer_jpeg[128], app0[14] = {0};
    uint8_t nested_app13[406 + 128 + 20], nested_wrapper[1024], app_payload[1024];
    size_t thumbnail_size = make_jpeg(thumbnail, sizeof(thumbnail), 48, 48, 1);
    size_t outer_size = make_jpeg(outer_jpeg, sizeof(outer_jpeg), 64, 32, 1);
    size_t wrapper_size = 0, app_payload_size, pos = 484;
    X1UmlPictureSource source;

    memset(nested_app13, 0x44, sizeof(nested_app13));
    memcpy(nested_app13 + 406, thumbnail, thumbnail_size);
    nested_wrapper[wrapper_size++] = 0xFF;
    nested_wrapper[wrapper_size++] = 0xD8;
    wrapper_size = append_segment(nested_wrapper, sizeof(nested_wrapper), wrapper_size,
                                  0xE0, app0, sizeof(app0));
    wrapper_size = append_segment(nested_wrapper, sizeof(nested_wrapper), wrapper_size,
                                  0xED, nested_app13, sizeof(nested_app13));

    /* The second valid JPEG and APP13 wrapper live inside an APP0 payload, which the
     * outer JPEG parser skips. Their SOI offsets are 516 and 560 respectively. */
    app_payload_size = 26 + thumbnail_size + 2 + wrapper_size;
    memset(app_payload, 0x44, app_payload_size);
    memcpy(app_payload + 26, thumbnail, thumbnail_size);
    memcpy(app_payload + 26 + thumbnail_size + 2, nested_wrapper, wrapper_size);

    page[pos++] = 0xFF;
    page[pos++] = 0xD8;
    pos = append_segment(page, sizeof(page), pos, 0xE0, app_payload, app_payload_size);
    memcpy(page + pos, outer_jpeg + 2, outer_size - 2);
    pos += outer_size - 2;

    /* Both complete JPEGs are independently valid inside the ±16-byte nearby window.
     * The third, valid APP13 fallback must not hide their ambiguity. */
    CHECK(!x1_uml_resolve_picture(page, pos, 500, &source));
}

static void test_rejects_multiple_app13_segments(void) {
    uint8_t page[2048] = {0}, jpeg[128], app0[14] = {0};
    uint8_t app13[406 + 128 + 20];
    size_t jpeg_size = make_jpeg(jpeg, sizeof(jpeg), 48, 48, 1);
    size_t pos = 300;
    X1UmlPictureSource source;

    memset(app13, 0x55, sizeof(app13));
    memcpy(app13 + 406, jpeg, jpeg_size);
    page[pos++] = 0xFF; page[pos++] = 0xD8;
    pos = append_segment(page, sizeof(page), pos, 0xE0, app0, sizeof(app0));
    pos = append_segment(page, sizeof(page), pos, 0xED, app13, sizeof(app13));
    pos = append_segment(page, sizeof(page), pos, 0xED, app13, sizeof(app13));
    CHECK(!x1_uml_resolve_picture(page, pos, 305, &source));
}

static void test_rejects_bad_direct_scan_without_app13_fallback(void) {
    uint8_t page[2048] = {0}, direct[128], thumbnail[128], app0[14] = {0};
    uint8_t app13[406 + 128 + 20];
    size_t direct_size = make_jpeg(direct, sizeof(direct), 48, 48, 0);
    size_t thumbnail_size = make_jpeg(thumbnail, sizeof(thumbnail), 48, 48, 1);
    size_t pos = 164;
    X1UmlPictureSource source;

    /* The exact table offset has a valid baseline header/SOS but no supported terminal.
     * A valid APP13 thumbnail exists at the edge of the wider wrapper-search window.
     * The runtime must reject the malformed direct stream instead of falling through. */
    memcpy(page + 100, direct, direct_size);
    memset(app13, 0x66, sizeof(app13));
    memcpy(app13 + 406, thumbnail, thumbnail_size);
    page[pos++] = 0xFF; page[pos++] = 0xD8;
    pos = append_segment(page, sizeof(page), pos, 0xE0, app0, sizeof(app0));
    pos = append_segment(page, sizeof(page), pos, 0xED, app13, sizeof(app13));
    CHECK(!x1_uml_resolve_picture(page, pos, 100, &source));
}

static void test_invalid_direct_frame_does_not_fall_back_to_app13(void) {
    uint8_t page[2048] = {0}, valid[128], direct[128], thumbnail[128], app0[14] = {0};
    uint8_t app13[406 + 128 + 20];
    size_t direct_size = make_jpeg(valid, sizeof(valid), 48, 48, 1);
    size_t thumbnail_size = make_jpeg(thumbnail, sizeof(thumbnail), 48, 48, 1);
    const size_t scan_offset = 21;
    X1UmlPictureSource source;
    int variant;

    memset(app13, 0x66, sizeof(app13));
    memcpy(app13 + 406, thumbnail, thumbnail_size);

    for (variant = 0; variant < 4; variant++) {
        size_t pos = 164;
        memcpy(direct, valid, direct_size);
        if (variant == 0)
            direct[3] = 0xC2; /* Unsupported progressive SOF2. */
        else if (variant == 1)
            direct[11] = 1; /* Malformed SOF0 component count. */
        else if (variant == 2)
            direct[scan_offset + 4] = 1; /* Malformed SOS component count. */
        else
            direct[scan_offset + 3] = 13; /* Noncanonical SOS segment length. */

        memset(page, 0, sizeof(page));
        memcpy(page + 100, direct, direct_size);
        page[pos++] = 0xFF; page[pos++] = 0xD8;
        pos = append_segment(page, sizeof(page), pos, 0xE0, app0, sizeof(app0));
        pos = append_segment(page, sizeof(page), pos, 0xED, app13, sizeof(app13));

        /* A valid APP13 fallback sits at the edge of the wrapper search window. */
        CHECK(!x1_uml_resolve_picture(page, pos, 100, &source));
    }
}

static void test_app13_wrapper_at_exact_table_offset_remains_eligible(void) {
    uint8_t page[2048] = {0}, thumbnail[128], app0[14] = {0};
    uint8_t app13[406 + 128 + 20];
    size_t thumbnail_size = make_jpeg(thumbnail, sizeof(thumbnail), 48, 48, 1);
    size_t pos = 300;
    X1UmlPictureSource source;

    memset(app13, 0x55, sizeof(app13));
    memcpy(app13 + 406, thumbnail, thumbnail_size);
    page[pos++] = 0xFF; page[pos++] = 0xD8;
    pos = append_segment(page, sizeof(page), pos, 0xE0, app0, sizeof(app0));
    pos = append_segment(page, sizeof(page), pos, 0xED, app13, sizeof(app13));
    pos = append_segment(page, sizeof(page), pos, 0xE2, app0, sizeof(app0));

    /* This reproduces page 0079: the table offset is the wrapper's own SOI. */
    CHECK(x1_uml_resolve_picture(page, pos, 300, &source));
    CHECK(source.kind == X1_UML_PICTURE_SOURCE_APP13);
    CHECK(source.offset == 300 + 2 + 18 + 4 + 406);
    CHECK(source.width == 48 && source.height == 48);
}

static void test_rejects_non_three_component_uml_jpegs(void) {
    uint8_t page[512] = {0}, jpeg[128];
    size_t bytes;
    X1UmlPictureSource source;

    /* The runtime's SOF0 handler consumes exactly three component descriptors. */
    bytes = make_jpeg(jpeg, sizeof(jpeg), 48, 48, 1);
    jpeg[11] = 1; /* SOF0 component count (Nf). */
    memcpy(page + 96, jpeg, bytes);
    CHECK(!x1_uml_resolve_picture(page, sizeof(page), 96, &source));

    /* StartOfScan() skips 12 bytes and unconditionally decodes Y, Cb and Cr. */
    memset(page, 0, sizeof(page));
    bytes = make_jpeg(jpeg, sizeof(jpeg), 48, 48, 1);
    jpeg[25] = 1; /* SOS component count (Ns). */
    memcpy(page + 96, jpeg, bytes);
    CHECK(!x1_uml_resolve_picture(page, sizeof(page), 96, &source));

    /* Even with three components, a noncanonical SOS length would misalign the decoder. */
    memset(page, 0, sizeof(page));
    bytes = make_jpeg(jpeg, sizeof(jpeg), 48, 48, 1);
    jpeg[24] = 13; /* SOS length: require exactly 12 bytes. */
    memcpy(page + 96, jpeg, bytes);
    CHECK(!x1_uml_resolve_picture(page, sizeof(page), 96, &source));
}

static void test_rejects_unsupported_progressive_sof(void) {
    uint8_t page[256] = {0}, jpeg[128];
    size_t bytes = make_jpeg(jpeg, sizeof(jpeg), 64, 32, 1);
    X1UmlPictureSource source;

    jpeg[3] = 0xC2; /* Progressive SOF2 is not implemented by x1_xglJpegDecode(). */
    memcpy(page + 96, jpeg, bytes);
    CHECK(!x1_uml_resolve_picture(page, sizeof(page), 96, &source));
}

static void test_fail_closed(void) {
    uint8_t page[4096] = {0}, thumb[128], app0[14] = {0};
    uint8_t app13[406 + 2 * 784 + 40];
    size_t thumb_size = make_jpeg(thumb, sizeof(thumb), 48, 48, 1);
    size_t pos;
    X1UmlPictureSource source;

    memset(app13, 0x33, sizeof(app13));
    memcpy(app13 + 406, thumb, thumb_size);
    memcpy(app13 + 406 + 784, thumb, thumb_size);
    pos = 300;
    page[pos++] = 0xFF; page[pos++] = 0xD8;
    pos = append_segment(page, sizeof(page), pos, 0xE0, app0, sizeof(app0));
    (void)append_segment(page, sizeof(page), pos, 0xED, app13, sizeof(app13));
    CHECK(!x1_uml_resolve_picture(page, sizeof(page), 300, &source));

    memset(page, 0, sizeof(page));
    page[100] = 0xFF; page[101] = 0xD8;
    page[102] = 0xFF; page[103] = 0xED;
    page[104] = 0x7F; page[105] = 0xFF;
    CHECK(!x1_uml_resolve_picture(page, 128, 100, &source));

    memset(page, 0x42, sizeof(page));
    CHECK(!x1_uml_resolve_picture(page, sizeof(page), 512, &source));
}

int main(int argc, char **argv) {
    (void)argc;
    (void)argv;
    test_direct_and_nearby();
    test_rst0_direct_stream();
    test_rejects_bad_direct_scan_without_app13_fallback();
    test_invalid_direct_frame_does_not_fall_back_to_app13();
    test_app13_wrapper_at_exact_table_offset_remains_eligible();
    test_rejects_non_three_component_uml_jpegs();
    test_rejects_unsupported_progressive_sof();
    test_rejects_ambiguous_nearby_before_app13_fallback();
    test_rejects_multiple_app13_segments();
    test_nested_app13();
    test_fail_closed();
    puts("test_x1_uml_picture_resolver: PASS");
    return 0;
}
