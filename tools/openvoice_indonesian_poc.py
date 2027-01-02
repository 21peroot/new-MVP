"""Experimental OpenVoice V2 tone-color conversion for Indonesian TTS audio.

This is an isolated proof of concept. It does not generate Indonesian speech:
provide an Indonesian source WAV from any Indonesian-capable TTS, then convert
its voice color toward a reference speaker using OpenVoice V2.
"""
from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path,
                        help="Indonesian TTS source audio (WAV or audio readable by librosa)")
    parser.add_argument("--reference", required=True, type=Path,
                        help="Clean reference voice recording for the target voice")
    parser.add_argument("--output", required=True, type=Path, help="Converted output WAV path")
    parser.add_argument("--converter-dir", type=Path, default=Path("checkpoints_v2/converter"),
                        help="OpenVoice V2 converter checkpoint directory")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    for label, path in (("source", args.source), ("reference", args.reference)):
        if not path.is_file():
            raise SystemExit(f"{label} audio file does not exist: {path}")

    config_path = args.converter_dir / "config.json"
    checkpoint_path = args.converter_dir / "checkpoint.pth"
    for path in (config_path, checkpoint_path):
        if not path.is_file():
            raise SystemExit(
                f"OpenVoice V2 checkpoint file is missing: {path}. "
                "See docs/OPENVOICE_INDONESIAN_POC.md."
            )

    try:
        import torch
        from openvoice.api import ToneColorConverter
    except ImportError as exc:
        raise SystemExit(
            "OpenVoice dependencies are not installed. Follow "
            "docs/OPENVOICE_INDONESIAN_POC.md in a dedicated Python environment."
        ) from exc

    if args.device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("--device cuda was requested but CUDA is unavailable")
    device = (
        "cuda:0" if args.device == "cuda" or
        (args.device == "auto" and torch.cuda.is_available())
        else "cpu"
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    converter = ToneColorConverter(str(config_path), device=device)
    converter.load_ckpt(str(checkpoint_path))

    # Both embeddings are extracted by the OpenVoice V2 converter itself.
    # The source is Indonesian TTS audio; the target is the desired voice sample.
    source_se = converter.extract_se(str(args.source))
    target_se = converter.extract_se(str(args.reference))
    converter.convert(
        audio_src_path=str(args.source),
        src_se=source_se,
        tgt_se=target_se,
        output_path=str(args.output),
        message="Indonesian OpenVoice POC",
    )
    if not args.output.is_file() or args.output.stat().st_size == 0:
        raise SystemExit("OpenVoice did not produce a non-empty output file")
    print(f"Converted audio saved to: {args.output}")
    print(f"Device: {device}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
