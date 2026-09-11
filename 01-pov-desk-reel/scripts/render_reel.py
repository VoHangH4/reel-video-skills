import os
import sys
import subprocess
import argparse

sys.stdout.reconfigure(encoding='utf-8')

FONT = "C\\:/Windows/Fonts/segoeuib.ttf"
DEFAULT_BGM = os.path.join(os.path.dirname(__file__), "..", "assets", "audio", "cozy_piano_bed.wav")

def run_cmd(cmd):
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8")
    if res.returncode != 0:
        print("ERROR:", res.stderr)
        raise RuntimeError(res.stderr)
    return res.stdout

def render_reel(video_in, audio_in, bgm_in, output_file, segments, watermark="Võ Hằng • Mẹ Xanh Lá"):
    temp_dir = os.path.join(os.path.dirname(output_file), "temp_render_reel")
    os.makedirs(temp_dir, exist_ok=True)
    
    # 1. Denoise and normalize voice
    voice_clean = os.path.join(temp_dir, "voice_clean.wav")
    print("[1/4] Denoising and normalizing voiceover...")
    cmd_voice = (
        f'ffmpeg -y -i "{audio_in}" '
        f'-af "highpass=f=80,lowpass=f=11000,afftdn=nr=16:nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11" '
        f'"{voice_clean}"'
    )
    run_cmd(cmd_voice)
    
    # 2. Watermark filter
    watermark_file = os.path.join(temp_dir, "watermark.txt")
    with open(watermark_file, "wb") as wf:
        wf.write(watermark.encode("utf-8"))
    watermark_escaped = watermark_file.replace("\\", "/").replace(":", "\\:")
    
    watermark_filter = (
        f"drawtext=fontfile='{FONT}':textfile='{watermark_escaped}':"
        f"fontcolor=0xE0E0E0:fontsize=14:"
        f"box=1:boxcolor=0x1E1E1E@0.65:boxborderw=6:"
        f"x=w-text_w-20:y=25"
    )
    
    # 3. Render video segments
    seg_files = []
    print(f"[2/4] Cutting and captioning {len(segments)} segments...")
    for idx, seg in enumerate(segments):
        out_seg = os.path.join(temp_dir, f"seg_{idx:02d}.mp4")
        seg_files.append(out_seg)
        
        draw_filters = [watermark_filter]
        for line_idx, line in enumerate(seg.get("lines", [])):
            text_file = os.path.join(temp_dir, f"text_{idx:02d}_{line_idx:02d}.txt")
            clean_line = line["text"].strip().replace("\r", "").replace("\n", "")
            with open(text_file, "wb") as tf:
                tf.write(clean_line.encode("utf-8"))
            
            text_file_escaped = text_file.replace("\\", "/").replace(":", "\\:")
            y_expr = f"{seg['base_y']}{line.get('y_offset', 0):+d}"
            
            draw_filter = (
                f"drawtext=fontfile='{FONT}':textfile='{text_file_escaped}':"
                f"fontcolor=white:fontsize={line['fontsize']}:"
                f"box=1:boxcolor={seg['boxcolor']}:boxborderw=10:"
                f"x=(w-text_w)/2:y={y_expr}"
            )
            draw_filters.append(draw_filter)
        
        combined_draw = ",".join(draw_filters)
        cmd = (
            f'ffmpeg -y -ss {seg["start"]} -t {seg["duration"]} -i "{video_in}" '
            f'-vf "scale=480:854:force_original_aspect_ratio=increase,crop=480:854,{combined_draw}" '
            f'-c:v libx264 -pix_fmt yuv420p -r 30 -an "{out_seg}"'
        )
        run_cmd(cmd)
        
    # Concat
    concat_list_path = os.path.join(temp_dir, "concat_list.txt")
    with open(concat_list_path, "w", encoding="utf-8", newline="\n") as f:
        for sf in seg_files:
            escaped_sf = sf.replace("\\", "/")
            f.write(f"file '{escaped_sf}'\n")
            
    video_only = os.path.join(temp_dir, "video_only.mp4")
    print("[3/4] Concatenating video segments...")
    concat_cmd = f'ffmpeg -y -f concat -safe 0 -i "{concat_list_path}" -c copy "{video_only}"'
    run_cmd(concat_cmd)
    
    # 4. Audio Mixing (Voice + BGM Ducking)
    print("[4/4] Mixing audio with Cozy Piano background music...")
    final_cmd = (
        f'ffmpeg -y -i "{video_only}" -i "{voice_clean}" -stream_loop -1 -i "{bgm_in}" '
        f'-filter_complex "[2:a]volume=0.08,afade=t=in:st=0:d=1,afade=t=out:st=32.4:d=2.0[bgm]; '
        f'[1:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]" '
        f'-map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k -shortest "{output_file}"'
    )
    run_cmd(final_cmd)
    
    # Cleanup temp
    for root, dirs, files in os.walk(temp_dir, topdown=False):
        for name in files:
            os.remove(os.path.join(root, name))
        for name in dirs:
            os.rmdir(os.path.join(root, name))
    os.rmdir(temp_dir)
    print(f"SUCCESS! Output saved to: {output_file}")

if __name__ == "__main__":
    print("POV Desk Reel Engine ready.")
