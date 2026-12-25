#ifndef ZOHAR_TYA_UML_PICTURE_RESOLVER_H
#define ZOHAR_TYA_UML_PICTURE_RESOLVER_H

#include <stddef.h>
#include <stdint.h>

typedef enum X1UmlPictureSourceKind {
    X1_UML_PICTURE_SOURCE_DIRECT = 1,
    X1_UML_PICTURE_SOURCE_NEARBY = 2,
    X1_UML_PICTURE_SOURCE_APP13 = 3,
} X1UmlPictureSourceKind;

typedef struct X1UmlPictureSource {
    size_t offset;
    size_t encoded_end;
    uint16_t width;
    uint16_t height;
    X1UmlPictureSourceKind kind;
} X1UmlPictureSource;

typedef enum X1UmlJpegHeaderStatus {
    X1_UML_JPEG_HEADER_INVALID = -1,
    X1_UML_JPEG_HEADER_NO_FRAME = 0,
    X1_UML_JPEG_HEADER_VALID = 1,
} X1UmlJpegHeaderStatus;

static inline int x1_uml_is_sof_marker(uint8_t marker) {
    /* Full JPEG SOF family; the retail X1 decoder supports only SOF0. */
    return marker == 0xC0 || marker == 0xC1 || marker == 0xC2 || marker == 0xC3 ||
           marker == 0xC5 || marker == 0xC6 || marker == 0xC7 || marker == 0xC9 ||
           marker == 0xCA || marker == 0xCB || marker == 0xCD || marker == 0xCE ||
           marker == 0xCF;
}

/* Probe bounded JPEG marker segments through SOS.
 * A wrapper may have SOI and APP segments but no frame; malformed or unsupported
 * frame headers are a distinct result so the resolver cannot hide them with fallback. */
static inline X1UmlJpegHeaderStatus x1_uml_jpeg_header(const uint8_t *data, size_t limit, size_t start,
                                                        uint16_t *width_out, uint16_t *height_out,
                                                        size_t *scan_start_out, uint8_t *sampling_out,
                                                        uint16_t *restart_interval_out) {
    size_t pos;
    uint16_t width = 0, height = 0, restart_interval = 0;
    uint8_t sampling = 0;
    unsigned int marker_count = 0;
    int frame_seen = 0;

    if (data == NULL)
        return X1_UML_JPEG_HEADER_INVALID;
    if (start > limit || limit - start < 2 ||
        data[start] != 0xFF || data[start + 1] != 0xD8)
        return X1_UML_JPEG_HEADER_NO_FRAME;
    if (limit - start < 4)
        return X1_UML_JPEG_HEADER_INVALID;

    pos = start + 2;
    while (pos < limit && marker_count < 128) {
        uint8_t marker;
        uint16_t length;
        size_t segment_end;

        if (data[pos] != 0xFF)
            return frame_seen ? X1_UML_JPEG_HEADER_INVALID : X1_UML_JPEG_HEADER_NO_FRAME;
        while (pos < limit && data[pos] == 0xFF)
            pos++;
        if (pos >= limit)
            return X1_UML_JPEG_HEADER_INVALID;
        marker = data[pos++];
        marker_count++;

        if (marker == 0xD9)
            return frame_seen ? X1_UML_JPEG_HEADER_INVALID : X1_UML_JPEG_HEADER_NO_FRAME;
        if (marker == 0xD8 || marker == 0x01 || (marker >= 0xD0 && marker <= 0xD7))
            continue;
        if (limit - pos < 2)
            return X1_UML_JPEG_HEADER_INVALID;
        length = (uint16_t)(((uint16_t)data[pos] << 8) | data[pos + 1]);
        if (length < 2 || (size_t)length > limit - pos)
            return X1_UML_JPEG_HEADER_INVALID;
        segment_end = pos + length;

        if (x1_uml_is_sof_marker(marker)) {
            /* The Episode I decoder assumes a single three-component baseline SOF0 frame. */
            if (frame_seen || marker != 0xC0 || length != 17 || data[pos + 7] != 3)
                return X1_UML_JPEG_HEADER_INVALID;
            height = (uint16_t)(((uint16_t)data[pos + 3] << 8) | data[pos + 4]);
            width = (uint16_t)(((uint16_t)data[pos + 5] << 8) | data[pos + 6]);
            sampling = data[pos + 9];
            if (width == 0 || height == 0)
                return X1_UML_JPEG_HEADER_INVALID;
            frame_seen = 1;
        } else if (marker == 0xDD) {
            if (length != 4)
                return X1_UML_JPEG_HEADER_INVALID;
            restart_interval = (uint16_t)(((uint16_t)data[pos + 2] << 8) | data[pos + 3]);
        }

        if (marker == 0xDA) {
            /* StartOfScan() advances exactly 12 bytes and decodes Y, Cb and Cr. */
            if (!frame_seen || length != 12 || data[pos + 2] != 3)
                return X1_UML_JPEG_HEADER_INVALID;
            if (width_out != NULL) *width_out = width;
            if (height_out != NULL) *height_out = height;
            if (scan_start_out != NULL) *scan_start_out = segment_end;
            if (sampling_out != NULL) *sampling_out = sampling;
            if (restart_interval_out != NULL) *restart_interval_out = restart_interval;
            return X1_UML_JPEG_HEADER_VALID;
        }
        pos = segment_end;
    }

    if (frame_seen || (marker_count >= 128 && pos < limit))
        return X1_UML_JPEG_HEADER_INVALID;
    return X1_UML_JPEG_HEADER_NO_FRAME;
}

