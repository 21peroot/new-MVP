"""OpenVoice V2 voice-profile extraction and Indonesian tone-color conversion POC.

OpenVoice does not synthesize Indonesian natively. This tool can first extract
and save a speaker profile from a reference recording, then use that profile
later to convert Indonesian TTS audio.
"""
from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path,
                        help="Clean reference voice recording for the target voice")
    parser.add_argument("--source", type=Path,
                        help="Indonesian TTS source audio; omit for profile extraction only")
    parser.add_argument("--output", type=Path, help="Converted output WAV path")
    parser.add_argument("--profile-output", type=Path,
                        default=Path("storage/user_voice_embedding.pth"),
                        help="Where to save the extracted speaker embedding")
    parser.add_argument("--profile-only", action="store_true",
                        help="Extract and save the speaker profile without converting audio")
    parser.add_argument("--converter-dir", type=Path, default=Path("checkpoints_v2/converter"),
                        help="OpenVoice V2 converter checkpoint directory")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.reference.is_file():
        raise SystemExit(f"reference audio file does not exist: {args.reference}")
    if not args.profile_only:
        if args.source is None or not args.source.is_file():
            raise SystemExit("--source must point to an existing Indonesian TTS audio file")
        if args.output is None:
            raise SystemExit("--output is required when --profile-only is not used")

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

    converter = ToneColorConverter(str(config_path), device=device)
    converter.load_ckpt(str(checkpoint_path))

    # OpenVoice V2 extracts a tone-colour embedding from one or more reference files.
    args.profile_output.parent.mkdir(parents=True, exist_ok=True)
    target_se = converter.extract_se(
        [str(args.reference)], se_save_path=str(args.profile_output)
    )
    if not args.profile_output.is_file() or args.profile_output.stat().st_size == 0:
        raise SystemExit("OpenVoice did not save a non-empty speaker profile")
    print(f"Speaker profile saved to: {args.profile_output}")

    if args.profile_only:
        print("Profile extraction completed; no speech conversion was requested.")
        print(f"Device: {device}")
        return 0

    source_se = converter.extract_se([str(args.source)])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    converter.convert(
        audio_src_path=str(args.source),
        src_se=source_se,
        tgt_se=target_se,
        output_path=str(args.output),
        message="Indonesian OpenVoice POC",
    )
    if not args.output.is_file() or args.output.stat().st_size == 0:
        raise SystemExit("OpenVoice did not produce a non-empty converted audio file")
    print(f"Converted audio saved to: {args.output}")
    print(f"Device: {device}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
