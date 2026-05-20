#!/usr/bin/env python3
"""Build a realistic football crossbar-hit video from keyframe images."""

from pathlib import Path
import subprocess
import shutil

ASSETS = Path("/opt/cursor/artifacts/assets")
OUT_DIR = Path("/opt/cursor/artifacts")
TMP = OUT_DIR / "tmp_segments"
VIDEO_OUT = OUT_DIR / "football_crossbar_hit.mp4"
DEMO_OUT = OUT_DIR / "recording_demo.mp4"

FPS = 30
W, H = 1920, 1080

# image, duration, zoom expression over normalized time t in [0,1]
SEGMENTS = [
    ("frame01_kick.png", 1.5, "1+0.08*t"),
    ("frame02_ball_flight.png", 1.1, "1.05+0.1*t"),
    ("frame03_crossbar_hit.png", 0.9, "1.12+0.1*t-0.05*t*t"),
    ("frame04_reaction.png", 2.3, "1+0.05*t"),
]


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def segment_filter(z_expr: str, frames: int) -> str:
    z = z_expr.replace("t", "on/" + str(max(frames - 1, 1)))
    return (
        f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)-0.04*ih':"
        f"d={frames}:s={W}x{H}:fps={FPS},"
        f"eq=contrast=1.06:saturation=1.1"
    )


def render_segment(name: str, duration: float, z_expr: str, out: Path) -> None:
    frames = int(duration * FPS)
    img = ASSETS / name
    run([
        "ffmpeg", "-y", "-loop", "1", "-i", str(img),
        "-vf", segment_filter(z_expr, frames),
        "-frames:v", str(frames),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        str(out),
    ])


def concat_with_xfade(segments: list[Path], out: Path) -> None:
    inputs = []
    for s in segments:
        inputs.extend(["-i", str(s)])

    # Chain xfade transitions (0.15s each)
    fade = 0.15
    filters = []
    prev = "[0:v]"
    offset = 0.0
    for i in range(1, len(segments)):
        dur_cmd = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(segments[i - 1]),
        ]
        dur = float(subprocess.check_output(dur_cmd, text=True).strip())
        offset += dur - fade
        nxt = f"[v{i}]" if i < len(segments) - 1 else "[vout]"
        filters.append(
            f"{prev}[{i}:v]xfade=transition=fade:duration={fade}:offset={offset:.3f}{nxt}"
        )
        prev = nxt if i < len(segments) - 1 else ""

    fc = ";".join(filters)
    run(["ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[vout]", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", str(out)])


def generate_audio(duration: float) -> Path:
    audio = OUT_DIR / "audio.wav"
    run([
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.018:duration={duration}",
        "-f", "lavfi", "-i", f"anoisesrc=color=white:amplitude=0.01:duration={duration}",
        "-f", "lavfi", "-i", "sine=frequency=90:duration=0.12",
        "-f", "lavfi", "-i", "sine=frequency=1800:duration=0.1",
        "-f", "lavfi", "-i", "sine=frequency=3200:duration=0.06",
        "-filter_complex",
        (
            "[0]highpass=f=180,lowpass=f=2800,volume=2.2[crowd];"
            "[1]highpass=f=3500,volume=1.8[air];"
            "[2]adelay=850|850,asetrate=44100*0.7,aresample=44100,volume=5[kick];"
            "[3]adelay=2480|2480,volume=4[metal];"
            "[4]adelay=2550|2550,volume=2.5[ring];"
            "[crowd][air]amix=inputs=2:duration=first[bg];"
            "[bg][kick][metal][ring]amix=inputs=4:duration=first,"
            f"afade=t=in:st=0:d=0.25,afade=t=out:st={duration-0.6}:d=0.6,atrim=0:{duration}[a]"
        ),
        "-map", "[a]", "-ar", "48000", "-ac", "2", str(audio),
    ])
    return audio


def finalize(video: Path, audio: Path) -> None:
    # Impact shake ~ frame 74 (2.47s at 30fps)
    vf = (
        "zoompan=z='1+0.02*exp(-18*(on-74)*(on-74)/25)':"
        "x='iw/2-(iw/zoom/2)+10*exp(-18*(on-74)*(on-74)/25)*sin(on*2.5)':"
        "y='ih/2-(ih/zoom/2)+7*exp(-18*(on-74)*(on-74)/25)*cos(on*2.5)':"
        f"d=1:s={W}x{H}:fps={FPS},"
        "noise=alls=6:allf=t+u"
    )
    shaken = OUT_DIR / "video_final_silent.mp4"
    run([
        "ffmpeg", "-y", "-i", str(video), "-vf", vf,
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
        str(shaken),
    ])
    run([
        "ffmpeg", "-y", "-i", str(shaken), "-i", str(audio),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", str(VIDEO_OUT),
    ])
    shutil.copy(VIDEO_OUT, DEMO_OUT)


def main() -> None:
    if TMP.exists():
        shutil.rmtree(TMP)
    TMP.mkdir(parents=True)

    parts = []
    for i, (img, dur, z) in enumerate(SEGMENTS):
        p = TMP / f"seg_{i:02d}.mp4"
        render_segment(img, dur, z, p)
        parts.append(p)

    merged = OUT_DIR / "merged.mp4"
    concat_with_xfade(parts, merged)

    probe = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(merged)],
        text=True,
    ).strip())
    audio = generate_audio(probe + 0.2)
    finalize(merged, audio)
    print(f"Created {VIDEO_OUT} ({probe:.1f}s)")


if __name__ == "__main__":
    main()
