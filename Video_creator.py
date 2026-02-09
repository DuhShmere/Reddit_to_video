import praw
from create_video_from_text import create_video_from_text

# --- Reddit API setup (your actual working credentials) ---
reddit = praw.Reddit(
    client_id='REDDIT_CLIENT_ID',
    client_secret='REDDIT_CLIENT_SECRET',
    user_agent='TTS'
)

def main():
    subreddit_name = input("Enter subreddit name (default TIFU): ").strip()
    if not subreddit_name:
        subreddit_name = "TIFU"

    print(f"📥 Fetching top post from r/{subreddit_name} ...")
    post = next(reddit.subreddit(subreddit_name).hot(limit=1))
    print(f"Found post: {post.title}")

    text_content = post.selftext
    reddit_title = post.title

    print("🎤 Creating video with dynamic word-by-word subtitles...")
    create_video_from_text(
        text_content,
        title=reddit_title,
        background_path="Background_reddit/background.mp4",
        template_path="Reddit_template.png",
        output_video="final_video.mp4",
        fps=30
    )

if __name__ == "__main__":
    main()
