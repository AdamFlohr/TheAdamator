"""Shared FFmpeg settings for The Adamator's hall and character renderers."""
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

FPS = Fraction(24000, 1001)


def command(output, width, source_width=None, depth=False):
    ext = Path(output).suffix.lower()
    if ext not in ('.mp4', '.mov') or (depth and ext != '.mp4'):
        raise ValueError('Choose .mp4 for H.264 or .mov for ProRes 422 HQ. Depth requires .mp4.')
    source_width = source_width or width
    hq = ext == '.mov'
    source = 'gray' if depth else ('rgb48le' if hq else 'rgb24')
    pixel = 'yuv422p10le' if hq else 'yuv420p'
    scale = f'scale={width}:{width * 9 // 16}:flags=lanczos+accurate_rnd:in_range=full:out_range=tv:out_color_matrix=bt709'
    if hq:
        codec = ['-c:v', 'prores_ks', '-profile:v', '3', '-tag:v', 'apch',
                 '-bsf:v', 'prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709']
    else:
        codec = ['-c:v', 'libx264', '-preset', 'veryfast']
        if depth or width < 3840:
            codec += ['-crf', '11' if depth else '16']
        else:
            codec += ['-b:v', '90M', '-maxrate', '100M', '-bufsize', '80M', '-x264-params', 'vbv-init=0.8']
    return [
        'ffmpeg', '-v', 'error', '-n', '-f', 'rawvideo', '-pix_fmt', source,
        '-s', f'{source_width}x{source_width * 9 // 16}', '-framerate', str(FPS), '-i', '-',
        '-vf', f'{scale},format={pixel},setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-color_range', 'tv', '-an', *codec, '-threads', '4',
        '-video_track_timescale', '24000', '-movflags', '+faststart+write_colr', str(output)
    ]


def verify(output, width, count):
    data = subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams', '-of', 'json', str(output)
    ])
    s = json.loads(data)['streams'][0]
    expected = dict(width=width, height=width * 9 // 16, nb_frames=str(count),
                    avg_frame_rate=str(FPS), r_frame_rate=str(FPS),
                    color_space='bt709', color_transfer='bt709', color_primaries='bt709')
    if Path(output).suffix.lower() == '.mov':
        expected.update(codec_name='prores', profile='HQ', codec_tag_string='apch', pix_fmt='yuv422p10le')
    else:
        expected.update(codec_name='h264', pix_fmt='yuv420p')
    for key, value in expected.items():
        if s.get(key) != value:
            raise RuntimeError(f'{key} expected {value}, got {s.get(key)}')


if __name__ == '__main__':
    # The shell renderer supplies raw frames over stdin.
    if sys.argv[1] == 'count':
        print(round(Fraction(sys.argv[2]) * FPS))
    else:
        output, source, width, mode, count = sys.argv[1:]
        subprocess.run(command(output, int(width), int(source), mode == 'depth'), check=True)
        verify(output, int(width), int(count))
