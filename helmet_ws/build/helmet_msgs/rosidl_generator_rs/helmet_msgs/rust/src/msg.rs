#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};



// Corresponds to helmet_msgs__msg__PressureArray
/// One sample of every pressure sensor on the helmet shell.
/// pressure_kpa is the reading from sensor ID i, as defined in
/// helmet_impact/config/sensor_layout.yaml.

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct PressureArray {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub pressure_kpa: Vec<f32>,

}



impl Default for PressureArray {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::PressureArray::default())
  }
}

impl rosidl_runtime_rs::Message for PressureArray {
  type RmwMsg = super::msg::rmw::PressureArray;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Owned(msg.header)).into_owned(),
        pressure_kpa: msg.pressure_kpa.as_slice().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Borrowed(&msg.header)).into_owned(),
        pressure_kpa: msg.pressure_kpa.as_slice().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      header: std_msgs::msg::Header::from_rmw_message(msg.header),
      pressure_kpa: msg.pressure_kpa.into(),
    }
  }
}


// Corresponds to helmet_msgs__msg__Impact
/// A single impact found by clustering neighbouring active pressure sensors.

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct Impact {
    /// stays the same across frames while the impact lasts
    pub id: u8,

    /// pressure-weighted centroid, helmet frame (origin = head center), m
    pub location: geometry_msgs::msg::Point,

    /// unit vector of the total applied force, world frame
    pub direction: geometry_msgs::msg::Vector3,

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
    pub sensor_ids: Vec<u8>,

}



impl Default for Impact {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::Impact::default())
  }
}

impl rosidl_runtime_rs::Message for Impact {
  type RmwMsg = super::msg::rmw::Impact;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        id: msg.id,
        location: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Owned(msg.location)).into_owned(),
        direction: geometry_msgs::msg::Vector3::into_rmw_message(std::borrow::Cow::Owned(msg.direction)).into_owned(),
        magnitude_n: msg.magnitude_n,
        normal_n: msg.normal_n,
        tangential_n: msg.tangential_n,
        peak_pressure_kpa: msg.peak_pressure_kpa,
        sensor_ids: msg.sensor_ids.as_slice().into(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      id: msg.id,
        location: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Borrowed(&msg.location)).into_owned(),
        direction: geometry_msgs::msg::Vector3::into_rmw_message(std::borrow::Cow::Borrowed(&msg.direction)).into_owned(),
      magnitude_n: msg.magnitude_n,
      normal_n: msg.normal_n,
      tangential_n: msg.tangential_n,
      peak_pressure_kpa: msg.peak_pressure_kpa,
        sensor_ids: msg.sensor_ids.as_slice().into(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      id: msg.id,
      location: geometry_msgs::msg::Point::from_rmw_message(msg.location),
      direction: geometry_msgs::msg::Vector3::from_rmw_message(msg.direction),
      magnitude_n: msg.magnitude_n,
      normal_n: msg.normal_n,
      tangential_n: msg.tangential_n,
      peak_pressure_kpa: msg.peak_pressure_kpa,
      sensor_ids: msg.sensor_ids.into(),
    }
  }
}


// Corresponds to helmet_msgs__msg__ImpactArray
/// All impacts found in one PressureArray sample (empty when nothing is hitting the helmet).

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ImpactArray {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub impacts: Vec<super::msg::Impact>,

}



impl Default for ImpactArray {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::ImpactArray::default())
  }
}

impl rosidl_runtime_rs::Message for ImpactArray {
  type RmwMsg = super::msg::rmw::ImpactArray;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Owned(msg.header)).into_owned(),
        impacts: msg.impacts
          .into_iter()
          .map(|elem| super::msg::Impact::into_rmw_message(std::borrow::Cow::Owned(elem)).into_owned())
          .collect(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Borrowed(&msg.header)).into_owned(),
        impacts: msg.impacts
          .iter()
          .map(|elem| super::msg::Impact::into_rmw_message(std::borrow::Cow::Borrowed(elem)).into_owned())
          .collect(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      header: std_msgs::msg::Header::from_rmw_message(msg.header),
      impacts: msg.impacts
          .into_iter()
          .map(super::msg::Impact::from_rmw_message)
          .collect(),
    }
  }
}


// Corresponds to helmet_msgs__msg__ImpactSeverity
/// Head-injury summary computed from the IMU over a recent window.

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ImpactSeverity {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::Header,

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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::ImpactSeverity::default())
  }
}

impl rosidl_runtime_rs::Message for ImpactSeverity {
  type RmwMsg = super::msg::rmw::ImpactSeverity;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Owned(msg.header)).into_owned(),
        num_impacts: msg.num_impacts,
        peak_linear_g: msg.peak_linear_g,
        peak_rot_accel_rad_s2: msg.peak_rot_accel_rad_s2,
        hic15: msg.hic15,
        severity_index: msg.severity_index,
        bric: msg.bric,
        icp_coup_kpa: msg.icp_coup_kpa,
        severity_class: msg.severity_class,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Borrowed(&msg.header)).into_owned(),
      num_impacts: msg.num_impacts,
      peak_linear_g: msg.peak_linear_g,
      peak_rot_accel_rad_s2: msg.peak_rot_accel_rad_s2,
      hic15: msg.hic15,
      severity_index: msg.severity_index,
      bric: msg.bric,
      icp_coup_kpa: msg.icp_coup_kpa,
      severity_class: msg.severity_class,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      header: std_msgs::msg::Header::from_rmw_message(msg.header),
      num_impacts: msg.num_impacts,
      peak_linear_g: msg.peak_linear_g,
      peak_rot_accel_rad_s2: msg.peak_rot_accel_rad_s2,
      hic15: msg.hic15,
      severity_index: msg.severity_index,
      bric: msg.bric,
      icp_coup_kpa: msg.icp_coup_kpa,
      severity_class: msg.severity_class,
    }
  }
}


