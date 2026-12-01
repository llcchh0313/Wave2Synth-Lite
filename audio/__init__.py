"""Public audio backend API."""
from .errors import AudioGenerationError
from .synthesizer import generate_audio

__all__ = ["AudioGenerationError", "generate_audio"]
