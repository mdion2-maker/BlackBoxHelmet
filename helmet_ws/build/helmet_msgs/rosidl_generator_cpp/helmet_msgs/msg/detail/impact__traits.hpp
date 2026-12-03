// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from helmet_msgs:msg/Impact.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT__TRAITS_HPP_
#define HELMET_MSGS__MSG__DETAIL__IMPACT__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "helmet_msgs/msg/detail/impact__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'location'
#include "geometry_msgs/msg/detail/point__traits.hpp"
// Member 'direction'
#include "geometry_msgs/msg/detail/vector3__traits.hpp"

namespace helmet_msgs
{

namespace msg
{

inline void to_flow_style_yaml(
  const Impact & msg,
  std::ostream & out)
{
  out << "{";
  // member: id
  {
    out << "id: ";
    rosidl_generator_traits::value_to_yaml(msg.id, out);
    out << ", ";
  }

  // member: location
  {
    out << "location: ";
    to_flow_style_yaml(msg.location, out);
    out << ", ";
  }

  // member: direction
  {
    out << "direction: ";
    to_flow_style_yaml(msg.direction, out);
    out << ", ";
  }

  // member: magnitude_n
  {
    out << "magnitude_n: ";
    rosidl_generator_traits::value_to_yaml(msg.magnitude_n, out);
    out << ", ";
  }

  // member: normal_n
  {
    out << "normal_n: ";
    rosidl_generator_traits::value_to_yaml(msg.normal_n, out);
    out << ", ";
  }

  // member: tangential_n
  {
    out << "tangential_n: ";
    rosidl_generator_traits::value_to_yaml(msg.tangential_n, out);
    out << ", ";
  }

  // member: peak_pressure_kpa
  {
    out << "peak_pressure_kpa: ";
    rosidl_generator_traits::value_to_yaml(msg.peak_pressure_kpa, out);
    out << ", ";
  }

  // member: sensor_ids
  {
    if (msg.sensor_ids.size() == 0) {
      out << "sensor_ids: []";
    } else {
      out << "sensor_ids: [";
      size_t pending_items = msg.sensor_ids.size();
      for (auto item : msg.sensor_ids) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const Impact & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "id: ";
    rosidl_generator_traits::value_to_yaml(msg.id, out);
    out << "\n";
  }

  // member: location
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "location:\n";
    to_block_style_yaml(msg.location, out, indentation + 2);
  }

  // member: direction
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "direction:\n";
    to_block_style_yaml(msg.direction, out, indentation + 2);
  }

  // member: magnitude_n
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "magnitude_n: ";
    rosidl_generator_traits::value_to_yaml(msg.magnitude_n, out);
    out << "\n";
  }

  // member: normal_n
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "normal_n: ";
    rosidl_generator_traits::value_to_yaml(msg.normal_n, out);
    out << "\n";
  }

  // member: tangential_n
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "tangential_n: ";
    rosidl_generator_traits::value_to_yaml(msg.tangential_n, out);
    out << "\n";
  }

  // member: peak_pressure_kpa
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "peak_pressure_kpa: ";
    rosidl_generator_traits::value_to_yaml(msg.peak_pressure_kpa, out);
    out << "\n";
  }

  // member: sensor_ids
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.sensor_ids.size() == 0) {
      out << "sensor_ids: []\n";
    } else {
      out << "sensor_ids:\n";
      for (auto item : msg.sensor_ids) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const Impact & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace msg

}  // namespace helmet_msgs

namespace rosidl_generator_traits
{

[[deprecated("use helmet_msgs::msg::to_block_style_yaml() instead")]]
inline void to_yaml(
  const helmet_msgs::msg::Impact & msg,
  std::ostream & out, size_t indentation = 0)
{
  helmet_msgs::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use helmet_msgs::msg::to_yaml() instead")]]
inline std::string to_yaml(const helmet_msgs::msg::Impact & msg)
{
  return helmet_msgs::msg::to_yaml(msg);
}

template<>
inline const char * data_type<helmet_msgs::msg::Impact>()
{
  return "helmet_msgs::msg::Impact";
}

template<>
inline const char * name<helmet_msgs::msg::Impact>()
{
  return "helmet_msgs/msg/Impact";
}

template<>
struct has_fixed_size<helmet_msgs::msg::Impact>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<helmet_msgs::msg::Impact>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<helmet_msgs::msg::Impact>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT__TRAITS_HPP_
