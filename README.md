# yt-mp3

Download YouTube audio as MP3, with optional start/end trimming.

## Requirements

- Python 3.8+
- [ffmpeg](https://ffmpeg.org/) — `brew install ffmpeg`

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python3 yt_mp3.py <url> [--start TIME] [--end TIME] [--output FILE]
```

| Argument | Description |
|---|---|
| `url` | YouTube URL (required) |
| `--start` | Start time, e.g. `1:30` or `0:01:30` (optional) |
| `--end` | End time, same format (optional) |
| `--output` | Output filename, e.g. `song.mp3` (optional, defaults to video title) |

## Examples

```bash
# Download full track
python3 yt_mp3.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Trim to a specific section
python3 yt_mp3.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --start 1:12 --end 1:45

# Named output with trim
python3 yt_mp3.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --start 0:30 --end 3:00 --output intro.mp3
```
