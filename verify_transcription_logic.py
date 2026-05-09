import os
import sys

# Mocking Django settings for standalone test
class MockSettings:
    MEDIA_ROOT = "media_test"

# Mocking models
class MockLecture:
    def __init__(self, id, title, youtube_url=None, video=None):
        self.id = id
        self.title = title
        self.youtube_url = youtube_url
        self.video = video
        self.transcript = ""
        self.summary = ""
        self.keywords = ""
    def save(self):
        print(f"DEBUG: Saved lecture - Transcript length: {len(self.transcript)}")

# Minimal mock of the processor to test download parts
import yt_dlp

def test_download(url):
    output_dir = "media_test/temp_audio"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "test_yt")
    
    ydl_opts = {
        'format': 'bestaudio[ext=m4a]/bestaudio/best',
        'outtmpl': output_path + '.%(ext)s',
        'quiet': False,
    }
    
    print(f"Attempting to extract info from: {url}")
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False) # Don't actually download to save time/bandwidth
            print(f"SUCCESS: Extracted info for '{info.get('title')}'")
            print(f"Formats available: {[f.get('ext') for f in info.get('formats')][:5]}")
            return True
    except Exception as e:
        print(f"FAILURE: {e}")
        return False

if __name__ == "__main__":
    test_url = "https://www.youtube.com/watch?v=aqz-KE-bpKQ" # Short sample video
    test_download(test_url)
