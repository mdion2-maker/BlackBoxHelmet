// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from helmet_msgs:msg/Impact.idl
// generated code does not contain a copyright notice

#include "helmet_msgs/msg/detail/impact__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_helmet_msgs
const rosidl_type_hash_t *
helmet_msgs__msg__Impact__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xfa, 0x17, 0x0f, 0x2b, 0x80, 0xed, 0x30, 0x5d,
      0x1b, 0x05, 0x3a, 0x5e, 0x6b, 0x0c, 0x10, 0xd7,
      0x70, 0xdc, 0x53, 0x99, 0x59, 0xb2, 0xe4, 0x1e,
      0x95, 0x3b, 0x1d, 0x62, 0x62, 0x59, 0x7d, 0xda,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types
#include "geometry_msgs/msg/detail/vector3__functions.h"
#include "geometry_msgs/msg/detail/point__functions.h"

// Hashes for external referenced types
#ifndef NDEBUG
static const rosidl_type_hash_t geometry_msgs__msg__Point__EXPECTED_HASH = {1, {
    0x69, 0x63, 0x08, 0x48, 0x42, 0xa9, 0xb0, 0x44,
    0x94, 0xd6, 0xb2, 0x94, 0x1d, 0x11, 0x44, 0x47,
    0x08, 0xd8, 0x92, 0xda, 0x2f, 0x4b, 0x09, 0x84,
    0x3b, 0x9c, 0x43, 0xf4, 0x2a, 0x7f, 0x68, 0x81,
  }};
static const rosidl_type_hash_t geometry_msgs__msg__Vector3__EXPECTED_HASH = {1, {
    0xcc, 0x12, 0xfe, 0x83, 0xe4, 0xc0, 0x27, 0x19,
    0xf1, 0xce, 0x80, 0x70, 0xbf, 0xd1, 0x4a, 0xec,
    0xd4, 0x0f, 0x75, 0xa9, 0x66, 0x96, 0xa6, 0x7a,
    0x2a, 0x1f, 0x37, 0xf7, 0xdb, 0xb0, 0x76, 0x5d,
  }};
#endif

static char helmet_msgs__msg__Impact__TYPE_NAME[] = "helmet_msgs/msg/Impact";
static char geometry_msgs__msg__Point__TYPE_NAME[] = "geometry_msgs/msg/Point";
static char geometry_msgs__msg__Vector3__TYPE_NAME[] = "geometry_msgs/msg/Vector3";

// Define type names, field names, and default values
static char helmet_msgs__msg__Impact__FIELD_NAME__id[] = "id";
static char helmet_msgs__msg__Impact__FIELD_NAME__location[] = "location";
static char helmet_msgs__msg__Impact__FIELD_NAME__direction[] = "direction";
static char helmet_msgs__msg__Impact__FIELD_NAME__magnitude_n[] = "magnitude_n";
static char helmet_msgs__msg__Impact__FIELD_NAME__normal_n[] = "normal_n";
static char helmet_msgs__msg__Impact__FIELD_NAME__tangential_n[] = "tangential_n";
static char helmet_msgs__msg__Impact__FIELD_NAME__peak_pressure_kpa[] = "peak_pressure_kpa";
static char helmet_msgs__msg__Impact__FIELD_NAME__sensor_ids[] = "sensor_ids";

static rosidl_runtime_c__type_description__Field helmet_msgs__msg__Impact__FIELDS[] = {
  {
    {helmet_msgs__msg__Impact__FIELD_NAME__id, 2, 2},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__Impact__FIELD_NAME__location, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {geometry_msgs__msg__Point__TYPE_NAME, 23, 23},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__Impact__FIELD_NAME__direction, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {geometry_msgs__msg__Vector3__TYPE_NAME, 25, 25},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__Impact__FIELD_NAME__magnitude_n, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__Impact__FIELD_NAME__normal_n, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__Impact__FIELD_NAME__tangential_n, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__Impact__FIELD_NAME__peak_pressure_kpa, 17, 17},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__Impact__FIELD_NAME__sensor_ids, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8_UNBOUNDED_SEQUENCE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription helmet_msgs__msg__Impact__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {geometry_msgs__msg__Point__TYPE_NAME, 23, 23},
    {NULL, 0, 0},
  },
  {
    {geometry_msgs__msg__Vector3__TYPE_NAME, 25, 25},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
helmet_msgs__msg__Impact__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {helmet_msgs__msg__Impact__TYPE_NAME, 22, 22},
      {helmet_msgs__msg__Impact__FIELDS, 8, 8},
    },
    {helmet_msgs__msg__Impact__REFERENCED_TYPE_DESCRIPTIONS, 2, 2},
  };
  if (!constructed) {
    assert(0 == memcmp(&geometry_msgs__msg__Point__EXPECTED_HASH, geometry_msgs__msg__Point__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = geometry_msgs__msg__Point__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&geometry_msgs__msg__Vector3__EXPECTED_HASH, geometry_msgs__msg__Vector3__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[1].fields = geometry_msgs__msg__Vector3__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "# A single impact found by clustering neighbouring active pressure sensors.\n"
  "uint8 id                         # stays the same across frames while the impact lasts\n"
  "geometry_msgs/Point location     # pressure-weighted centroid, helmet frame (origin = head center), m\n"
  "geometry_msgs/Vector3 direction  # unit vector of the total applied force, world frame\n"
  "float64 magnitude_n              # total force, N = |normal + tangential|\n"
  "float64 normal_n                 # normal force from the pressure array, N (sum of pressure * area)\n"
  "float64 tangential_n             # tangential (friction) force from gyro torque, N (Fuss et al. 2024);\n"
  "                                 # 0 when more than one impact is active\n"
  "float32 peak_pressure_kpa        # highest single-sensor reading in the cluster\n"
  "uint8[] sensor_ids               # sensors that make up this impact";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
helmet_msgs__msg__Impact__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {helmet_msgs__msg__Impact__TYPE_NAME, 22, 22},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 850, 850},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
helmet_msgs__msg__Impact__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[3];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 3, 3};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *helmet_msgs__msg__Impact__get_individual_type_description_source(NULL),
    sources[1] = *geometry_msgs__msg__Point__get_individual_type_description_source(NULL);
    sources[2] = *geometry_msgs__msg__Vector3__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