/* Find EOI while skipping stuffed FF00 bytes and restart markers. */
static inline int x1_uml_jpeg_find_eoi(const uint8_t *data, size_t start, size_t limit, size_t *end_out) {
    size_t pos = start;
    if (data == NULL || start > limit)
        return 0;
    while (pos < limit) {
        size_t code_pos;
        uint8_t code;
        if (data[pos] != 0xFF) {
            pos++;
            continue;
        }
        code_pos = pos + 1;
        while (code_pos < limit && data[code_pos] == 0xFF)
            code_pos++;
        if (code_pos >= limit)
            return 0;
        code = data[code_pos];
        if (code == 0x00 || (code >= 0xD0 && code <= 0xD7)) {
            pos = code_pos + 1;
            continue;
        }
        if (code == 0xD9) {
            if (end_out != NULL) *end_out = code_pos + 1;
            return 1;
        }
        return 0;
    }
    return 0;
}

/* Return 1 for one candidate, 0 for none, and -1 for ambiguity. */
static inline int x1_uml_try_nearby_jpeg(const uint8_t *data, size_t file_size, size_t table_offset,
                                         X1UmlPictureSource *out) {
    size_t first, last, start;
    size_t found_offset = 0, found_end = 0;
    uint16_t found_width = 0, found_height = 0;
    unsigned int found = 0;

    if (file_size < 2 || table_offset > file_size - 2)
        return 0;
    first = table_offset > 16 ? table_offset - 16 : 0;
    last = file_size - 2 - table_offset < 16 ? file_size - 2 : table_offset + 16;
    for (start = first; start <= last; start++) {
        uint16_t width = 0, height = 0;
        size_t scan_start = 0, end = 0;
        if (start == table_offset || data[start] != 0xFF || data[start + 1] != 0xD8)
            continue;
        if (x1_uml_jpeg_header(data, file_size, start, &width, &height, &scan_start, NULL, NULL) !=
                X1_UML_JPEG_HEADER_VALID ||
            !x1_uml_jpeg_find_eoi(data, scan_start, file_size, &end))
            continue;
        if (++found > 1)
            return -1;
        found_offset = start;
        found_end = end;
        found_width = width;
        found_height = height;
    }
    if (found != 1)
        return 0;
    out->offset = found_offset;
    out->encoded_end = found_end;
    out->width = found_width;
    out->height = found_height;
    out->kind = X1_UML_PICTURE_SOURCE_NEARBY;
    return 1;
}

