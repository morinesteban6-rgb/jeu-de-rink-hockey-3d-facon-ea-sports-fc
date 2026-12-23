import subprocess,glob,sys
C=['f1','f2','f3','f4','f5','f6','f7'];n=[len(glob.glob(f'{c}/*.jpg')) for c in C];print(n)
assert n==[210,140,95,210,265,280,165],n
X=4;n[6]=138;a=['ffmpeg','-v','error','-y']
for c in C:a+=['-framerate','30','-pattern_type','glob','-i',c+'/*.jpg']
a+=['-framerate','30','-start_number','755','-i','../tz/o/%04d.jpg'];n.append(145)
for c in C:a+=['-i',c+'.wav']
a+=['-ss',str(755/30),'-i','../tz/son.wav']
f=[];K=len(n)
for i in range(K):
  f.append(f'[{i}:v]scale=1920:1080:in_range=pc:out_range=tv:out_color_matrix=bt709,setsar=1,fps=30,trim=end_frame={n[i]},format=yuv420p,settb=1/30[v{i}]')
  g='aresample=48000,' ;f.append(f'[{K+i}:a]{g}apad,atrim=0:{n[i]/30:.5f},asetpts=PTS-STARTPTS{",volume=1.7" if i==6 else ""}[a{i}]')
t=n[0]/30;v='v0';u='a0'
for i in range(1,K):
  d=(12 if i==K-1 else X)/30;t-=d
  f.append(f'[{v}][v{i}]xfade=transition=fade:duration={d:.5f}:offset={t:.5f}[w{i}]');f.append(f'[{u}][a{i}]acrossfade=d={d:.5f}:c1=qsin:c2=qsin[b{i}]');v=f'w{i}';u=f'b{i}';t+=n[i]/30
f.append(f'[{u}]volume=5dB,alimiter=limit=0.84:level=0,afade=t=in:d=0.15,afade=t=out:st={t-.8:.3f}:d=0.8[z]');print('durée',t)
a+=['-filter_complex',';'.join(f),'-map',f'[{v}]','-map','[z]','-t',f'{t:.4f}','-c:v','libx264','-preset','fast','-crf','22','-maxrate','7M','-bufsize','14M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]]
sys.exit(subprocess.run(a).returncode)
