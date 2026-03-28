#!/usr/bin/env python3
"""yt-mp3: Download YouTube audio as MP3 with optional trimming."""

import argparse
import os
import re
import subprocess
import sys
import tempfile
import uuid

import yt_dlp


def validate_time(value):
    pattern = r'^\d{1,3}(:\d{2}){0,2}(\.\d+)?$'
    if not re.match(pattern, value):
        raise argparse.ArgumentTypeError(
            f"Invalid time format '{value}'. Use HH:MM:SS, MM:SS, or SS."
        )
    return value


def parse_args():
    parser = argparse.ArgumentParser(
        description='Download YouTube audio as MP3 with optional trimming.',
    )
    parser.add_argument('url', help='YouTube URL')
    parser.add_argument('--start', type=validate_time, default=None,
                        help='Start time (HH:MM:SS, MM:SS, or SS)')
    parser.add_argument('--end', type=validate_time, default=None,
                        help='End time (HH:MM:SS, MM:SS, or SS)')
    parser.add_argument('--output', default=None,
                        help='Output filename (default: <video title>.mp3)')
    return parser.parse_args()


def check_ffmpeg():
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("Error: ffmpeg not found. Install it with: brew install ffmpeg", file=sys.stderr)
        sys.exit(1)


def download_audio(url, tmp_dir):
    tmp_template = os.path.join(tmp_dir, f'{uuid.uuid4().hex}.%(ext)s')
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': tmp_template,
        'quiet': False,
        'no_warnings': False,
        'postprocessors': [],
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
    downloaded = info['requested_downloads'][0]['filepath']
    title = info.get('title', 'output')
    return downloaded, title


def convert_and_trim(src, dst, start, end):
    cmd = ['ffmpeg', '-y']
    if start:
        cmd += ['-ss', start]
    if end:
        cmd += ['-to', end]
    cmd += ['-i', src, '-vn', '-acodec', 'libmp3lame', '-q:a', '2', dst]

    action = 'Converting and trimming' if (start or end) else 'Converting'
    print(f"{action} -> {dst}")
    subprocess.run(cmd, check=True)


def safe_filename(title):
    safe = re.sub(r'[\\/*?:"<>|]', '_', title)
    safe = safe.strip('. ')
    return safe or 'output'


def resolve_output(output_arg, title):
    if output_arg:
        path = output_arg if output_arg.endswith('.mp3') else output_arg + '.mp3'
        return os.path.abspath(path)
    return os.path.join(os.getcwd(), safe_filename(title) + '.mp3')


def main():
    args = parse_args()
    check_ffmpeg()

    with tempfile.TemporaryDirectory(prefix='yt_mp3_') as tmp_dir:
        print(f"Downloading: {args.url}")
        try:
            src, title = download_audio(args.url, tmp_dir)
        except yt_dlp.utils.DownloadError as e:
            print(f"Download failed: {e}", file=sys.stderr)
            sys.exit(1)

        dst = resolve_output(args.output, title)

        try:
            convert_and_trim(src, dst, args.start, args.end)
        except subprocess.CalledProcessError as e:
            print(f"ffmpeg failed (exit {e.returncode})", file=sys.stderr)
            sys.exit(1)

    print(f"Done: {dst}")


if __name__ == '__main__':
    main()
