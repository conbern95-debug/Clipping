import asyncio, re, subprocess, tempfile, json
from pathlib import Path
import streamlit as st
import whisper
import edge_tts
import yt_dlp

st.set_page_config(page_title='ClipForge AI V2', page_icon='🎬')
st.title('🎬 ClipForge AI V2')
st.caption('YouTube URL or MP4 upload • commentary draft • synthetic British voiceover • captioned vertical clips')
url=st.text_input('YouTube video URL (only if you have permission to download and reuse it)')
upload=st.file_uploader('Or upload a video',type=['mp4','mov','mkv'])
rights=st.checkbox('I confirm I have permission to download, edit and reuse this footage.')
count=st.slider('Number of clips',1,5,2)
length=st.slider('Clip duration (seconds)',20,60,35)
angle=st.text_input('Your original commentary angle',placeholder='Explain what the challenge reveals about strategy and decision-making')
voice=st.selectbox('AI narrator',['en-GB-RyanNeural','en-GB-ThomasNeural','en-GB-SoniaNeural'])

def run(cmd):
    p=subprocess.run(cmd,capture_output=True,text=True)
    if p.returncode: raise RuntimeError(p.stderr[-1600:])
    return p.stdout

def ts(t):
    return f'{int(t//3600):02}:{int(t%3600//60):02}:{t%60:06.3f}'.replace('.',',')

def srt(segs,a,b,path):
    with open(path,'w',encoding='utf-8') as f:
        j=0
        for seg in segs:
            x=max(a,seg['start']); y=min(b,seg['end'])
            if y<=x:continue
            j+=1
            f.write(f"{j}\n{ts(x-a)} --> {ts(y-a)}\n{seg['text'].strip()}\n\n")

def choose(segs,duration,length,n):
    scores=[]
    for seg in segs:
        a=max(0,min(seg['start'],max(0,duration-length)))
        b=min(duration,a+length)
        txt=' '.join(s['text'] for s in segs if a<=s['start']<b)
        score=sum(txt.lower().count(w) for w in ('why','how','but','never','biggest','actually','what','imagine','secret'))+min(len(txt)/400,2)
        scores.append((score,a,b,txt))
    selected=[]
    for item in sorted(scores,reverse=True):
        if all(max(0,min(item[2],x[2])-max(item[1],x[1]))<length*.2 for x in selected):
            selected.append(item)
            if len(selected)==n:break
    return selected

def draft(txt,angle):
    # Honest templated draft, not an LLM: edit to add real original insight.
    topic=(angle.strip() or 'the decisions behind this moment').rstrip('.')
    return f"Here's what caught my attention about {topic}. Look closely at what happens next. The interesting question isn't just what happens, but why it matters. What would you do differently?"

if st.button('Generate clips',type='primary'):
    if not rights:st.error('Please confirm you have permission to reuse the footage.');st.stop()
    if not (url.strip() or upload):st.error('Provide a URL or upload a video.');st.stop()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp); src=d/'source.mp4'
        try:
            if upload:
                src.write_bytes(upload.getbuffer())
            else:
                with st.spinner('Downloading authorised source video...'):
                    opts={'format':'best[ext=mp4]/best','outtmpl':str(d/'source.%(ext)s'),'noplaylist':True,'quiet':True,'max_filesize':300*1024*1024}
                    with yt_dlp.YoutubeDL(opts) as ydl:ydl.download([url.strip()])
                    files=list(d.glob('source.*'))
                    if not files:raise RuntimeError('Download failed or unsupported video format.')
                    src=files[0]
            duration=float(json.loads(run(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(src)]))['format']['duration'])
            with st.spinner('Transcribing video...'):
                result=whisper.load_model('tiny').transcribe(str(src),fp16=False)
            selections=choose(result['segments'],duration,length,count)
            if not selections:st.error('No speech found.');st.stop()
            st.warning('Narration scripts are templates, not fully AI-written analysis. Edit and review each draft before publishing.')
            for i,(_,a,b,txt) in enumerate(selections,1):
                script=draft(txt,angle)
                st.subheader(f'Clip {i} • {a:.0f}–{b:.0f} seconds')
                st.text_area('Narration draft (for review)',script,key=f'script{i}')
                audio=d/f'voice{i}.mp3'; subs=d/f'clip{i}.srt'; out=d/f'clip{i}.mp4'
                with st.spinner(f'Rendering clip {i}...'):
                    asyncio.run(edge_tts.Communicate(script,voice).save(str(audio)))
                    srt(result['segments'],a,b,subs)
                    # center crop, source speech ducked, voiceover starts at beginning
                    vf=f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,subtitles={subs.as_posix()}"
                    run(['ffmpeg','-y','-ss',str(a),'-i',str(src),'-i',str(audio),'-t',str(b-a),'-filter_complex','[0:v]'+vf+'[v];[0:a]volume=0.15[bg];[1:a]apad[vo];[bg][vo]amix=inputs=2:duration=first[a]','-map','[v]','-map','[a]','-c:v','libx264','-preset','ultrafast','-crf','28','-c:a','aac',str(out)])
                st.video(str(out))
                st.download_button(f'Download clip {i}',out.read_bytes(),file_name=f'clip_{i}.mp4',mime='video/mp4',key=f'dl{i}')
                st.caption('Source excerpt: '+re.sub(r'\s+',' ',txt)[:180])
        except Exception as e:
            st.error(f'Processing failed: {e}')
            st.info('Free Streamlit hosting may run out of RAM or CPU. Try a shorter video or use the upload option. YouTube may block server-side downloads.')
