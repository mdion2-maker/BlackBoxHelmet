#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};


#[link(name = "helmet_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__helmet_msgs__msg__PressureArray() -> *const std::ffi::c_void;
}

#[link(name = "helmet_msgs__rosidl_generator_c")]
extern "C" {
    fn helmet_msgs__msg__PressureArray__init(msg: *mut PressureArray) -> bool;
    fn helmet_msgs__msg__PressureArray__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<PressureArray>, size: usize) -> bool;
    fn helmet_msgs__msg__PressureArray__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<PressureArray>);
    fn helmet_msgs__msg__PressureArray__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<PressureArray>, out_seq: *mut rosidl_runtime_rs::Sequence<PressureArray>) -> bool;
}

// Corresponds to helmet_msgs__msg__PressureArray
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]

/// One sample of every pressure sensor on the helmet shell.
/// pressure_kpa is the reading from sensor ID i, as defined in
/// helmet_impact/config/sensor_layout.yaml.

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct PressureArray {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::rmw::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub pressure_kpa: rosidl_runtime_rs::Sequence<f32>,

}



impl Default for PressureArray {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !helmet_msgs__msg__PressureArray__init(&mut msg as *mut _) {
        panic!("Call to helmet_msgs__msg__PressureArray__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for PressureArray {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__PressureArray__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__PressureArray__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__PressureArray__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for PressureArray {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for PressureArray where Self: Sized {
  const TYPE_NAME: &'static str = "helmet_msgs/msg/PressureArray";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__helmet_msgs__msg__PressureArray() }
  }
}


#[link(name = "helmet_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__helmet_msgs__msg__Impact() -> *const std::ffi::c_void;
}

#[link(name = "helmet_msgs__rosidl_generator_c")]
extern "C" {
    fn helmet_msgs__msg__Impact__init(msg: *mut Impact) -> bool;
    fn helmet_msgs__msg__Impact__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<Impact>, size: usize) -> bool;
    fn helmet_msgs__msg__Impact__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<Impact>);
    fn helmet_msgs__msg__Impact__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<Impact>, out_seq: *mut rosidl_runtime_rs::Sequence<Impact>) -> bool;
}

// Corresponds to helmet_msgs__msg__Impact
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]

/// A single impact found by clustering neighbouring active pressure sensors.

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct Impact {
    /// stays the same across frames while the impact lasts
    pub id: u8,

    /// pressure-weighted centroid, helmet frame (origin = head center), m
    pub location: geometry_msgs::msg::rmw::Point,

    /// unit vector of the total applied force, world frame
    pub direction: geometry_msgs::msg::rmw::Vector3,

    /// total force, N = |normal + tangential|
    pub magnitude_n: f64,

    /// normal force from the pressure array, N (sum of pressure * area)
    pub normal_n: f64,

    /// tangential (friction) force from gyro torque, N (Fuss et al. 2024);
    /// 0 when more than one impact is active
    pub tangential_n: f64,

    /// highest single-sensor reading in the cluster
    pub peak_pressure_kpa: f32,

    /// sensors that make up this impact
    pub sensor_ids: rosidl_runtime_rs::Sequence<u8>,

}



impl Default for Impact {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !helmet_msgs__msg__Impact__init(&mut msg as *mut _) {
        panic!("Call to helmet_msgs__msg__Impact__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for Impact {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__Impact__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__Impact__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__Impact__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for Impact {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for Impact where Self: Sized {
  const TYPE_NAME: &'static str = "helmet_msgs/msg/Impact";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__helmet_msgs__msg__Impact() }
  }
}


#[link(name = "helmet_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__helmet_msgs__msg__ImpactArray() -> *const std::ffi::c_void;
}

#[link(name = "helmet_msgs__rosidl_generator_c")]
extern "C" {
    fn helmet_msgs__msg__ImpactArray__init(msg: *mut ImpactArray) -> bool;
    fn helmet_msgs__msg__ImpactArray__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ImpactArray>, size: usize) -> bool;
    fn helmet_msgs__msg__ImpactArray__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ImpactArray>);
    fn helmet_msgs__msg__ImpactArray__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ImpactArray>, out_seq: *mut rosidl_runtime_rs::Sequence<ImpactArray>) -> bool;
}

// Corresponds to helmet_msgs__msg__ImpactArray
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]

/// All impacts found in one PressureArray sample (empty when nothing is hitting the helmet).

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ImpactArray {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::rmw::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub impacts: rosidl_runtime_rs::Sequence<super::super::msg::rmw::Impact>,

}



impl Default for ImpactArray {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !helmet_msgs__msg__ImpactArray__init(&mut msg as *mut _) {
        panic!("Call to helmet_msgs__msg__ImpactArray__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ImpactArray {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__ImpactArray__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__ImpactArray__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__ImpactArray__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ImpactArray {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ImpactArray where Self: Sized {
  const TYPE_NAME: &'static str = "helmet_msgs/msg/ImpactArray";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__helmet_msgs__msg__ImpactArray() }
  }
}


#[link(name = "helmet_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__helmet_msgs__msg__ImpactSeverity() -> *const std::ffi::c_void;
}

#[link(name = "helmet_msgs__rosidl_generator_c")]
extern "C" {
    fn helmet_msgs__msg__ImpactSeverity__init(msg: *mut ImpactSeverity) -> bool;
    fn helmet_msgs__msg__ImpactSeverity__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ImpactSeverity>, size: usize) -> bool;
    fn helmet_msgs__msg__ImpactSeverity__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ImpactSeverity>);
    fn helmet_msgs__msg__ImpactSeverity__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ImpactSeverity>, out_seq: *mut rosidl_runtime_rs::Sequence<ImpactSeverity>) -> bool;
}

// Corresponds to helmet_msgs__msg__ImpactSeverity
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]

/// Head-injury summary computed from the IMU over a recent window.

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ImpactSeverity {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::rmw::Header,

    /// impacts in the latest ImpactArray
    pub num_impacts: u8,

    /// peak linear acceleration magnitude (gravity removed), g
    pub peak_linear_g: f32,

    /// peak angular acceleration magnitude, rad/s^2
    pub peak_rot_accel_rad_s2: f32,

    /// Head Injury Criterion with a 15 ms maximum window
    pub hic15: f32,

    /// Gadd Severity Index, integral of a^2.5 dt
    pub severity_index: f32,

    /// Brain Injury Criterion from angular velocity (rotation)
    pub bric: f32,

    /// estimated coup intracranial (hydrostatic) pressure, kPa
    /// (at the head point under the strongest impact)
    pub icp_coup_kpa: f32,

    /// 0 none, 1 minor, 2 moderate, 3 severe (worst of all metrics)
    pub severity_class: u8,

}

impl ImpactSeverity {

    // This constant is not documented.
    #[allow(missing_docs)]
    pub const SEVERITY_NONE: u8 = 0;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const SEVERITY_MINOR: u8 = 1;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const SEVERITY_MODERATE: u8 = 2;


    // This constant is not documented.
    #[allow(missing_docs)]
    pub const SEVERITY_SEVERE: u8 = 3;

}


impl Default for ImpactSeverity {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !helmet_msgs__msg__ImpactSeverity__init(&mut msg as *mut _) {
        panic!("Call to helmet_msgs__msg__ImpactSeverity__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ImpactSeverity {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__ImpactSeverity__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__ImpactSeverity__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { helmet_msgs__msg__ImpactSeverity__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ImpactSeverity {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ImpactSeverity where Self: Sized {
  const TYPE_NAME: &'static str = "helmet_msgs/msg/ImpactSeverity";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__helmet_msgs__msg__ImpactSeverity() }
  }
}


