Here are the project instructions for Phase 2, "The 'Mind."

## 1\. 🎯 Core Objective & Architecture

Your primary task is to create a standalone Python module, which we'll call **`PhysicsEngine.py`**.

  * [cite\_start]**Objective:** This module will load the single `3d_pose_data.npy` file created by Phase 1 and apply first-principles biomechanical models to calculate a full time-series of Key Performance Indicators (KPIs)[cite: 10, 116].
  * **Architecture:** This is the "Cognition Engine." It reads the "baked" data from Phase 1, performs its calculations, and passes its results to Phase 3. It **must not** re-run any neural networks.
  * **Critical Requirement:** All calculations **must be vectorized using NumPy**. [cite\_start]You must avoid `for` loops that iterate over frames (`N`) wherever possible to ensure high performance[cite: 117]. All functions should process the entire `(N, K, 3)` array at once.

-----

## 2\. 🛠️ Prerequisite: The Biomechanical Mass Model

Before any physics calculations are possible, you must model the human body as a linked rigid-body system with mass.

  * [cite\_start]**Data Source:** You will use the segment mass percentages from **de Leva (1996), male data**[cite: 121]. [cite\_start]This data is provided in Table 1 of the blueprint[cite: 128].
  * [cite\_start]**PoC Assumption:** A total body mass (e.g., **75 kg**) must be assumed[cite: 127].
  * **Action Item:** Your first task is to write a helper function that creates a **`mass_weights_vector`**. This will be a NumPy array of shape **`(K,)`**, or `(133,)`.
      * [cite\_start]You must create a mapping that links each of the 133 keypoints from RTMW3D to a corresponding body segment in Table 1 (e.g., "Head," "Upper Arm," "Thigh")[cite: 123].
      * [cite\_start]**PoC Simplification:** For this "Build it Tonight" PoC, a direct keypoint weighting is sufficient[cite: 126]. [cite\_start]Assign the mass of a segment to its keypoints (e.g., the mass of the "Forearm" segment can be assigned to the "Wrist" keypoint, or split between the "Elbow" and "Wrist")[cite: 124]. The goal is a `(133,)` vector where the sum of its elements equals 1.0 (or 100%).

-----

## 3\. 📋 SWE Action Plan: Core Metric Implementation

You will implement the following vectorized functions inside your `PhysicsEngine.py` module.

### Action 1: Center of Mass (COM)

  * **Objective:** Calculate the body's COM for every frame in the video.

  * [cite\_start]**Theory:** We are **not** averaging mesh vertices, as this is flawed[cite: 133, 135]. [cite\_start]You will instead calculate the **weighted average of the keypoint positions**, using the `mass_weights_vector` (from the prerequisite) as the weights[cite: 138].

  * **Implementation:** Use the built-in `np.average` function, which is highly efficient.

  * **Function Signature (from blueprint):**

    ```python
    [cite_start][cite: 143-158]
    import numpy as np

    def calculate_com(pose_data, mass_weights_vector):
        """
        Calculates the Center of Mass (COM) for every frame.
        :param pose_data: NumPy array of shape (N, K, 3)
        :param mass_weights_vector: NumPy array of shape (K,)
        :return: NumPy array of shape (N, 3) containing the (x,y,z) COM
                 for each frame.
        """
        # np.average is the weighted average.
        # We average along axis=1 (the keypoints)
        # This is a highly efficient, vectorized operation.
        com_per_frame = np.average(
            pose_data,
            axis=1,
            weights=mass_weights_vector
        )
        return com_per_frame
    ```

