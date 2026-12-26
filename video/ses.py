# Usage: python3 ses.py voice.mp3   (needs a.wav from montaj.py and Sonuncu_Zeng.mp4)
import sys, subprocess, wave, numpy as np
R=44100
def load(path,ss=None,to=None,af='anull'):
    cut=[] if ss is None else ['-ss',str(ss),'-to',str(to)]
    raw=subprocess.run(['ffmpeg','-v','error',*cut,'-i',path,'-af',af,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).astype(float)
phone='highpass=f=350,lowpass=f=3200,aecho=0.8:0.7:60:0.25'
door='lowpass=f=2400,aecho=0.8:0.75:90|170:0.4|0.25,apad=pad_dur=0.3'
ghost=f'asetrate={R}*0.82,aresample={R},atempo=1.1,aecho=0.8:0.85:120|260:0.5|0.3,apad=pad_dur=0.5'
dry='anull'
# (start in voice file, end, time in video, effect)
L=[(0,2.43,8.5,dry),(2.88,4.44,14,dry),(4.99,6.12,31,dry),(6.50,8.25,34.8,dry),(8.74,11.20,38.2,phone),(11.55,12.54,43.3,phone),
(13.05,15.25,47.3,dry),(15.70,17.61,60,door),(18.10,19.51,66.2,dry),(19.96,20.85,70.5,door),(21.32,23.98,74,dry),(24.45,26.30,80.8,dry),
(26.76,28.78,84.7,phone),(29.24,31.34,91,dry),(31.79,32.87,105,ghost),(33.35,34.10,109.2,dry),(34.49,35.59,113,dry),(35.93,37.88,116.6,dry),(38.33,40.90,124,phone)]
w=wave.open('a.wav'); bg=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32767
voice=np.zeros(len(bg)); duck=np.ones(len(bg))
for s,e,at,fx in L:
    x=load(sys.argv[1],max(0,s-0.08),e+0.12,f'aresample={R},'+fx)
    f=int(.02*R); x=x.copy(); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
    x*=min(0.11/(np.sqrt(np.mean(x**2))+1e-9),0.85/np.abs(x).max())
    i=int(at*R); voice[i:i+len(x)]+=x[:len(voice)-i]
    duck[max(0,i-int(.2*R)):i+len(x)+int(.2*R)]=0.4
k=int(.25*R); c=np.cumsum(np.pad(duck,(k//2,k-k//2),mode='edge')); duck=(c[k:]-c[:-k])/k
mix=np.clip(bg*duck+voice,-0.98,0.98)
with wave.open('mix.wav','wb') as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(R); o.writeframes((mix*32767).astype(np.int16).tobytes())
subprocess.run('ffmpeg -y -v error -i Sonuncu_Zeng.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart Sonuncu_Zeng_sesli.mp4',shell=True,check=True)
