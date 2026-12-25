"""take.json (character times) -> timings.json (word times), audio/vo.wav. Adds small story pauses (PAUSES) at the word given."""
import json,subprocess,wave,os,sys
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
d=json.load(open('audio/take.json'))
C,S,E=d['characters'],d['character_start_times_seconds'],d['character_end_times_seconds']
assert all(b>=a for a,b in zip(S,E)), 'take.json end times are lengths, not times'
words=[];times=[];cur='';s=None
for c,a,b in zip(C,S,E):
    if c.isspace():
        if cur: words.append(cur);times.append([s,e])
        cur='';continue
    if not cur: s=a
    cur+=c;e=b
if cur: words.append(cur);times.append([s,e])
if __name__=='__main__':
    for i,(w,t) in enumerate(zip(words,times)):
        g=times[i+1][0]-t[1] if i+1<len(words) else 0
        print('%d:%s@%.2f'%(i,w,t[0]),end=('  <%.2f>\n'%g if g>.25 or w[-1] in '.' else ' '))
