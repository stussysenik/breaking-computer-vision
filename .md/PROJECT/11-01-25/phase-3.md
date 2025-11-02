Here are the project instructions for Phase 3, "The 'Canvas."

## 1\. 🎯 Core Objective & Architecture

[cite\_start]Your primary task is to write the main executable script, **`run.py`**, that orchestrates the entire pipeline and produces the final video output[cite: 230, 326].

  * [cite\_start]**Objective:** This script is the "Visualization Engine"[cite: 229]. [cite\_start]It must load the original, unprocessed video file and all the calculated metric arrays from Phase 2. It will then loop through the video frame-by-frame, draw all specified visualizations using OpenCV, and write the annotated frames to a new output video file [cite: 230-231, 356-369].
  * **Architecture:** This phase is the final "Canvas" that combines the "Eyes" (raw video) with the "Mind" (physics data). It is designed to be run *after* Phase 1 and Phase 2 are complete, using their saved data artifacts.

-----

## 2\. 🛠️ The Critical Prerequisite: 3D-to-2D Projection

[cite\_start]You cannot draw any 3D physics data (like the COM or momentum vectors) onto a 2D video frame without first projecting it[cite: 232]. This is a non-trivial, "hidden" prerequisite that you must solve first.

  * [cite\_start]**Problem:** The metrics from Phase 2 are in 3D world-space ($x, y, z$), but the video frame is in 2D pixel-space ($u, v$)[cite: 232].

  * [cite\_start]**Solution:** You will use OpenCV's **`cv2.projectPoints`** function[cite: 233].

  * [cite\_start]**PoC Action:** This function requires camera parameters (`cameraMatrix`, `rvec`, `tvec`) that we do not have for an uncalibrated video[cite: 234]. [cite\_start]Therefore, your first action is to implement a helper function that **estimates a plausible, static camera**[cite: 235].

  * **Implementation:** Use the pseudocode below to create helper functions. [cite\_start]The `project_points` function is the key that unlocks all other visualizations[cite: 274].

    ```python
    [cite_start][cite: 238-273]
    import cv2
    import numpy as np

    def create_camera_parameters(frame_width, frame_height):
        """
        Creates a set of default camera parameters for 3D->2D projection.
        Assumes a static camera.
        """
        # 1. Estimate Camera Intrinsics (cameraMatrix)
        # A common heuristic is to set focal length to the image width
        focal_length = frame_width
        center_x = frame_width / 2
        center_y = frame_height / 2
        
        camera_matrix = np.array([
            [focal_length, 0, center_x],
            [0, focal_length, center_y],
            [0, 0, 1]
        ], dtype=np.float32)

        # 2. Assume no lens distortion
        dist_coeffs = np.zeros((4, 1), dtype=np.float32)
        
        # 3. Define Static Extrinsics (rvec, tvec)
        # Assume camera is static, pointing at the origin (0,0,0)
        # from 5 units away along the Z-axis.
        rvec = np.zeros((3, 1), dtype=np.float32) # No rotation
        tvec = np.array([0.0, 0.0, 5.0], dtype=np.float32) # 5 units "out"
        
        return camera_matrix, dist_coeffs, rvec, tvec

    def project_points(points_3d, cam_params):
        """
        Helper function to project a set of 3D points to 2D pixel space.
        :param points_3d: (M, 3) NumPy array of 3D points
        :param cam_params: Tuple of (camera_matrix, dist_coeffs, rvec, tvec)
        :return: (M, 2) NumPy array of 2D pixel coordinates
        """
        camera_matrix, dist_coeffs, rvec, tvec = cam_params
        
        # Ensure input is float32 for projectPoints
        points_3d = np.asarray(points_3d).astype(np.float32)
        
        points_2d, _ = cv2.projectPoints(
            points_3d,
            rvec,
            tvec,
            camera_matrix,
            dist_coeffs
        )
        
        # projectPoints returns (M, 1, 2), so reshape to (M, 2)
        return points_2d.reshape(-1, 2)
    ```

-----

## 3\. 📋 SWE Action Plan: Visualization Implementation

You will write a `draw_frame` function (or a series of helper functions) that applies the following logic to each frame of the video. All functions will rely on the `project_points` helper you just built.

