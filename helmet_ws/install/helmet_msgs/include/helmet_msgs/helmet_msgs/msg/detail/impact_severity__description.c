// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from helmet_msgs:msg/ImpactSeverity.idl
// generated code does not contain a copyright notice

#include "helmet_msgs/msg/detail/impact_severity__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_helmet_msgs
const rosidl_type_hash_t *
helmet_msgs__msg__ImpactSeverity__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x85, 0xdf, 0x1a, 0x3e, 0x62, 0x27, 0x8b, 0x8f,
      0x22, 0x3e, 0x37, 0x8b, 0xcd, 0x28, 0xc4, 0xd9,
      0xcf, 0xbf, 0xd1, 0x2e, 0x60, 0x74, 0x05, 0xcb,
      0x14, 0xf6, 0xcc, 0x17, 0x61, 0x83, 0x02, 0x62,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types
#include "builtin_interfaces/msg/detail/time__functions.h"
#include "std_msgs/msg/detail/header__functions.h"

// Hashes for external referenced types
#ifndef NDEBUG
static const rosidl_type_hash_t builtin_interfaces__msg__Time__EXPECTED_HASH = {1, {
    0xb1, 0x06, 0x23, 0x5e, 0x25, 0xa4, 0xc5, 0xed,
    0x35, 0x09, 0x8a, 0xa0, 0xa6, 0x1a, 0x3e, 0xe9,
    0xc9, 0xb1, 0x8d, 0x19, 0x7f, 0x39, 0x8b, 0x0e,
    0x42, 0x06, 0xce, 0xa9, 0xac, 0xf9, 0xc1, 0x97,
  }};
static const rosidl_type_hash_t std_msgs__msg__Header__EXPECTED_HASH = {1, {
    0xf4, 0x9f, 0xb3, 0xae, 0x2c, 0xf0, 0x70, 0xf7,
    0x93, 0x64, 0x5f, 0xf7, 0x49, 0x68, 0x3a, 0xc6,
    0xb0, 0x62, 0x03, 0xe4, 0x1c, 0x89, 0x1e, 0x17,
    0x70, 0x1b, 0x1c, 0xb5, 0x97, 0xce, 0x6a, 0x01,
  }};
#endif

static char helmet_msgs__msg__ImpactSeverity__TYPE_NAME[] = "helmet_msgs/msg/ImpactSeverity";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char std_msgs__msg__Header__TYPE_NAME[] = "std_msgs/msg/Header";

// Define type names, field names, and default values
static char helmet_msgs__msg__ImpactSeverity__FIELD_NAME__header[] = "header";
static char helmet_msgs__msg__ImpactSeverity__FIELD_NAME__num_impacts[] = "num_impacts";
static char helmet_msgs__msg__ImpactSeverity__FIELD_NAME__peak_linear_g[] = "peak_linear_g";
static char helmet_msgs__msg__ImpactSeverity__FIELD_NAME__peak_rot_accel_rad_s2[] = "peak_rot_accel_rad_s2";
static char helmet_msgs__msg__ImpactSeverity__FIELD_NAME__hic15[] = "hic15";
static char helmet_msgs__msg__ImpactSeverity__FIELD_NAME__severity_index[] = "severity_index";
static char helmet_msgs__msg__ImpactSeverity__FIELD_NAME__bric[] = "bric";
static char helmet_msgs__msg__ImpactSeverity__FIELD_NAME__icp_coup_kpa[] = "icp_coup_kpa";
static char helmet_msgs__msg__ImpactSeverity__FIELD_NAME__severity_class[] = "severity_class";

static rosidl_runtime_c__type_description__Field helmet_msgs__msg__ImpactSeverity__FIELDS[] = {
  {
    {helmet_msgs__msg__ImpactSeverity__FIELD_NAME__header, 6, 6},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {std_msgs__msg__Header__TYPE_NAME, 19, 19},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__ImpactSeverity__FIELD_NAME__num_impacts, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__ImpactSeverity__FIELD_NAME__peak_linear_g, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__ImpactSeverity__FIELD_NAME__peak_rot_accel_rad_s2, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__ImpactSeverity__FIELD_NAME__hic15, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__ImpactSeverity__FIELD_NAME__severity_index, 14, 14},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__ImpactSeverity__FIELD_NAME__bric, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__ImpactSeverity__FIELD_NAME__icp_coup_kpa, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {helmet_msgs__msg__ImpactSeverity__FIELD_NAME__severity_class, 14, 14},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription helmet_msgs__msg__ImpactSeverity__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {std_msgs__msg__Header__TYPE_NAME, 19, 19},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
helmet_msgs__msg__ImpactSeverity__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {helmet_msgs__msg__ImpactSeverity__TYPE_NAME, 30, 30},
      {helmet_msgs__msg__ImpactSeverity__FIELDS, 9, 9},
    },
    {helmet_msgs__msg__ImpactSeverity__REFERENCED_TYPE_DESCRIPTIONS, 2, 2},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&std_msgs__msg__Header__EXPECTED_HASH, std_msgs__msg__Header__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[1].fields = std_msgs__msg__Header__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "# Head-injury summary computed from the IMU over a recent window.\n"
  "std_msgs/Header header\n"
  "uint8 num_impacts       # impacts in the latest ImpactArray\n"
  "float32 peak_linear_g   # peak linear acceleration magnitude (gravity removed), g\n"
  "float32 peak_rot_accel_rad_s2  # peak angular acceleration magnitude, rad/s^2\n"
  "float32 hic15           # Head Injury Criterion with a 15 ms maximum window\n"
  "float32 severity_index  # Gadd Severity Index, integral of a^2.5 dt\n"
  "float32 bric            # Brain Injury Criterion from angular velocity (rotation)\n"
  "float32 icp_coup_kpa    # estimated coup intracranial (hydrostatic) pressure, kPa\n"
  "                        # (at the head point under the strongest impact)\n"
  "uint8 severity_class    # 0 none, 1 minor, 2 moderate, 3 severe (worst of all metrics)\n"
  "\n"
  "uint8 SEVERITY_NONE=0\n"
  "uint8 SEVERITY_MINOR=1\n"
  "uint8 SEVERITY_MODERATE=2\n"
  "uint8 SEVERITY_SEVERE=3";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
helmet_msgs__msg__ImpactSeverity__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {helmet_msgs__msg__ImpactSeverity__TYPE_NAME, 30, 30},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 873, 873},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
helmet_msgs__msg__ImpactSeverity__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[3];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 3, 3};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *helmet_msgs__msg__ImpactSeverity__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *std_msgs__msg__Header__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
