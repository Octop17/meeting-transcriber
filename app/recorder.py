"""Two-track audio recorder.

Track A: microphone (labeled "Saya").
Track B: speaker loopback through WASAPI (remote participants).

Loopback uses PyAudioWPatch and works on Windows only. On macOS, this
module records the microphone only.
"""