/* Verify the runtime's no-EOI convention: the complete MCU grid consumes an ordered
 * RST0.. sequence, and the first post-scan marker (RST0) is its accepted stop marker. */
static inline int x1_uml_jpeg_rst0_compatible(const uint8_t *data, size_t scan_start, size_t limit,
                                              uint16_t width, uint16_t height, uint8_t sampling,
                                              uint16_t restart_interval, size_t *end_out) {
    size_t pos = scan_start;
    size_t last_end = 0;
    unsigned int count = 0;
    unsigned int mcu_width;
    unsigned int mcu_height;
    unsigned int mcu_count;
    unsigned int expected;

    if (restart_interval == 0)
        return 0;
    if (sampling == 0x11) {
        mcu_width = 8;
        mcu_height = 8;
    } else if (sampling == 0x21) {
        mcu_width = 16;
        mcu_height = 8;
    } else if (sampling == 0x22) {
        mcu_width = 16;
        mcu_height = 16;
    } else {
        return 0;
    }
    while (pos < limit) {
        size_t code_pos;
        uint8_t code;
        if (data[pos] != 0xFF) {
            pos++;
            continue;
        }
        code_pos = pos + 1;
        while (code_pos < limit && data[code_pos] == 0xFF)
            code_pos++;
        if (code_pos >= limit)
            return 0;
        code = data[code_pos];
        if (code == 0x00) {
            pos = code_pos + 1;
            continue;
        }
        if (code >= 0xD0 && code <= 0xD7) {
            if (code != (uint8_t)(0xD0 + (count % 8)))
                return 0;
            count++;
            last_end = code_pos + 1;
            pos = code_pos + 1;
            continue;
        }
        return 0;
    }
    mcu_count = ((unsigned int)width + mcu_width - 1) / mcu_width;
    mcu_count *= ((unsigned int)height + mcu_height - 1) / mcu_height;
    expected = (mcu_count - 1) / restart_interval;
    if (expected == 0 || count != expected || last_end == 0)
        return 0;
    if (end_out != NULL)
        *end_out = last_end;
    return 1;
}

/* Find exactly one 48x48 JPEG wholly inside an APP13 segment payload. */
/* Return 1 for one candidate across all APP13 segments, 0 for none, and -1 for ambiguity. */
static inline int x1_uml_app13_thumbnail(const uint8_t *data, size_t file_size, size_t wrapper_start,
                                         X1UmlPictureSource *out) {
    size_t pos;
    unsigned int marker_count = 0, found = 0;
    X1UmlPictureSource selected = {0};

    if (wrapper_start > file_size || file_size - wrapper_start < 4 ||
        data[wrapper_start] != 0xFF || data[wrapper_start + 1] != 0xD8)
        return 0;
    pos = wrapper_start + 2;
    while (pos < file_size && marker_count < 64) {
        uint8_t marker;
        uint16_t length;
        size_t segment_end;
        if (data[pos] != 0xFF)
            break; /* The wrapper's contiguous marker sequence has ended. */
        while (pos < file_size && data[pos] == 0xFF)
            pos++;
        if (pos >= file_size)
            return 0;
        marker = data[pos++];
        marker_count++;
        if (marker == 0xDA || marker == 0xD9)
            return 0;
        if (marker == 0xD8 || marker == 0x01 || (marker >= 0xD0 && marker <= 0xD7))
            continue;
        if (file_size - pos < 2)
            return 0;
        length = (uint16_t)(((uint16_t)data[pos] << 8) | data[pos + 1]);
        if (length < 2 || (size_t)length > file_size - pos)
            return 0;
        segment_end = pos + length;
        if (marker == 0xED) {
            size_t candidate, payload_start = pos + 2;
            for (candidate = payload_start; candidate + 1 < segment_end; candidate++) {
                uint16_t width = 0, height = 0;
                size_t scan_start = 0, encoded_end = 0;
                if (data[candidate] != 0xFF || data[candidate + 1] != 0xD8)
                    continue;
                if (x1_uml_jpeg_header(data, segment_end, candidate, &width, &height, &scan_start, NULL, NULL) !=
                        X1_UML_JPEG_HEADER_VALID ||
                    width != 48 || height != 48 ||
                    !x1_uml_jpeg_find_eoi(data, scan_start, segment_end, &encoded_end))
                    continue;
                if (++found > 1)
                    return -1;
                selected.offset = candidate;
                selected.encoded_end = encoded_end;
                selected.width = width;
                selected.height = height;
                selected.kind = X1_UML_PICTURE_SOURCE_APP13;
            }
        }
        pos = segment_end;
    }
    if (marker_count >= 64 && pos < file_size && data[pos] == 0xFF)
        return 0;
    if (found != 1)
        return 0;
    *out = selected;
    return 1;
}

