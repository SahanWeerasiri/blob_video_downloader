# Blob Video Downloader

This tool downloads and merges segmented video and audio files (e.g., `.ts` segments) from a streaming source, then combines them into a single MP4 file using ffmpeg.

## Features
- Multi-threaded download for fast performance
- Downloads both audio (`a1`) and video (`v1-a1`) segments
- Merges segments into single audio and video files
- Combines audio and video into a final MP4 (if ffmpeg is available)
- Cleans up segment files after merging

## Requirements
- Python 3.7+
- `requests` library (`pip install requests`)
- `ffmpeg` (must be installed and available in your system PATH for final merge)

## Usage
1. **Set the base URL**
   - Edit `main.py` and set the `BASE_URL` variable at the top to your stream's base URL (e.g., `https://example.com/stream/`, `https://abc.com/be065f53fb92-360.mp4/`).
   - The URL should end with a slash and should be the prefix for segment files like `segment-1-a1.ts`.

2. **Run the script**
   ```sh
   python main.py
   ```

3. **Output**
   - Merged audio and video `.ts` files will be created.
   - If ffmpeg is available, a final `.mp4` file will be created.
   - All segment files are deleted after merging.

## Configuration
You can adjust these variables at the top of `main.py`:
- `BASE_URL`: The base URL for your video/audio segments
- `MAX_ATTEMPTS`: Maximum number of segments to try downloading
- `MAX_CONSECUTIVE_ERRORS`: Stop after this many consecutive failed downloads
- `MAX_WORKERS`: Number of threads for parallel downloads
- `SEGMENTS_DIR`: Directory to store downloaded segments

## Notes
- The script assumes segment naming as `segment-<number>-a1.ts` for audio and `segment-<number>-v1-a1.ts` for video.
- If your segment naming is different, adjust the code accordingly.
- ffmpeg must be installed and accessible from the command line for the final merge step.

## License
MIT License
