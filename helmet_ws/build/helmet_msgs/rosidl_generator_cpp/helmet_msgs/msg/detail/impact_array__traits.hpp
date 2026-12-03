// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from helmet_msgs:msg/ImpactArray.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "helmet_msgs/msg/impact_array.hpp"


#ifndef HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__TRAITS_HPP_
#define HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "helmet_msgs/msg/detail/impact_array__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__traits.hpp"
// Member 'impacts'
#include "helmet_msgs/msg/detail/impact__traits.hpp"

namespace helmet_msgs
{

namespace msg
{

inline void to_flow_style_yaml(
  const ImpactArray & msg,
  std::ostream & out)
{
  out << "{";
  // member: header
  {
    out << "header: ";
    to_flow_style_yaml(msg.header, out);
    out << ", ";
  }

  // member: impacts
  {
    if (msg.impacts.size() == 0) {
      out << "impacts: []";
    } else {
      out << "impacts: [";
      size_t pending_items = msg.impacts.size();
      for (auto item : msg.impacts) {
        to_flow_style_yaml(item, out);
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
  const ImpactArray & msg,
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

  // member: impacts
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.impacts.size() == 0) {
      out << "impacts: []\n";
    } else {
      out << "impacts:\n";
      for (auto item : msg.impacts) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "-\n";
        to_block_style_yaml(item, out, indentation + 2);
      }
    }
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ImpactArray & msg, bool use_flow_style = false)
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
  const helmet_msgs::msg::ImpactArray & msg,
  std::ostream & out, size_t indentation = 0)
{
  helmet_msgs::msg::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use helmet_msgs::msg::to_yaml() instead")]]
inline std::string to_yaml(const helmet_msgs::msg::ImpactArray & msg)
{
  return helmet_msgs::msg::to_yaml(msg);
}

template<>
inline const char * data_type<helmet_msgs::msg::ImpactArray>()
{
  return "helmet_msgs::msg::ImpactArray";
}

template<>
inline const char * name<helmet_msgs::msg::ImpactArray>()
{
  return "helmet_msgs/msg/ImpactArray";
}

template<>
struct has_fixed_size<helmet_msgs::msg::ImpactArray>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<helmet_msgs::msg::ImpactArray>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<helmet_msgs::msg::ImpactArray>
  : std::true_type {};

}  // namespace rosidl_generator_traits

#endif  // HELMET_MSGS__MSG__DETAIL__IMPACT_ARRAY__TRAITS_HPP_
