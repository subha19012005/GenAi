from flask import Flask, render_template, request
from youtube_transcript_api import YouTubeTranscriptApi
from groq import Groq
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Groq Client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# Function to extract YouTube Video ID
def extract_video_id(url):
    parsed_url = urlparse(url)

    if parsed_url.hostname == 'youtu.be':
        return parsed_url.path[1:]

    if parsed_url.hostname in ('www.youtube.com', 'youtube.com'):
        return parse_qs(parsed_url.query)['v'][0]

    return None

# Home Route
@app.route("/", methods=["GET", "POST"])
def home():

    summary = ""

    if request.method == "POST":

        video_url = request.form["url"]

        try:

            # Extract Video ID
            video_id = extract_video_id(video_url)

            # Fetch Transcript
            api = YouTubeTranscriptApi()

            transcript = api.fetch(video_id)

            # Convert transcript into text
            full_text = " ".join([x.text for x in transcript[:100]])

            # Prompt for AI
            prompt = f"""
            Summarize the following YouTube transcript.

            Give:
            1. Short Summary
            2. Key Points
            3. Important Concepts

            Transcript:
            {full_text}
            """

            # Generate AI Response
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model="llama-3.1-8b-instant",
            )

            summary = chat_completion.choices[0].message.content

        except Exception as e:
            summary = f"Error: {str(e)}"

    return render_template("index.html", summary=summary)

# Run Flask App
if __name__ == "__main__":
    app.run(debug=True)