#include <string.h>

#include "py/mpconfig.h"
#include "shared/tinyusb/mp_usbd.h"

#if MICROPY_HW_USB_MSC_EXTERNAL && CFG_TUD_MSC

#define DRIVE_SECTOR_SIZE (4096)

__asm__ (
    ".section .rodata.drive_image, \"a\"\n"
    ".balign 4\n"
    ".global drive_image\n"
    "drive_image:\n"
    ".incbin \"" DRIVE_IMAGE "\"\n"
    ".global drive_image_end\n"
    "drive_image_end:\n"
    ".previous\n"
    );

extern const uint8_t drive_image[];
extern const uint8_t drive_image_end[];

static bool drive_ejected = false;

static void drive_copy_string(uint8_t *destination, const char *source, size_t size) {
    memset(destination, ' ', size);
    memcpy(destination, source, TU_MIN(strlen(source), size));
}

void tud_msc_inquiry_cb(uint8_t lun, uint8_t vendor_id[8], uint8_t product_id[16], uint8_t product_rev[4]) {
    drive_copy_string(vendor_id, MICROPY_HW_USB_MSC_INQUIRY_VENDOR_STRING, 8);
    drive_copy_string(product_id, MICROPY_HW_USB_MSC_INQUIRY_PRODUCT_STRING, 16);
    drive_copy_string(product_rev, MICROPY_HW_USB_MSC_INQUIRY_REVISION_STRING, 4);
}

bool tud_msc_test_unit_ready_cb(uint8_t lun) {
    if (drive_ejected) {
        tud_msc_set_sense(lun, SCSI_SENSE_NOT_READY, 0x3a, 0x00);
        return false;
    }
    return true;
}

void tud_msc_capacity_cb(uint8_t lun, uint32_t *block_count, uint16_t *block_size) {
    *block_size = DRIVE_SECTOR_SIZE;
    *block_count = DRIVE_SECTORS;
}

bool tud_msc_start_stop_cb(uint8_t lun, uint8_t power_condition, bool start, bool load_eject) {
    if (load_eject) {
        drive_ejected = !start;
    }
    return true;
}

void tud_umount_cb(void) {
    drive_ejected = false;
}

bool tud_msc_is_writable_cb(uint8_t lun) {
    return false;
}

int32_t tud_msc_read10_cb(uint8_t lun, uint32_t lba, uint32_t offset, void *buffer, uint32_t bufsize) {
    size_t image_size = drive_image_end - drive_image;
    size_t start = (size_t)lba * DRIVE_SECTOR_SIZE + offset;
    size_t available = start < image_size ? TU_MIN(bufsize, image_size - start) : 0;
    memcpy(buffer, drive_image + start, available);
    memset((uint8_t *)buffer + available, 0, bufsize - available);
    return bufsize;
}

int32_t tud_msc_write10_cb(uint8_t lun, uint32_t lba, uint32_t offset, uint8_t *buffer, uint32_t bufsize) {
    tud_msc_set_sense(lun, SCSI_SENSE_DATA_PROTECT, 0x27, 0x00);
    return -1;
}

int32_t tud_msc_scsi_cb(uint8_t lun, uint8_t const scsi_cmd[16], void *buffer, uint16_t bufsize) {
    if (scsi_cmd[0] == SCSI_CMD_PREVENT_ALLOW_MEDIUM_REMOVAL) {
        return 0;
    }
    tud_msc_set_sense(lun, SCSI_SENSE_ILLEGAL_REQUEST, 0x20, 0x00);
    return -1;
}

#endif
