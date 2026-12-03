# BlackBoxHelmet

## How to contribute

1. Add your files, and note whose part they are.
2. Add any notes the rest of the team needs to know.

## Team parts

| Person | Part | Location |
|--------|------|----------|
| Maggie | Impact estimator (ROS 2 node: impact location, force, severity) | `helmet_ws/src/helmet_impact`, `helmet_ws/src/helmet_msgs` |
| Adhi   | MATLAB simulation | _TBD_ |

---

## Open questions

### Adhi: Maggie needs to know...

**Must answer first**
1. Is the pressure gauge or absolute?
2. Can you fill in the orientation in the IMU message? (Send `0, 0, 0, 1` if you're not simulating it.)

**Connecting MATLAB to ROS 2**

3. How are you connecting MATLAB to ROS 2, and which version and domain ID?
4. Can you build my `PressureArray` message in MATLAB?
5. What topic names are you publishing on?
6. Do both topics use the same clock for their timestamps?
7. How fast are the pressure and IMU readings?
8. Can you send me a rosbag of a few hits?

**Helmet and sensors**

9. What size is the helmet shell (front-back, side, up)?
10. Where is the shell centre compared to the head centre?
11. Where is the helmet's bottom edge?
12. Are you using my sensor layout, or your own?
13. Is each sensor a single point or a patch, and how big is the patch?
14. How noisy are the pressure readings?

**IMU**

15. Where is the IMU on the head?
16. Do the IMU axes match mine (x forward, y left, z up)?
17. Does the accelerometer include gravity?
18. Are the units m/s² and rad/s?
19. Is the world frame z-up, and is it called `world`?
20. Does the IMU have noise?

**Head model**

21. What head model are you using (mass, inertia, size)?
22. Do you model the helmet's mass and inertia?

**Testing**

23. What hits will you test (location, speed, angle, two at once)?
24. Can you export the true contact point, force and head motion so I can check my results?