### Action 2: Linear and Angular Velocity

  * **Objective:** Calculate per-joint linear velocity (for KE/Momentum) and whole-body angular velocity (for the Rotation Dashboard).

  * [cite\_start]**Theory:** Velocity is the numerical derivative of position with respect to time[cite: 161].

  * **Implementation (Linear):** Use `np.gradient` along the time axis (`axis=0`). [cite\_start]This uses a stable central difference method[cite: 171]. [cite\_start]You **must** convert the result from *units/frame* to *units/second* by dividing by `delta_t`[cite: 175].

    ```python
    [cite_start][cite: 164-176]
    def calculate_linear_velocity(pose_data, fps=30.0):
        """
        Calculates the linear velocity (vx, vy, vz) for each joint
        at each frame.
        :param pose_data: NumPy array of shape (N, K, 3)
        :param fps: Frames per second of the source video.
        :return: NumPy array of shape (N, K, 3) of velocities in units/sec.
        """
        delta_t = 1.0 / fps
        
        # Use np.gradient to calculate the derivative along the time axis (axis=0)
        velocity_per_frame = np.gradient(pose_data, axis=0)
        
        # Convert from units/frame to units/second
        velocity_per_frame_mps = velocity_per_frame / delta_t
        
        return velocity_per_frame_mps
    ```

  * **Implementation (Angular):** Track the orientation change of the shoulder plane. [cite\_start]This involves vector normalization and using `np.arccos` on the dot product of the vectors from one frame to the next[cite: 188, 194, 195]. [cite\_start]Finally, convert `rad/s` to RPM[cite: 197].

    ```python
    [cite_start][cite: 180-198]
    def calculate_angular_velocity_rpm(pose_data, fps=30.0, 
                                     left_idx=L_SHOULDER_IDX, 
                                     right_idx=R_SHOULDER_IDX):
        """
        Calculates the body's angular velocity in RPM around its axis
        by tracking the shoulder plane.
        """
        delta_t = 1.0 / fps
        
        # 1. Isolate shoulder positions (shape: (N, 3))
        left_pos = pose_data[:, left_idx, :]
        right_pos = pose_data[:, right_idx, :]
        
        # 2. Define the shoulder plane vector for all frames
        shoulder_vec = right_pos - left_pos
        
        # 3. Normalize the vectors
        norm = np.linalg.norm(shoulder_vec, axis=1, keepdims=True)
        shoulder_vec_norm = shoulder_vec / norm
        
        # 4. Calculate angle change between frames (dot product of vec(t) and vec(t-1))
        dot_product = np.sum(shoulder_vec_norm[1:] * shoulder_vec_norm[:-1], axis=1)
        dot_product = np.clip(dot_product, -1.0, 1.0) # Avoid float errors
        angle_change_rad = np.arccos(dot_product) # shape (N-1,)
        
        # 5. Calculate angular velocity in rad/s
        angular_velocity_rad_s = angle_change_rad / delta_t
        
        # 6. Convert to RPM (Revolutions Per Minute)
        angular_velocity_rpm = angular_velocity_rad_s * (60.0 / (2.0 * np.pi))
        
        return angular_velocity_rpm
    ```

### Action 3: Kinetic Energy (KE) and Momentum ($p$)

  * **Objective:** Calculate per-joint KE and momentum vectors.

  * [cite\_start]**Theory:** Use the formulas $KE = 0.5 \cdot m \cdot |\vec{v}|^2$ and $\vec{p} = m \cdot \vec{v}$[cite: 201].

  * **Implementation:** This requires careful use of NumPy broadcasting to combine the `(N, K, 3)` velocity array with the `(K,)` mass vector. [cite\_start]You will need to `reshape` the mass vector appropriately (e.g., to `(1, K)` for KE and `(1, K, 1)` for momentum)[cite: 215, 219].

    ```python
    [cite_start][cite: 203-222]
    def calculate_kinetic_metrics(velocity_data, mass_weights_vector, 
                                total_body_mass_kg=75.0):
        """
        Calculates per-joint Kinetic Energy and Momentum.
        :return: (ke_per_joint, momentum_vectors)
        """
        # Create the (K,) vector of actual masses in kg
        segment_masses_kg = mass_weights_vector * total_body_mass_kg
        
        # --- 1. Kinetic Energy (KE) ---
        # Get speed squared (magnitude of velocity vector)
        speed_squared = np.sum(velocity_data**2, axis=2) # shape (N, K)
        
        # Reshape masses for broadcasting: (K,) -> (1, K)
        m_broadcast_ke = segment_masses_kg.reshape(1, -1)
        
        ke_per_joint = 0.5 * m_broadcast_ke * speed_squared # shape (N, K)
        
        # --- 2. Momentum (p) ---
        # Reshape masses for broadcasting: (K,) -> (1, K, 1)
        m_broadcast_p = segment_masses_kg.reshape(1, -1, 1)
        
        momentum_vectors = m_broadcast_p * velocity_data # shape (N, K, 3)
        
        return ke_per_joint, momentum_vectors
    ```

### Deferred Metric (Do Not Implement)

  * [cite\_start]**Moment of Inertia:** **Defer this to v2.0.** The blueprint explicitly states that a keypoint-based approximation is insufficient and the calculation is not required for any v1.0 visualizations[cite: 226, 228].

-----

## 4\. ✅ Final Deliverable

The deliverable for Phase 2 is the `PhysicsEngine.py` module, which will be imported by the main `run.py` script. [cite\_start]It will contain the `CognitionEngine` class (or equivalent functions) that takes the `npy_path`, `fps`, and `total_mass_kg` as input, runs all the `calculate_...` functions above, and returns a collection of the resulting metric arrays [cite: 338-345].