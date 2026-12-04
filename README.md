# ClipForge AI - browser MVP

A free, open-source Streamlit prototype. Upload a video you own or are licensed to reuse. It transcribes speech, selects non-overlapping highlight candidates using a basic heuristic, crops to 9:16, burns subtitles, and provides MP4 downloads.

## Deploy online
1. Create a GitHub repository and upload `app.py`, `requirements.txt`, and `packages.txt` from this folder.
2. Deploy the repository using Streamlit Community Cloud, selecting `app.py` as the entrypoint.
3. Open the app URL in your browser and upload a short video to test.

Free hosting has CPU, memory, storage, runtime and upload limits; longer videos and multiple renders may time out. Do not upload confidential content. Check company policy before using a company-managed device for a personal project.

## Limitations
- No direct YouTube download, channel discovery, or automatic posting.
- The selection heuristic is not an AI virality predictor.
- Center crop only, not face tracking.
- No guarantee of monetisation or copyright eligibility.
- Free cloud hosting may not handle long-form videos. Consider a paid worker or local processing later.
