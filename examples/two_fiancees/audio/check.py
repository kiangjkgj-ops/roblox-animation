"""listens to every finished line by itself and compares it with the script"""
import json,glob,re,numpy as np,soundfile as sf,sherpa_onnx
from scipy.signal import resample_poly
d=glob.glob('/opt/kokoro/asr/sherpa*')[0]; r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'/encoder.int8.onnx',decoder=d+'/decoder.int8.onnx',joiner=d+'/joiner.int8.onnx',tokens=d+'/tokens.txt',model_type='nemo_transducer',num_threads=2)
n=lambda s:re.sub(r"[^a-z' ]","",s.lower().replace("é","e").replace("-"," ")).split()
for l in json.load(open('audio/lines.json')):
    a,sr=sf.read(f"audio/vo/{l['id']}.wav"); s=r.create_stream(); s.accept_waveform(16000,np.concatenate([np.zeros(4800),resample_poly(a,1,3),np.zeros(8000)]).astype('float32')); r.decode_stream(s); t=s.result.text
    if n(t)!=n(l['text'].replace('...',' ')): print(l['id'],'|',l['text'],'|',t)
print('checked')
