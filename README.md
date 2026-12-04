# ClipForge AI V2

Browser prototype with YouTube URL input for footage you are authorised to download and reuse, upload fallback, speech transcription, basic highlight selection, a templated original-commentary prompt, British synthetic narration using Edge TTS, 9:16 centre-crop, burned-in source subtitles and MP4 downloads.

## Upgrade existing Streamlit app
Replace `app.py`, `requirements.txt` and `packages.txt` in the root of your existing GitHub repository with these files. Streamlit Cloud should redeploy automatically. No API key required for this prototype, but Edge TTS uses an online speech service and may be rate-limited or change.

## Important limitations
- **Not fully autonomous commentary:** The script is a generic template; the transcript does not feed an LLM. The app displays a draft but does not dynamically regenerate voice from edits to the displayed text. Meaningful, accurate original commentary must be created/reviewed before publishing.
- The clip scoring is a basic transcript heuristic, not a virality prediction.
- YouTube downloading is best effort via yt-dlp, can fail on cloud IPs, and must only be used where authorised and consistent with platform terms.
- Free cloud hosting may fail for longer uploads, memory-intensive transcription or rendering.
- Audio mixing requires source audio. The AI narration overlays the original speech; subtitles are from the original source, not the AI narration.
- No face tracking or auto-posting. Rights and monetisation eligibility are not guaranteed.
