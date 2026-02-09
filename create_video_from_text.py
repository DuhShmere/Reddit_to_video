import os
import textwrap
from gtts import gTTS
from pydub import AudioSegment
from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    concatenate_audioclips,
    CompositeVideoClip,
    TextClip,
    ImageClip
)
import whisper

#Generates the TTS audio 
def generate_tts(text, filename="tts.wav"):
    if not text.strip():
        raise ValueError("No text to speak")
    tmp_mp3 = "temp.mp3"
    tts = gTTS(text)
    tts.save(tmp_mp3)

    sound = AudioSegment.from_mp3(tmp_mp3)
    sound = sound.set_frame_rate(44100).set_channels(2)
    sound.export(filename, format="wav")
    os.remove(tmp_mp3)

    print(f" Audio generated: {filename}, duration: {len(sound)/1000:.2f} sec")
    return filename

#Creates video from text using OpenAI Whisper for the subtitles
def create_video_from_text(
    text,
    title=None,
    background_path="Background_reddit/background.mp4",
    template_path="Reddit_template.png",
    output_video="final_video.mp4",
    fps=10
):
    width, height = 1280, 720

    # Checks background
    if not os.path.exists(background_path):
        raise FileNotFoundError(f"Background video not found: {background_path}")
    bg_clip = VideoFileClip(background_path)

    #Creates TTS for title and story
    audio_clips = []
    durations = []

    if title:
        title_audio = "tts_title.wav"
        generate_tts(title, title_audio)
        title_clip = AudioFileClip(title_audio)
        audio_clips.append(title_clip)
        durations.append(title_clip.duration)

    story_audio = "tts_story.wav"
    generate_tts(text, story_audio)
    story_clip = AudioFileClip(story_audio)
    audio_clips.append(story_clip)
    durations.append(story_clip.duration)

    total_duration = sum(durations)
    bg_clip = bg_clip.loop(duration=total_duration).resize((width, height))

    # Transcribes using whisper
    model = whisper.load_model("base")
    result = model.transcribe(story_audio, word_timestamps=True)

    words = []
    for segment in result["segments"]:
        if "words" in segment:
            for word in segment["words"]:
                words.append({
                    "text": word["word"].strip(),
                    "start": word["start"] + (durations[0] if title else 0),
                    "end": word["end"] + (durations[0] if title else 0)
                })

    subtitle_clips = []
    current_time = 0

    # Title screen
    if title and os.path.exists(template_path):
        template = ImageClip(template_path).resize(width=int(width * 0.8))
        template = template.set_start(0).set_duration(durations[0]).set_position("center").fadein(0.5).fadeout(0.5)
        subtitle_clips.append(template)

        wrapped_title = "\n".join(textwrap.wrap(title, width=40))
        title_text = TextClip(
            wrapped_title,
            fontsize=45,
            color="black",
            font="Arial-Bold",
            method="caption",
            size=(template.w * 0.9, None)
        ).set_start(0).set_duration(durations[0]).set_position("center").fadein(0.5).fadeout(0.5)
        subtitle_clips.append(title_text)
        current_time += durations[0]

    # subtitles
    for word_info in words:
        txt_clip = TextClip(
            word_info["text"],
            fontsize=35,
            color="white",
            font="Arial-Bold"
        ).set_start(word_info["start"]).set_duration(word_info["end"] - word_info["start"]).set_position(("center", "center"))
        subtitle_clips.append(txt_clip)

    #Combines the audio and video
    final_audio = concatenate_audioclips(audio_clips)
    final_video = CompositeVideoClip([bg_clip, *subtitle_clips]).set_audio(final_audio)

    final_video.write_videofile(output_video, fps=fps)

    try:
        if title:
            os.remove(title_audio)
        os.remove(story_audio)
    except FileNotFoundError:
        pass

    print(f" Done! Video saved as {output_video}")
