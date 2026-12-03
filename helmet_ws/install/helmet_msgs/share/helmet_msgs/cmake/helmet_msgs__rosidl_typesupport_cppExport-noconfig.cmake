#----------------------------------------------------------------
# Generated CMake target import file.
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "helmet_msgs::helmet_msgs__rosidl_typesupport_cpp" for configuration ""
set_property(TARGET helmet_msgs::helmet_msgs__rosidl_typesupport_cpp APPEND PROPERTY IMPORTED_CONFIGURATIONS NOCONFIG)
set_target_properties(helmet_msgs::helmet_msgs__rosidl_typesupport_cpp PROPERTIES
  IMPORTED_LINK_DEPENDENT_LIBRARIES_NOCONFIG "rosidl_runtime_c::rosidl_runtime_c;rosidl_typesupport_cpp::rosidl_typesupport_cpp;rosidl_typesupport_c::rosidl_typesupport_c"
  IMPORTED_LOCATION_NOCONFIG "${_IMPORT_PREFIX}/lib/libhelmet_msgs__rosidl_typesupport_cpp.so"
  IMPORTED_SONAME_NOCONFIG "libhelmet_msgs__rosidl_typesupport_cpp.so"
  )

list(APPEND _cmake_import_check_targets helmet_msgs::helmet_msgs__rosidl_typesupport_cpp )
list(APPEND _cmake_import_check_files_for_helmet_msgs::helmet_msgs__rosidl_typesupport_cpp "${_IMPORT_PREFIX}/lib/libhelmet_msgs__rosidl_typesupport_cpp.so" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
