// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from helmet_msgs:msg/ImpactSeverity.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact_severity.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__TRAITS_HPP_
#define HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "helmet_msgs/msg/detail/impact_severity__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__traits.hpp"

namespace helmet_msgs
{

namespace msg
{

inline void to_flow_style_yaml(
  const ImpactSeverity & msg,
  std::ostream & out)
{
  out << "{";
  // member: header
  {
    out << "header: ";
    to_flow_style_yaml(msg.header, out);
    out << ", ";
  }

  // member: num_impacts
  {
    out << "num_impacts: ";
    rosidl_generator_traits::value_to_yaml(msg.num_impacts, out);
    out << ", ";
  }

  // member: peak_linear_g
  {
    out << "peak_linear_g: ";
    rosidl_generator_traits::value_to_yaml(msg.peak_linear_g, out);
    out << ", ";
  }

  // member: peak_rot_accel_rad_s2
  {
    out << "peak_rot_accel_rad_s2: ";
    rosidl_generator_traits::value_to_yaml(msg.peak_rot_accel_rad_s2, out);
    out << ", ";
  }

  // member: hic15
  {
    out << "hic15: ";
    rosidl_generator_traits::value_to_yaml(msg.hic15, out);
    out << ", ";
  }

  // member: severity_index
  {
    out << "severity_index: ";
    rosidl_generator_traits::value_to_yaml(msg.severity_index, out);
    out << ", ";
  }

  // member: bric
  {
    out << "bric: ";
    rosidl_generator_traits::value_to_yaml(msg.bric, out);
    out << ", ";
  }

  // member: icp_coup_kpa
  {
    out << "icp_coup_kpa: ";
    rosidl_generator_traits::value_to_yaml(msg.icp_coup_kpa, out);
    out << ", ";
  }

  // member: severity_class
  {
    out << "severity_class: ";
    rosidl_generator_traits::value_to_yaml(msg.severity_class, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ImpactSeverity & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: header
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "header:\n";
    to_block_style_yaml(msg.header, out, indentation + 2);
  }

  // member: num_impacts
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "num_impacts: ";
    rosidl_generator_traits::value_to_yaml(msg.num_impacts, out);
    out << "\n";
  }

  // member: peak_linear_g
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "peak_linear_g: ";
    rosidl_generator_traits::value_to_yaml(msg.peak_linear_g, out);
    out << "\n";
  }

  // member: peak_rot_accel_rad_s2
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "peak_rot_accel_rad_s2: ";
    rosidl_generator_traits::value_to_yaml(msg.peak_rot_accel_rad_s2, out);
    out << "\n";
  }

  // member: hic15
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "hic15: ";
    rosidl_generator_traits::value_to_yaml(msg.hic15, out);
    out << "\n";
  }

  // member: severity_index
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "severity_index: ";
    rosidl_generator_traits::value_to_yaml(msg.severity_index, out);
    out << "\n";
  }

  // member: bric
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "bric: ";
    rosidl_generator_traits::value_to_yaml(msg.bric, out);
    out << "\n";
  }

  // member: icp_coup_kpa
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "icp_coup_kpa: ";
    rosidl_generator_traits::value_to_yaml(msg.icp_coup_kpa, out);
    out << "\n";
  }

  // member: severity_class
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "severity_class: ";
    rosidl_generator_traits::value_to_yaml(msg.severity_class, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ImpactSeverity & msg, bool use_flow_style = false)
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
  const helmet_msgs::msg::ImpactSeverity & msg,
  std::ostream & out, size_t indentation = 0)
{
  helmet_msgs::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use helmet_msgs::msg::to_yaml() instead")]]
inline std::string to_yaml(const helmet_msgs::msg::ImpactSeverity & msg)
{
  return helmet_msgs::msg::to_yaml(msg);
}

template<>
inline const char * data_type<helmet_msgs::msg::ImpactSeverity>()
{
  return "helmet_msgs::msg::ImpactSeverity";
}

template<>
inline const char * name<helmet_msgs::msg::ImpactSeverity>()
{
  return "helmet_msgs/msg/ImpactSeverity";
}

template<>
struct has_fixed_size<helmet_msgs::msg::ImpactSeverity>
  : std::integral_constant<bool, has_fixed_size<std_msgs::msg::Header>::value> {};

template<>
struct has_bounded_size<helmet_msgs::msg::ImpactSeverity>
  : std::integral_constant<bool, has_bounded_size<std_msgs::msg::Header>::value> {};

template<>
struct is_message<helmet_msgs::msg::ImpactSeverity>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT_SEVERITY__TRAITS_HPP_
