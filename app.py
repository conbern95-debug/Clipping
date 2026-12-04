import os, tempfile, subprocess, json, re
from pathlib import Path
import streamlit as st
import whisper

st.set_page_config(page_title='ClipForge AI', page_icon='🎬')
st.title('🎬 ClipForge AI')
st.caption('Upload a video you have permission to reuse. Generate vertical captioned clips.')
file = st.file_uploader('Upload MP4 video', type=['mp4','mov','mkv'])
count = st.slider('Number of clips', 1, 10, 5)
length = st.slider('Target length (seconds)', 15, 90, 45)
model_name = st.selectbox('Transcription model', ['tiny','base','small'], index=1)

def run(cmd):
    p=subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode: raise RuntimeError(p.stderr[-1500:])
    return p.stdout

def timestamp(t):
    h=int(t//3600); m=int((t%3600)//60); s=t%60
    return f'{h:02}:{m:02}:{s:06.3f}'.replace('.',',')

def make_srt(segments, start, end, path):
    n=0
    with open(path,'w',encoding='utf-8') as f:
        for seg in segments:
            a=max(start,seg['start']); b=min(end,seg['end'])
            if b<=a: continue
            n+=1
            f.write(f"{n}\n{timestamp(a-start)} --> {timestamp(b-start)}\n{seg['text'].strip()}\n\n")

def candidates(segments, duration, clip_length, n):
    # Transcript-based heuristic, not a promise of virality.
    keywords=['why','how','secret','never','biggest','mistake','actually','surprising','important','imagine','problem','best']
    proposals=[]
    for seg in segments:
        start=max(0,min(seg['start'],max(0,duration-clip_length)))
        end=min(duration,start+clip_length)
        words=' '.join(x['text'] for x in segments if start<=x['start']<end)
        score=sum(words.lower().count(w) for w in keywords)+min(len(words)/500,2)
        proposals.append((score,start,end,words))
    proposals.sort(reverse=True)
    selected=[]
    for item in proposals:
        if all(max(0,min(item[2],x[2])-max(item[1],x[1]))<clip_length*.35 for x in selected):
            selected.append(item)
            if len(selected)==n: break
    return sorted(selected,key=lambda x:x[1])

if file and st.button('Generate clips',type='primary'):
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'source.mp4'; src.write_bytes(file.getbuffer())
        try:
            probe=json.loads(run(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(src)]))
            duration=float(probe['format']['duration'])
            with st.spinner('Transcribing video (may take several minutes)...'):
                model=whisper.load_model(model_name)
                result=model.transcribe(str(src),fp16=False)
            clips=candidates(result['segments'],duration,length,count)
            if not clips: st.error('No speech segments found.')
            else:
                st.info('Clips are selected using a simple transcript heuristic. Review each before publishing.')
                for i,(_,start,end,words) in enumerate(clips,1):
                    srt=Path(tmp)/f'{i}.srt'; out=Path(tmp)/f'clip_{i}.mp4'
                    make_srt(result['segments'],start,end,srt)
                    # Burn subtitles and crop center. Advanced face tracking is not included.
                    vf=f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,subtitles={srt.as_posix()}"
                    run(['ffmpeg','-y','-ss',str(start),'-i',str(src),'-t',str(end-start),'-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','25','-c:a','aac',str(out)])
                    st.subheader(f'Clip {i} | {start:.0f}s–{end:.0f}s')
                    st.video(str(out))
                    st.download_button(f'Download clip {i}',out.read_bytes(),file_name=f'clip_{i}.mp4',mime='video/mp4',key=i)
                    st.caption('Suggested hook: '+re.sub(r'\s+',' ',words).strip()[:110])
        except FileNotFoundError:
            st.error('FFmpeg and ffprobe must be installed on the host.')
        except Exception as e:
            st.error(str(e))
