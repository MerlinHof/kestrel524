cmake_minimum_required(VERSION 3.16)
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(kestrel_ground)
spiffs_create_partition_image(storage data)
