"""SRJ Motion Director • deterministic 5 second logo sting. Python 3.10+."""
import argparse
import math
from pathlib import Path
import subprocess
import tempfile
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageColor, ImageOps

FPS, RATE, LENGTH = 30, 48000, 5
TAU = math.tau
INK = (8, 10, 20)
WHITE = (246, 247, 252)


def ease(t, start, stop):
    u = min(1, max(0, (t-start)/(stop-start)))
    return u**3 * (10 - 15*u + 6*u*u)


def blend(a, b, u):
    return tuple(round(x+(y-x)*u) for x, y in zip(a, b))


def mix(path, preset):
    # Short, non-musical Foley. Pan follows the orbit.
    samples = np.zeros((RATE*LENGTH, 2))
    rng = np.random.default_rng(37)
    for at, gain, pan in [(0.24,.55,-.3),(.94,.6,.6),(1.68,.65,-.7),
                          (2.42,.94,.45),(3.18,.78,0),(3.72,.35,0)]:
        t = np.arange(int(.69*RATE))/RATE
        u = t-.20
        noise = rng.standard_normal(len(t))
        wind = np.convolve(noise, np.hanning(28)/7, mode='same')
        env = np.exp(-(u/.105)**2)
        post = np.maximum(0, u)
        knock = np.sin(TAU*(63*post + 2*(1-np.exp(-post*92))))*np.exp(-post*15)
        tick = noise*(u>=0)*np.exp(-post*285)
        if preset == 'glide':
            tick *= .4
        sound = .23*wind*env + .61*knock + .13*tick
        p = pan*np.tanh(u*9)
        i = round((at-.2)*RATE)
        samples[i:i+len(t)] += sound[:, None]*gain*np.column_stack((1-p,1+p))
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,RATE,0,'NONE',''))
        f.writeframes((np.tanh(samples)*29000).astype('<i2').tobytes())


def frame(src, t, w, h, accent, preset):
    unit = min(w,h)
    def px(v):
        return round(v*unit)
    turn = ease(t,.28,.94) + ease(t,1.02,1.68) + ease(t,1.78,2.42)
    phase = TAU*turn/3 - math.pi/2
    zoom = ease(t,1.78,2.42) - ease(t,2.48,3.18)
    settle = ease(t,2.51,3.18)
    fade = ease(t,3.21,3.72)
    base = blend(INK,accent,ease(t,2.15,2.53))
    im = Image.new('RGB',(w,h),base)
    d = ImageDraw.Draw(im)
    # Overshoot the point of interest and ease the virtual camera home.
    x = w/2 + px(.18*math.cos(phase)*(1-settle))
    y = h/2 + px(.145*math.sin(phase)*(1-settle))
    def circle(cx,cy,r):
        return (cx-r,cy-r,cx+r,cy+r)
    for j in range(8):
        r = px((.26+j*.127)*(1+zoom*.8)+.022*t)
        d.ellipse(circle(x,y,r),outline=blend(base,WHITE,.18-.115*fade),
                  width=max(1,px(.0015)))
    radius = px(.36+.33*zoom)
    for j in range(72):
        a = j*TAU/72 + .31*turn
        l = px(.024 if j%6==0 else .008)
        d.line([(x+math.cos(a)*k,y+math.sin(a)*k) for k in (radius,radius+l)],
               fill=blend(base,WHITE,.5*(1-fade)),width=max(1,px(.002)))
    for j in range(26, -1, -1):
        a = phase-.015*j
        d.ellipse(circle(x+radius*math.cos(a),y+radius*math.sin(a),
                         px((.018-.0006*j)*(1-fade))),
                  fill=blend(base,(255,134,59),(1-j/26)*(1-fade)))
    # The expanding disc bridges the orbital shot and the final lockup.
    disk = px(.234 + .98*zoom + .052*ease(t,0,.24))
    d.ellipse(circle(x,y,disk), fill=blend(accent,base,settle))
    scale = .28 + .042*ease(t,0,.24) + .89*zoom + .158*settle
    scale += .014*math.sin(math.pi*ease(t,3.18,3.72))
    ratio = unit*scale/max(src.size)
    mark = src.resize(tuple(max(1,round(i*ratio)) for i in src.size),Image.Resampling.LANCZOS)
    angle = -360*turn if preset=='spin' else -14*math.sin(phase+math.pi/2)
    if abs(angle%360)>.001:
        mark = mark.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    im.paste(mark,(round(x-mark.width/2),round(y-mark.height/2)),mark)
    return im


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('logo',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--preset', choices=['spin','glide'], default='spin')
    p.add_argument('--format',choices=['reel','square','wide'],default='reel')
    p.add_argument('--color',default='#243EFF')
    p.add_argument('--preview',action='store_true')
    p.add_argument('--mute',action='store_true')
    a = p.parse_args()
    if a.output.suffix.lower()!='.mp4' or a.output.exists():
        p.error('Choose a new .mp4 filename')
    color = ImageColor.getrgb(a.color)
    if len(color)!=3:
        p.error('Use an opaque accent color')
    with Image.open(a.logo,formats=['PNG']) as original:
        logo = ImageOps.exif_transpose(original).convert('RGBA')
    bounds = logo.getchannel('A').getbbox()
    if not bounds:
        p.error('Logo is completely transparent')
    logo = logo.crop(bounds)
    w,h = {'reel':(1080,1920),'square':(1080,1080),'wide':(1920,1080)}[a.format]
    if a.preview:
        w,h=w//3,h//3
    logo.thumbnail((2*min(w,h),)*2,Image.Resampling.LANCZOS)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.output.parent) as tmp:
        audio = Path(tmp)/'fx.wav'
        video = Path(tmp)/'render.mp4'
        cmd = ['ffmpeg','-v','error','-nostdin','-f','rawvideo','-pix_fmt','rgb24',
               '-s',f'{w}x{h}','-r',str(FPS),'-i','pipe:0']
        if not a.mute:
            mix(audio,a.preset)
            cmd += ['-i',str(audio),'-c:a','aac','-b:a','192k']
        cmd += ['-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt',
                'yuv420p','-movflags','+faststart',str(video)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
            for i in range(LENGTH*FPS):
                enc.stdin.write(frame(logo,i/FPS,w,h,color,a.preset).tobytes())
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError('Encoding failed')
        with video.open('rb') as source, a.output.open('xb') as target:
            import shutil
            shutil.copyfileobj(source,target)


if __name__ == '__main__':
    main()