/* Return 1 for one matching wrapper, 0 for none, and -1 for ambiguity. */
static inline int x1_uml_try_app13_wrapper(const uint8_t *data, size_t file_size, size_t table_offset,
                                           X1UmlPictureSource *out) {
    size_t first, last, start;
    unsigned int found = 0;
    X1UmlPictureSource selected = {0};

    if (file_size < 2 || table_offset > file_size - 2)
        return 0;
    first = table_offset > 16 ? table_offset - 16 : 0;
    last = file_size - 2 - table_offset < 64 ? file_size - 2 : table_offset + 64;
    for (start = first; start <= last; start++) {
        X1UmlPictureSource candidate;
        int status;
        if (data[start] != 0xFF || data[start + 1] != 0xD8)
            continue;
        status = x1_uml_app13_thumbnail(data, file_size, start, &candidate);
        if (status < 0)
            return -1;
        if (status == 0)
            continue;
        if (++found > 1)
            return -1;
        selected = candidate;
    }
    if (found != 1)
        return 0;
    *out = selected;
    return 1;
}

/* Exact direct -> unique nearby standalone -> unique nested APP13 thumbnail. */
static inline int x1_uml_resolve_picture(const uint8_t *data, size_t file_size, size_t table_offset,
                                         X1UmlPictureSource *out) {
    uint16_t width = 0, height = 0, restart_interval = 0;
    uint8_t sampling = 0;
    size_t scan_start = 0, encoded_end = 0;
    X1UmlJpegHeaderStatus header_status;

    if (data == NULL || out == NULL || file_size < 2 || table_offset > file_size - 2)
        return 0;
    header_status = x1_uml_jpeg_header(data, file_size, table_offset, &width, &height, &scan_start, &sampling,
                                       &restart_interval);
    if (header_status == X1_UML_JPEG_HEADER_INVALID)
        return 0; /* A malformed/unsupported direct frame must not fall through to another source. */
    if (header_status == X1_UML_JPEG_HEADER_VALID) {
        if (!x1_uml_jpeg_find_eoi(data, scan_start, file_size, &encoded_end) &&
            !x1_uml_jpeg_rst0_compatible(data, scan_start, file_size, width, height, sampling,
                                         restart_interval, &encoded_end))
            return 0;
        out->offset = table_offset;
        out->encoded_end = encoded_end;
        out->width = width;
        out->height = height;
        out->kind = X1_UML_PICTURE_SOURCE_DIRECT;
        return 1;
    }
    {
        int nearby_status = x1_uml_try_nearby_jpeg(data, file_size, table_offset, out);
        if (nearby_status < 0)
            return 0;
        if (nearby_status > 0)
            return 1;
    }
    return x1_uml_try_app13_wrapper(data, file_size, table_offset, out) == 1;
}

#endif
