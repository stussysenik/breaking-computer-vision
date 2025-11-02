#!/usr/bin/env python3
"""
Configuration management for video processing and computer vision pipeline.

This module provides centralized configuration management with support for
different environments, default values, and validation.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, Union
from dataclasses import dataclass, asdict


@dataclass
class VideoProcessingConfig:
    """Configuration for video processing pipeline."""
    # Video processing
    scene_threshold: float = 3.0
    min_scene_length: float = 2.0
    audio_sample_rate: int = 22050

    # Beat tracking
    start_bpm: float = 100.0
    tightness: float = 100.0

    # Quality assessment
    quality_sample_frames: int = 10

    # Output
    create_segments: bool = True
    create_audio_files: bool = True
    create_analysis_files: bool = True


@dataclass
class ComputerVisionConfig:
    """Configuration for computer vision pipeline."""
    # Pose estimation
    pose_model: str = "human3d"  # MMPose model alias
    device: str = "cpu"
    batch_size: int = 16

    # Physics calculations
    body_mass: float = 70.0  # kg
    gravity: float = 9.81  # m/s²

    # Visualization
    enable_visualization: bool = True
    output_fps: Optional[float] = None  # None to match input

    # Camera projection
    auto_focal_length: bool = True
    focal_length: Optional[float] = None  # pixels

    # Performance
    max_video_length: Optional[int] = None  # seconds, None for no limit


@dataclass
class LoggingConfig:
    """Configuration for logging system."""
    level: str = "INFO"
    log_to_file: bool = True
    log_to_console: bool = True
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # Paths
    log_dir: str = "logs"
    max_log_files: int = 10
    max_log_size_mb: int = 100


@dataclass
class PipelineConfig:
    """Main pipeline configuration."""
    # General
    session_id: Optional[str] = None
    dry_run: bool = False
    resume: bool = False
    parallel_processing: bool = False
    max_workers: int = 4

    # Sub-configurations
    video_processing: VideoProcessingConfig
    computer_vision: ComputerVisionConfig
    logging: LoggingConfig

    def __post_init__(self):
        """Post-initialization validation and setup."""
        # Generate session ID if not provided
        if self.session_id is None:
            import uuid
            self.session_id = str(uuid.uuid4())[:8]

        # Validate configurations
        self._validate_config()

    def _validate_config(self):
        """Validate configuration parameters."""
        # Validate device
        valid_devices = ["cpu", "cuda", "cuda:0", "cuda:1"]
        if self.computer_vision.device not in valid_devices:
            raise ValueError(f"Invalid device: {self.computer_vision.device}")

        # Validate logging level
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.logging.level.upper() not in valid_levels:
            raise ValueError(f"Invalid logging level: {self.logging.level}")

        # Validate numerical ranges
        if self.computer_vision.batch_size <= 0:
            raise ValueError("Batch size must be positive")

        if self.computer_vision.body_mass <= 0:
            raise ValueError("Body mass must be positive")

        if self.video_processing.scene_threshold <= 0:
            raise ValueError("Scene threshold must be positive")


class ConfigManager:
    """Manages configuration loading, saving, and validation."""

    def __init__(self, config_file: Optional[Path] = None):
        """
        Initialize configuration manager.

        Args:
            config_file: Path to configuration file (JSON format)
        """
        self.config_file = config_file
        self.logger = logging.getLogger(__name__)

        # Default configurations
        self.default_config = self._create_default_config()
        self.current_config = self.default_config

    def _create_default_config(self) -> PipelineConfig:
        """Create default configuration."""
        return PipelineConfig(
            video_processing=VideoProcessingConfig(),
            computer_vision=ComputerVisionConfig(),
            logging=LoggingConfig()
        )

    def load_config(self, config_file: Optional[Path] = None,
                   environment: Optional[str] = None) -> PipelineConfig:
        """
        Load configuration from file or environment variables.

        Args:
            config_file: Path to configuration file
            environment: Environment name (dev, prod, test)

        Returns:
            Loaded configuration
        """
        if config_file:
            self.config_file = config_file

        # Start with default configuration
        config_dict = asdict(self.default_config)

        # Load from file if specified
        if self.config_file and self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    file_config = json.load(f)

                # Merge with defaults
                config_dict = self._merge_configs(config_dict, file_config)
                self.logger.info(f"Loaded configuration from {self.config_file}")

            except Exception as e:
                self.logger.warning(f"Failed to load config file {self.config_file}: {e}")

        # Load from environment variables
        env_config = self._load_from_environment(environment)
        config_dict = self._merge_configs(config_dict, env_config)

        # Create configuration object
        try:
            self.current_config = self._dict_to_config(config_dict)
            self.logger.info("Configuration loaded successfully")
            return self.current_config

        except Exception as e:
            self.logger.error(f"Failed to create configuration: {e}")
            raise

    def save_config(self, config: Optional[PipelineConfig] = None,
                   output_file: Optional[Path] = None):
        """
        Save configuration to file.

        Args:
            config: Configuration to save (uses current if None)
            output_file: Output file path (uses config_file if None)
        """
        if config is None:
            config = self.current_config

        if output_file is None:
            output_file = self.config_file

        if output_file is None:
            raise ValueError("No output file specified")

        try:
            config_dict = asdict(config)

            # Create output directory if needed
            output_file.parent.mkdir(parents=True, exist_ok=True)

            with open(output_file, 'w') as f:
                json.dump(config_dict, f, indent=2)

            self.logger.info(f"Configuration saved to {output_file}")

        except Exception as e:
            self.logger.error(f"Failed to save configuration: {e}")
            raise

    def _merge_configs(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively merge configuration dictionaries."""
        result = base.copy()

        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value

        return result

    def _load_from_environment(self, environment: Optional[str] = None) -> Dict[str, Any]:
        """Load configuration from environment variables."""
        env_config = {}

        # Environment-specific settings
        if environment:
            env_overrides = self._get_environment_overrides(environment)
            env_config = self._merge_configs(env_config, env_overrides)

        # Individual environment variables
        env_vars = {
            # Video processing
            "VIDEO_SCENE_THRESHOLD": ("video_processing", "scene_threshold", float),
            "VIDEO_MIN_SCENE_LENGTH": ("video_processing", "min_scene_length", float),
            "VIDEO_AUDIO_SAMPLE_RATE": ("video_processing", "audio_sample_rate", int),

            # Computer vision
            "CV_DEVICE": ("computer_vision", "device", str),
            "CV_BATCH_SIZE": ("computer_vision", "batch_size", int),
            "CV_BODY_MASS": ("computer_vision", "body_mass", float),
            "CV_ENABLE_VIZ": ("computer_vision", "enable_visualization", bool),

            # Logging
            "LOG_LEVEL": ("logging", "level", str),
            "LOG_DIR": ("logging", "log_dir", str),
        }

        for env_var, (section, key, value_type) in env_vars.items():
            value = os.getenv(env_var)
            if value is not None:
                try:
                    if value_type == bool:
                        value = value.lower() in ('true', '1', 'yes', 'on')
                    else:
                        value = value_type(value)

                    if section not in env_config:
                        env_config[section] = {}
                    env_config[section][key] = value

                except ValueError as e:
                    self.logger.warning(f"Invalid environment variable {env_var}={value}: {e}")

        return env_config

    def _get_environment_overrides(self, environment: str) -> Dict[str, Any]:
        """Get environment-specific configuration overrides."""
        overrides = {
            "development": {
                "logging": {"level": "DEBUG"},
                "computer_vision": {"batch_size": 8},
                "parallel_processing": False
            },
            "production": {
                "logging": {"level": "INFO"},
                "computer_vision": {"batch_size": 32},
                "parallel_processing": True
            },
            "test": {
                "logging": {"level": "DEBUG"},
                "computer_vision": {"batch_size": 4},
                "video_processing": {"quality_sample_frames": 5}
            }
        }

        return overrides.get(environment.lower(), {})

    def _dict_to_config(self, config_dict: Dict[str, Any]) -> PipelineConfig:
        """Convert dictionary to configuration object."""
        # Extract sub-configurations
        video_processing_dict = config_dict.get("video_processing", {})
        computer_vision_dict = config_dict.get("computer_vision", {})
        logging_dict = config_dict.get("logging", {})

        # Create configuration objects
        video_processing = VideoProcessingConfig(**video_processing_dict)
        computer_vision = ComputerVisionConfig(**computer_vision_dict)
        logging_config = LoggingConfig(**logging_dict)

        # Create main configuration
        main_config_dict = {k: v for k, v in config_dict.items()
                          if k not in ["video_processing", "computer_vision", "logging"]}

        return PipelineConfig(
            video_processing=video_processing,
            computer_vision=computer_vision,
            logging=logging_config,
            **main_config_dict
        )

    def get_config(self) -> PipelineConfig:
        """Get current configuration."""
        return self.current_config

    def update_config(self, **kwargs):
        """Update current configuration with new values."""
        config_dict = asdict(self.current_config)

        # Update with new values
        for key, value in kwargs.items():
            if '.' in key:
                # Nested key (e.g., "computer_vision.device")
                section, subkey = key.split('.', 1)
                if section in config_dict:
                    config_dict[section][subkey] = value
            else:
                # Top-level key
                config_dict[key] = value

        # Create new configuration
        self.current_config = self._dict_to_config(config_dict)

    def validate_config(self, config: Optional[PipelineConfig] = None) -> bool:
        """Validate configuration parameters."""
        if config is None:
            config = self.current_config

        try:
            config._validate_config()
            return True
        except Exception as e:
            self.logger.error(f"Configuration validation failed: {e}")
            return False


def create_default_config_file(output_path: Path):
    """Create a default configuration file."""
    config_manager = ConfigManager()
    default_config = config_manager._create_default_config()
    config_manager.save_config(default_config, output_path)
    print(f"Default configuration created at: {output_path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Configuration management utility")
    parser.add_argument("--create-default", type=Path,
                       help="Create default configuration file")
    parser.add_argument("--validate", type=Path,
                       help="Validate configuration file")
    parser.add_argument("--show", action="store_true",
                       help="Show current configuration")

    args = parser.parse_args()

    if args.create_default:
        create_default_config_file(args.create_default)

    elif args.validate:
        try:
            config_manager = ConfigManager(args.validate)
            config_manager.load_config()
            if config_manager.validate_config():
                print("✅ Configuration is valid")
            else:
                print("❌ Configuration validation failed")
        except Exception as e:
            print(f"❌ Configuration error: {e}")

    elif args.show:
        config_manager = ConfigManager()
        config = config_manager.get_config()
        print("Current Configuration:")
        print(json.dumps(asdict(config), indent=2))

    else:
        parser.print_help()