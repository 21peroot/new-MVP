from engine.audio_analysis import spectrum_from_samples


def test_audio_spectrum_tracks_real_sample_levels():
    silence = [0] * 1600
    loud = [int(12000 * __import__("math").sin(2 * __import__("math").pi * 440 * i / 24000))
            for i in range(1600)]
    silent_spectrum = spectrum_from_samples(silence, 24000, 30)
    loud_spectrum = spectrum_from_samples(loud, 24000, 30)
    assert len(silent_spectrum) == len(loud_spectrum) == 2
    assert all(len(frame) == 24 for frame in loud_spectrum)
    assert max(max(frame) for frame in silent_spectrum) == 0
    assert max(max(frame) for frame in loud_spectrum) > 0.05
    assert all(0 <= value <= 1 for frame in loud_spectrum for value in frame)
