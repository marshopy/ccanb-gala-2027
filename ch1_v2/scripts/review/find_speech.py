"""List any spoken words in sound files.
usage: uv run --no-project --python 3.12 --with 'faster-whisper==1.2.1' --with 'av>=11,<19' python -I find_speech.py <file> ..."""
import sys
from faster_whisper import WhisperModel
m=WhisperModel("small.en",compute_type="int8")
for f in sys.argv[1:]:
    print("##",f)
    s,_=m.transcribe(f,condition_on_previous_text=False,vad_filter=False)
    for x in s: print(f"  {x.start:.1f}-{x.end:.1f} nospeech={x.no_speech_prob:.2f} logp={x.avg_logprob:.2f} {x.text}")
    from faster_whisper.audio import decode_audio
    from faster_whisper.vad import get_speech_timestamps
    print("  VAD speech:",[(round(v['start']/16000,1),round(v['end']/16000,1)) for v in get_speech_timestamps(decode_audio(f))])
