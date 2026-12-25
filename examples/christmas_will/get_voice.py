"""One continuous narration take from ElevenLabs with character timings -> audio/take.mp3, audio/take.json"""
import json, urllib.request, base64, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
t=open('script.txt',encoding='utf8').read().strip()
voice=sys.argv[1]
body=dict(text=t,model_id='eleven_v4',voice_settings=dict(stability=0.42,similarity_boost=0.8,style=0.4,speed=float(sys.argv[2])))
r=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps?output_format=mp3_44100_128'%voice,data=json.dumps(body).encode(),headers={'xi-api-key':'proxy-injected','Content-Type':'application/json'})
try: d=json.load(urllib.request.urlopen(r,timeout=100))
except urllib.error.HTTPError as e: sys.exit(e.read()[:500])
open('audio/take.mp3','wb').write(base64.b64decode(d['audio_base64']))
json.dump(d['alignment'],open('audio/take.json','w'))
print(d['alignment']['character_end_times_seconds'][-1])
