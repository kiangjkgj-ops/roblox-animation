import sys, os, subprocess, story
idx = [int(x) for x in sys.argv[1].split(',')]
os.makedirs('/home/claude/prod/out', exist_ok=True)
for k in idx:
    sh = story.SHOTS[k]
    f0, f1 = round(sh['t0']*story.FPS), round(sh['t1']*story.FPS)
    tmp = '/home/claude/prod/out/shot%02d.tmp.mp4' % k
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-',
        '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','30', tmp], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        p.stdin.write(story.frame(i).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.rename(tmp, tmp.replace('.tmp', ''))
    print('shot', k, f1-f0, 'frames', flush=True)
