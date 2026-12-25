# The exact same frontend is hosted by GitHub Pages and embedded into the ESP32.
set(WEB_DIR ${CMAKE_CURRENT_LIST_DIR}/../../docs/ground-station)
set(ASSETS index.html app.js model.js sw.js manifest.json icon.svg)
set(EMBEDDED "")
foreach(asset IN LISTS ASSETS)
    configure_file("${WEB_DIR}/${asset}" "${CMAKE_CURRENT_BINARY_DIR}/${asset}" COPYONLY)
    list(APPEND EMBEDDED "${CMAKE_CURRENT_BINARY_DIR}/${asset}")
endforeach()
idf_component_register(SRCS "main.c" "core/supervisor.c" "core/flight_computer.c" "core/receiver_diag.c" INCLUDE_DIRS "." "core"
    REQUIRES esp_wifi esp_event esp_netif esp_http_server esp_timer nvs_flash esp_driver_i2c esp_driver_gpio esp_driver_uart spiffs json lwip
    EMBED_TXTFILES ${EMBEDDED})
