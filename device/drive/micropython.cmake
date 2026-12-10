add_library(usermod_drive INTERFACE)

target_sources(usermod_drive INTERFACE
    ${CMAKE_CURRENT_LIST_DIR}/drive.c
)

target_link_libraries(usermod INTERFACE usermod_drive)

set(BADGEWARE_DRIVE_SOURCE ${CMAKE_CURRENT_LIST_DIR}/drive.c)
get_filename_component(BADGEWARE_DRIVE_ROOT ${CMAKE_CURRENT_LIST_DIR}/../.. REALPATH)

function(badgeware_drive)
    cmake_parse_arguments(DRIVE "" "BOARD;LABEL;VERSION;SECTORS" "MANIFESTS" ${ARGN})
    if(NOT DRIVE_LABEL)
        string(TOUPPER "${DRIVE_BOARD}" DRIVE_LABEL)
    endif()
    if(NOT DRIVE_SECTORS)
        set(DRIVE_SECTORS 256)
    endif()
    if(NOT FFSMAKE)
        set(FFSMAKE "${PIMORONI_TOOLS_DIR}/ffsmake/build/ffsmake")
    endif()
    if(NOT EXISTS "${FFSMAKE}")
        message(FATAL_ERROR "drive: ffsmake not found at ${FFSMAKE}. Build it, or set FFSMAKE.")
    endif()
    if(NOT Python_EXECUTABLE)
        find_package(Python COMPONENTS Interpreter REQUIRED)
    endif()

    set(staging "${CMAKE_BINARY_DIR}/drive")
    set(image "${CMAKE_BINARY_DIR}/drive.img")
    set(manifests "${BADGEWARE_DRIVE_ROOT}/drive/manifest.txt" ${DRIVE_MANIFESTS})

    add_custom_command(
        OUTPUT "${image}"
        COMMAND ${Python_EXECUTABLE} "${BADGEWARE_DRIVE_ROOT}/tools/drive.py" ${DRIVE_BOARD}
            --version "${DRIVE_VERSION}" --output "${staging}" --depfile "${image}.d" --target "${image}" ${manifests}
        COMMAND "${FFSMAKE}" --label=${DRIVE_LABEL} --sector-count=${DRIVE_SECTORS} --force --quiet
            --directory "${staging}" --output "${image}"
        DEPFILE "${image}.d"
        COMMENT "drive: Packing ${staging} into ${image}"
        VERBATIM
    )
    add_custom_target(badgeware_drive_image DEPENDS "${image}")

    set_source_files_properties(${BADGEWARE_DRIVE_SOURCE} PROPERTIES OBJECT_DEPENDS "${image}")
    target_compile_definitions(usermod_drive INTERFACE
        DRIVE_IMAGE="${image}"
        DRIVE_SECTORS=${DRIVE_SECTORS}
    )
endfunction()
