"""Independent check: transcribe the narration and compare it with script.txt."""
import re, difflib, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2)
import subprocess,numpy as np
au=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
s,_=m.transcribe(au,word_timestamps=True,beam_size=3)
W=[(w.word.strip(),w.start) for x in s for w in x.words]
n=lambda x:re.sub(r"[^a-z]","",x.lower())
a=[n(w) for w in open('script.txt').read().split()]; b=[n(w) for w,_ in W]
print('script words',len(a),'heard',len(b))
bad=[(o[0],a[o[1]:o[2]],b[o[3]:o[4]]) for o in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if o[0]!='equal']
print('differences',bad)
import json; timings=type("T",(),dict(times=json.load(open("timings.json"))["times"]))
if len(a)==len(b): 
    d=[abs(timings.times[i][0]-W[i][1]) for i in range(len(a))]; print('max start-time difference %.2f s, mean %.3f'%(max(d),sum(d)/len(d)))
