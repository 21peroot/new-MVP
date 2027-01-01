import wave

from engine.ambient_score import write_ambient_score


def test_ambient_score_is_stereo_wav_with_requested_duration(tmp_path):
    output = write_ambient_score(tmp_path / "score.wav", 45.0)
    with wave.open(str(output), "rb") as audio:
        assert audio.getnchannels() == 2
        assert audio.getsampwidth() == 2
        assert audio.getframerate() == 24000
        assert audio.getnframes() == 45 * 24000
        frames = audio.readframes(audio.getnframes())
        assert any(frames)


def test_ambient_score_rejects_invalid_duration(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="duration_seconds must be positive"):
        write_ambient_score(tmp_path / "invalid.wav", 0)
