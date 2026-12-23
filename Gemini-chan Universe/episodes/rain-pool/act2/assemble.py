"""Rebuild the second act and the continuous two-act review with FFmpeg + libass."""
import os
from pathlib import Path
import subprocess as sp

os.chdir(Path(__file__).resolve().parent)


def run(*args):
    sp.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
            '-filter_complex_threads', '3', *args], check=True)


video = ['-r', '24', '-c:v', 'libx264', '-threads', '6', '-crf', '15', '-preset', 'fast',
         '-pix_fmt', 'yuv420p']
encode = [*video, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart']

# Frame ranges are zero-based and exclude the out point. One continuous source
# per character through each exchange keeps the gestures and lighting matched.
cuts = [
    (0, 0, 7, 'setpts=2*PTS,fps=24,trim=end_frame=12,crop=736:414:286:60,'),  # held reaction on twos
    (0, 12, 38, ''),                        # cut past the phone appearing in her palm
    (0, 38, 72, 'crop=704:396:0:136,'),     # map
    (0, 72, 109, ''),                       # question
    (1, 2, 79, ''),                         # driver
    (2, 0, 34, ''),                         # immediate reply
    (1, 113, 144, 'crop=1024:576:112:32,'), # dry retort
    (2, 62, 78, 'crop=928:522:100:34,'),    # silent beat and phone dropping
    (2, 84, 116, ''),                       # back to the window
]
assert 5 + sum(end - start for _, start, end, _ in cuts) == 548 - 249
filters = []
for index, (src, start, end, crop) in enumerate(cuts):
    filters.append(f'[{src}:v]trim=start_frame={start}:end_frame={end},'
                   f'setpts=PTS-STARTPTS,{crop}scale=1280:720:flags=lanczos,'
                   f'setsar=1,format=yuv420p[c{index}]')
inputs = ''.join(f'[c{i}]' for i in range(len(cuts)))
filters.extend([
    inputs + f'concat=n={len(cuts)}:v=1:a=0,settb=1/24,setpts=N,split[clean][sub]',
    '[sub]ass=act2.ass[title]',
    '[3:a]atrim=start=10.375:end=22.833333,asetpts=PTS-STARTPTS,asplit[s1][s2]',
])
run('-i', 'shots/Passenger.mp4', '-i', 'shots/Driver.mp4', '-i', 'shots/Reply.mp4',
    '-i', '../previs/Mix.wav', '-filter_complex', ';'.join(filters),
    '-map', '[clean]', '-map', '[s1]', *encode, 'RainPool-02-clean.mp4',
    '-map', '[title]', '-map', '[s2]', *encode, 'RainPool-02.mp4')

run('-i', '../previs/RainPool.mp4', '-i', 'RainPool-02.mp4', '-filter_complex',
    '[0:v]trim=start_frame=249:end_frame=548,setpts=PTS-STARTPTS,scale=960:540,setsar=1[left];'
    '[1:v]scale=960:540,setsar=1[right];[left][right]hstack=shortest=1[v]',
    '-map', '[v]', '-map', '1:a', *video, '-c:a', 'copy', '-movflags', '+faststart',
    'RainPool-02-compare.mp4')

# Use one uninterrupted audio master across the cut, avoiding AAC padding.
run('-i', '../act1/RainPool-01.mp4', '-i', 'RainPool-02.mp4', '-i', '../previs/Mix.wav',
    '-filter_complex', '[0:v][1:v]concat=n=2:v=1:a=0,settb=1/24,setpts=N[v];'
    '[2:a]atrim=end=22.833333,asetpts=PTS-STARTPTS[a]',
    '-map', '[v]', '-map', '[a]', *encode, 'RainPool-01-02.mp4')
