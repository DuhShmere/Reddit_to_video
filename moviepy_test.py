import moviepy.editor as mp

# Create the background (5 seconds, 1280x720, red)
background = mp.ColorClip(size=(1280, 720), color=(255, 0, 0), duration=5)

#Add some text on top
text = mp.TextClip("Hello MoviePy!", fontsize=70, color="white")
text = text.set_position("center").set_duration(5)

# places text over background
final = mp.CompositeVideoClip([background, text])

# Exports the video
final.write_videofile("test_output.mp4", fps=24)