### [cite\_start]Action 1: "Gravity Well" (Balance) [cite: 275]

  * [cite\_start]**Objective:** Show the performer's balance by drawing their Center of Mass (COM) relative to their Base of Support (BoS)[cite: 277].
  * **Data Needed (per frame):** `com_per_frame[t]`, `pose_data[t]`.
  * **OpenCV Logic:**
    1.  [cite\_start]**Identify BoS:** Get the 3D positions of all points in contact with the floor (e.g., `L_Foot_3D`, `R_Foot_3D`, `L_Hand_3D`) from `pose_data[t]`[cite: 281].
    2.  [cite\_start]**Project BoS:** Project these 3D contact points to 2D pixel space: `bos_points_2d = project_points([L_Foot_3D, ...], cam_params)`[cite: 282].
    3.  [cite\_start]**Draw BoS:** Use `cv2.fillPoly` to draw the transparent green polygon representing the Base of Support[cite: 283].
    4.  [cite\_start]**Project COM:** Project the 3D COM to 2D: `com_2d = project_points(com_per_frame[t], cam_params)`[cite: 284].
    5.  [cite\_start]**Test Stability:** Use `cv2.pointPolygonTest(bos_points_2d, tuple(com_2d), True)` to check if the COM is inside the BoS[cite: 285].
    6.  **Draw COM:** Use `cv2.circle` to draw the COM dot. [cite\_start]The color should be **GREEN** if the distance is positive (stable) and **RED** if negative (unstable)[cite: 285, 286].
    7.  [cite\_start]**Draw Instability Vector:** If RED, use `cv2.arrowedLine` to draw a vector from the center of the BoS to the unstable `com_2d` point[cite: 287].

### [cite\_start]Action 2: "Rotation Dashboard" (Spin) [cite: 287]

  * [cite\_start]**Objective:** Display the performer's rotational speed (RPM) and axis tilt[cite: 289].
  * **Data Needed (per frame):** `angular_velocity_rpm[t]`, `com_per_frame[t]`, `pose_data[t]`.
  * **OpenCV Logic:**
    1.  [cite\_start]**Display RPM:** Use `cv2.putText` to draw the RPM value (e.g., `f"RPM: {angular_velocity_rpm[t]:.0f}"`) on the screen[cite: 292].
    2.  [cite\_start]**Define 3D Axis:** Define three 3D points: the head (from `pose_data[t]`), the COM (from `com_per_frame[t]`), and a point on the "floor" directly below the COM [cite: 293-297].
    3.  [cite\_start]**Project Axis:** Project these three 3D points to 2D pixel space[cite: 298].
    4.  [cite\_start]**Draw Actual Axis:** Use `cv2.line` to draw a **RED** line from the 2D head point to the 2D COM point[cite: 299].
    5.  [cite\_start]**Draw Ideal Axis:** Use `cv2.line` to draw a **WHITE** (or gray) line from the 2D COM point to the 2D floor point[cite: 300].

### [cite\_start]Action 3: "Kinetic Chain" Tracer (Power) [cite: 302]

  * [cite\_start]**Objective:** Visualize the flow of energy (KE) and the direction of force (Momentum) through the body[cite: 304].
  * [cite\_start]**Data Needed (per frame):** `pose_data[t]`, `ke_per_joint[t]`, `momentum_vectors[t]`[cite: 305].
  * **OpenCV Logic:**
    1.  **Draw Energy Flow (Skeleton):**
          * [cite\_start]Project all $K=133$ 3D points in `pose_data[t]` to 2D pixel space[cite: 307].
          * [cite\_start]Iterate through the bone connections (e.g., L\_Shoulder to L\_Elbow)[cite: 309].
          * [cite\_start]For each bone, get the corresponding Kinetic Energy (KE) value from `ke_per_joint[t]`[cite: 311].
          * [cite\_start]Implement a mapping function `map_ke_to_color_and_thickness(ke)` (e.g., low KE -\> thin, blue; high KE -\> thick, red) [cite: 312-313].
          * [cite\_start]Draw the bone using `cv2.line` with the calculated dynamic color and thickness [cite: 314-315].
    2.  **Draw Momentum Vectors:**
          * [cite\_start]For key joints (e.g., L\_Hand, R\_Foot)[cite: 318].
          * [cite\_start]Get the 3D start point: `p_start_3d = pose_data[t][L_HAND_IDX]`[cite: 319].
          * [cite\_start]Get the 3D momentum vector: `p_vec_3d = momentum_vectors[t][L_HAND_IDX]` [cite: 319-320].
          * [cite\_start]Calculate the 3D end point: `p_end_3d = p_start_3d + (p_vec_3d * 0.5)` (scaling the vector for visibility)[cite: 321].
          * [cite\_start]Project both the start and end points to 2D[cite: 322].
          * [cite\_start]Draw the final vector using `cv2.arrowedLine` from the 2D start point to the 2D end point[cite: 323].

-----

## 4\. ✅ Final Deliverable

[cite\_start]The deliverable for Phase 3 is the main **`run.py`** script, which will contain the `VisualizationEngine` class[cite: 346]. This script will:

1.  [cite\_start]Initialize a `cv2.VideoCapture` for the `input.mp4`[cite: 357].
2.  [cite\_start]Initialize a `cv2.VideoWriter` for the `final_output.mp4`[cite: 358].
3.  [cite\_start]Load all metric arrays from Phase 2[cite: 383].
4.  [cite\_start]Initialize the `cam_params` using `create_camera_parameters`[cite: 349].
5.  [cite\_start]Loop frame-by-frame, get the metrics for the current frame `t` [cite: 363][cite\_start], call the `draw_frame` method to apply all the logic above [cite: 366][cite\_start], and write the annotated frame to the output video[cite: 367].
6.  [cite\_start]Release all video objects upon completion[cite: 368].