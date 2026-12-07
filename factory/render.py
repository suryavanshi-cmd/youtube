"""Generate original text-card video previews; no network or publishing."""
import math
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path

def run(args, cwd):
    subprocess.run(args, cwd=cwd, check=True)

def render(brief, destination, font=None, tts="none", voice=None):
    for binary in ("ffmpeg", "ffprobe"):
        if not shutil.which(binary):
            raise ValueError(f"Install {binary} before rendering")
    if tts != "none" and not shutil.which(tts):
        raise ValueError(f"Install {tts} or select --tts none")
    if tts != "none" and not voice:
        raise ValueError("Explicit compatible narration voice is required")
    out = Path(destination).expanduser().resolve()
    if out.suffix.lower() != ".mp4":
        raise ValueError("Output must be MP4")
    if out.exists():
        raise ValueError("Refusing to overwrite existing output")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="factory-", dir=out.parent) as tmp:
        work = Path(tmp)
        font_filter = ""
        if font:
            source = Path(font).expanduser()
            if not source.is_file():
                raise ValueError("Font file not found")
            shutil.copyfile(source, work / "font.ttf")
            font_filter = ":fontfile=font.ttf"
        for i, scene in enumerate(brief["scenes"]):
            seconds = scene["seconds"]
            (work / "card.txt").write_text(textwrap.fill(scene["text"], width=23, break_long_words=False), encoding="utf-8")
            (work / "narration.txt").write_text(scene["narration"], encoding="utf-8")
            audio = ["-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]
            if tts != "none":
                if tts == "say":
                    audio_file = "speech.aiff"
                    run(["say","-v",voice,"-o",audio_file,"-f","narration.txt"], work)
                else:
                    audio_file = "speech.wav"
                    run(["espeak-ng","-v",voice,"-w",audio_file,"-f","narration.txt"], work)
                duration = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",audio_file], cwd=work, text=True)
                seconds = max(seconds, math.ceil(float(duration)) + 1)
                if seconds > 20:
                    raise ValueError("Narration too long; shorten scene")
                audio = ["-i",audio_file]
            filt = "drawtext=textfile=card.txt:expansion=none:fontsize=64:fontcolor=white:line_spacing=22:x=(w-text_w)/2:y=(h-text_h)/2" + font_filter
            run(["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-f","lavfi","-i","color=c=0x17243a:s=1080x1920:r=30",*audio,"-vf",filt,"-af","apad","-t",str(seconds),"-c:v","libx264","-preset","fast","-crf","23","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-ac","2","-movflags","+faststart",f"scene{i}.mp4"], work)
        (work / "concat.txt").write_text("".join(f"file 'scene{i}.mp4'\n" for i in range(len(brief["scenes"]))), encoding="utf-8")
        run(["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-f","concat","-safe","1","-i","concat.txt","-c","copy","-movflags","+faststart","preview.mp4"], work)
        # Create destination exclusively so an existing preview is not overwritten.
        with out.open("xb") as target, (work / "preview.mp4").open("rb") as source:
            shutil.copyfileobj(source, target)
    return out
