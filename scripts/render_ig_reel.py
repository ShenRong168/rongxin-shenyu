#!/usr/bin/env python3
"""Render a captioned 4:5 Ken Burns Instagram Reel without ffmpeg drawtext."""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1350, 30
FONT = "/System/Library/Fonts/STHeiti Medium.ttc"
MAX_CAPTION_WIDTH = 850
FORBIDDEN_LINE_START = "。，、；：！？．…）」』】〉》〕〗"
CAPTION_OVERLAY_Y = 875
MIN_ORPHAN_LINE_LENGTH = 5


def run(command):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr[-2000:])
    return result


def wrap_caption_line(line, draw, font):
    wrapped, current = [], ""
    for character in line:
        if current and draw.textlength(current + character, font=font) > MAX_CAPTION_WIDTH:
            if character in FORBIDDEN_LINE_START:
                current += character
            else:
                wrapped.append(current)
                current = character
        else:
            current += character
    if current:
        wrapped.append(current)

    for index in range(1, len(wrapped)):
        while len(wrapped[index]) < MIN_ORPHAN_LINE_LENGTH and len(wrapped[index - 1]) > 1:
            wrapped[index] = wrapped[index - 1][-1] + wrapped[index]
            wrapped[index - 1] = wrapped[index - 1][:-1]
    return wrapped


def caption_layout(lines):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    text_font = ImageFont.truetype(FONT, 48)
    tag_font = ImageFont.truetype(FONT, 28)
    wrapped = []
    for line in lines:
        wrapped.extend(wrap_caption_line(line, draw, text_font))
    line_height = 62
    text_y = 52
    glyph_bottom = draw.textbbox((0, 0), "測", font=text_font)[3]
    text_bottom = text_y + (len(wrapped) - 1) * line_height + glyph_bottom
    tag_y = text_bottom + 16
    tag_bottom = tag_y + draw.textbbox((0, 0), "榮心紳語", font=tag_font)[3]
    panel_bottom = tag_bottom + 25
    return {
        "wrapped": wrapped,
        "text_y": text_y,
        "text_bottom": text_bottom,
        "tag_y": tag_y,
        "panel_bottom": panel_bottom,
        "card_height": panel_bottom + 25,
        "text_font": text_font,
        "tag_font": tag_font,
    }


def caption_card(lines, path):
    layout = caption_layout(lines)
    card = Image.new("RGBA", (W, layout["card_height"]), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle((55, 25, 1025, layout["panel_bottom"]), radius=30, fill=(23, 62, 53, 205))
    y = layout["text_y"]
    for line in layout["wrapped"]:
        width = draw.textlength(line, font=layout["text_font"])
        draw.text(((W - width) / 2, y), line, font=layout["text_font"], fill=(246, 240, 229, 255))
        y += 62
    tag = "榮心紳語  InnerDialogueStudio"
    width = draw.textlength(tag, font=layout["tag_font"])
    draw.text(((W - width) / 2, layout["tag_y"]), tag, font=layout["tag_font"], fill=(201, 168, 106, 255))
    card.save(path)


def render_reel(image_path, output_path, captions, duration=15.0, audio_path=None):
    image_path, output_path = Path(image_path), Path(output_path)
    if not image_path.is_file():
        raise FileNotFoundError(image_path)
    if audio_path is not None:
        audio_path = Path(audio_path)
        if not audio_path.is_file():
            raise FileNotFoundError(audio_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    frames = round(duration * FPS)
    with tempfile.TemporaryDirectory(prefix="ig-reel-") as directory:
        work = Path(directory)
        base, card = work / "base.mp4", work / "caption.png"
        caption_card(captions, card)
        run([
            "ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(image_path),
            "-vf", f"scale={W}:{H},zoompan=z='min(zoom+0.00035,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},format=yuv420p",
            "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(base),
        ])
        render_command = [
            "ffmpeg", "-y", "-i", str(base), "-loop", "1", "-i", str(card),
        ]
        filter_complex = f"[0:v][1:v]overlay=0:{CAPTION_OVERLAY_Y}:enable='between(t,0.7,{duration})'[video]"
        if audio_path is not None:
            render_command.extend(["-stream_loop", "-1", "-i", str(audio_path)])
            filter_complex += f";[2:a]volume=0.18,atrim=duration={duration},asetpts=N/SR/TB[audio]"
        render_command.extend(["-filter_complex", filter_complex, "-map", "[video]"])
        if audio_path is not None:
            render_command.extend(["-map", "[audio]", "-c:a", "aac", "-b:a", "160k"])
        else:
            render_command.append("-an")
        render_command.extend([
            "-t", str(duration), "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-b:v", "8M", "-movflags", "+faststart", str(output_path),
        ])
        run(render_command)
    decoded = run(["ffmpeg", "-v", "error", "-i", str(output_path), "-f", "null", "-"])
    if decoded.stderr.strip():
        raise RuntimeError(f"decode check failed: {decoded.stderr}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--caption", required=True, nargs="+")
    parser.add_argument("--duration", type=float, default=15.0)
    parser.add_argument("--audio", type=Path)
    args = parser.parse_args()
    render_reel(args.image, args.output, args.caption, args.duration, args.audio)


if __name__ == "__main__":
    main()
