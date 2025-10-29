PART 1
# Video Segmentation
- [] use PySceneDetect to partition long video files into coherent, individual performance segments

# Beat Tracking
- [] librosa, or madmom
- JSON

# Annotation
- [] CVAT for 2D keypoints
- event timestamps (start and end times of key events like "freezes", "powermoves")
- this step creates domain-specific data

PART 2
# Peception Core
- MMPose framework
- pre-trained RTMPose (e.g. trained on COCO)
- ByteTrack (identity tracking)

# Temporal Smoothing
- One-Euro Filter or MMPose's Smoother to the raw keypoint trajectories from RTMPose
- note: filter high-frequency jitter, providing physically plausible velocity and acceleration data => foundation for all motion-based metric

PART 3
# Acquire Public Datasets
- AIST++ - dataset on dance, rhythmic movement
- PoseTrack - multi-person tracking component in crowded, real-world scenes
- general plan:
        - start with pre-trained RTMPose model
        - fine-tune the model on AIST++ dataset
        - fine-tune on manually annotated breakdancing clips

Justification: This recipe progressively adapts the model from general poses to dance, and finally to the specific visual statistics of your target environment (breakdancing battles

PART 4
# Validate Performance
- average precision on domain-specific test set

PART 5
# Metric & Event Development
- rule-based detectors
- build core metrics
