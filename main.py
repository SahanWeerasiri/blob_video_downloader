# =====================
# CONFIGURATION SECTION
# =====================
import os
import time
import requests
from concurrent.futures import ThreadPoolExecutor

# ---- User Configurable ----
BASE_URL = "YOUR_BLOB_URL_HERE ex- https://abc.com/be065f53fb92-360.mp4/"  # original url https://abc.com/be065f53fb92-360.mp4/segment-1-a1.ts
MAX_ATTEMPTS = 1500
MAX_CONSECUTIVE_ERRORS = 3
MAX_WORKERS = 15  # Number of threads
SEGMENTS_DIR = "segments"

# =====================
# UTILITY FUNCTIONS
# =====================

def ensure_segments_dir():
    if not os.path.exists(SEGMENTS_DIR):
        os.mkdir(SEGMENTS_DIR)

def segment_filename(index, stream_type):
    return f"{SEGMENTS_DIR}/segment-{index}-{stream_type}.ts"



def download_segment(segment_index, stream_type):
    segment_name = segment_filename(segment_index, stream_type)
    url = BASE_URL + os.path.basename(segment_name)
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        with open(segment_name, "wb") as f:
            f.write(r.content)
        print(f"Downloaded: {segment_name}")
        return True
    except requests.exceptions.RequestException:
        print(f"Failed to download segment {segment_index} ({stream_type})")
        return False



def download_all_segments(stream_type):
    consecutive_errors = 0
    segment_index = 1
    downloaded = 0
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {}
        while segment_index <= MAX_ATTEMPTS and consecutive_errors < MAX_CONSECUTIVE_ERRORS:
            future = executor.submit(download_segment, segment_index, stream_type)
            futures[future] = segment_index
            segment_index += 1

            # Check completed futures to count errors
            done_futures = [f for f in futures if f.done()]
            for f in done_futures:
                success = f.result()
                if not success:
                    consecutive_errors += 1
                else:
                    consecutive_errors = 0
                    downloaded += 1
                del futures[f]
                if consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
                    print(f"Reached {consecutive_errors} consecutive errors. Stopping {stream_type}.")
                    break
    print(f"Download complete for {stream_type}! {downloaded} segments downloaded.")
    return segment_index


def merge_segments(stream_type, last_index, output_prefix):
    output_file = f"{output_prefix}_{time.strftime('%Y%m%d_%H%M%S')}.ts"
    files = []
    for i in range(1, last_index):
        segment_name = segment_filename(i, stream_type)
        if os.path.exists(segment_name):
            files.append(segment_name)
        else:
            print(f"{stream_type.upper()} segment {segment_name} not found.")
    print(f"Found {len(files)} {stream_type} segments to merge.")
    with open(output_file, "wb") as outfile:
        for fname in files:
            with open(fname, "rb") as infile:
                outfile.write(infile.read())
    print(f"Merged {len(files)} {stream_type} segments into {output_file}")
    return output_file, files

def combine_audio_video(video_file, audio_file):
    try:
        import subprocess
        final_output = f"final_{time.strftime('%Y%m%d_%H%M%S')}.mp4"
        cmd = [
            'ffmpeg', '-y',
            '-i', video_file,
            '-i', audio_file,
            '-c:v', 'copy', '-c:a', 'aac', '-strict', 'experimental',
            final_output
        ]
        print(f"Merging audio and video into {final_output} using ffmpeg...")
        subprocess.run(cmd, check=True)
        print(f"Created {final_output}")
    except Exception as e:
        print(f"ffmpeg merge failed: {e}")

def cleanup_segments(files):
    for segment_name in files:
        if os.path.exists(segment_name):
            os.remove(segment_name)
            print(f"Deleted {segment_name}")

# =====================
# MAIN EXECUTION
# =====================
def main():
    ensure_segments_dir()

    # Download audio (a1) and video (v1-a1) segments
    audio_last_index = download_all_segments('a1')
    video_last_index = download_all_segments('v1-a1')

    # Merge segments
    audio_output, audio_files = merge_segments('a1', audio_last_index, 'audio')
    video_output, video_files = merge_segments('v1-a1', video_last_index, 'video')

    # Combine audio and video
    combine_audio_video(video_output, audio_output)

    # Cleanup
    cleanup_segments(audio_files)
    cleanup_segments(video_files)

if __name__ == "__main__":
    main()