# OpenVoice Indonesian voice-conversion POC

This experiment is intentionally isolated from the production render workflow.
It tests whether OpenVoice V2 can improve/transfer the voice color of an
Indonesian narration audio file.

## Important limitation

OpenVoice V2's documented native TTS languages are English, Spanish, French,
Chinese, Japanese, and Korean. Indonesian is not listed. This POC therefore
**does not ask OpenVoice/MeloTTS to synthesize Indonesian text**.

Instead, create an Indonesian WAV using an Indonesian-capable TTS provider,
then pass that WAV through OpenVoice V2 tone-color conversion with a clean
reference recording of the desired speaker. The conversion quality for
Indonesian phonemes/prosody is experimental and must be judged by listening.

## Files needed

- An Indonesian source narration WAV (preferably clean, mono, no music).
- A target-speaker reference recording (30–60 seconds, clear speech, low noise).
- OpenVoice V2 converter files:
  - `checkpoints_v2/converter/config.json`
  - `checkpoints_v2/converter/checkpoint.pth`

Download the official V2 checkpoint archive from the link in the
[OpenVoice usage guide](https://github.com/myshell-ai/OpenVoice/blob/main/docs/USAGE.md)
and extract its `checkpoints_v2/converter` directory into the project root.
Use only a voice recording you have permission to process.

## Environment

Use a dedicated Linux Python 3.9 environment, as recommended by the upstream
OpenVoice usage guide. Do not add OpenVoice/PyTorch to the production engine's
default dependencies yet.

```bash
conda create -n openvoice-poc python=3.9 -y
conda activate openvoice-poc
git clone https://github.com/myshell-ai/OpenVoice.git /tmp/OpenVoice
cd /tmp/OpenVoice
pip install -e .
pip install git+https://github.com/myshell-ai/MeloTTS.git
python -m unidic download
```

Then return to this repository and run the POC script using the environment
where OpenVoice is installed.

## Run

```bash
python tools/openvoice_indonesian_poc.py \
  --source storage/indonesian-source.wav \
  --reference resources/target-voice.wav \
  --output storage/openvoice-converted.wav \
  --converter-dir checkpoints_v2/converter \
  --device auto
```

Use `--device cpu` for CPU inference or `--device cuda` when CUDA is available.
The script does not modify project JSON, Gemini TTS routing, or GitHub Actions
render configuration.

## Evaluation checklist

Listen to the source and converted files and compare:

1. Indonesian pronunciation remains clear (especially names and affixes).
2. No metallic, robotic, watery, or clipped artifacts.
3. Pauses, sentence endings, and emphasis remain natural.
4. Voice identity is closer to the reference without damaging intelligibility.
5. Runtime and peak memory are acceptable on the intended runner.

A successful script run only proves that conversion completed; it does not prove
that the result sounds good. Do not route production narration through this
adapter until listening tests pass.
