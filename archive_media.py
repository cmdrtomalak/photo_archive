#!/usr/bin/env python3

import os
import sys
import subprocess
import shutil
import re
from datetime import datetime, timedelta

# Config
VIDEO_SRC = "/Volumes/seagate5tb/Family_Pictures/"
PICTURE_SRC = "/Volumes/seagate5tb/Family_Pictures/"
DEST_BASE = "/Volumes/seagate5tb/Archived_Pictures/"
DAYS = 60

# File extensions
# IMAGE_EXTS = ('.jpg', '.jpeg', '.png', '.jxl', '.webp')
# VIDEO_EXTS = ('.mp4', '.mov', '.avi', '.mkv')
IMAGE_EXTS = ('.jpg', '.jpeg', '.png')
VIDEO_EXTS = ('.mp4', '.mov', '.avi')

def get_image_date(filepath, use_exif):
    if use_exif:
        try:
            # Use exiftool to get DateTimeOriginal
            result = subprocess.run(
                ['exiftool', '-d', '%Y:%m:%d %H:%M:%S', '-DateTimeOriginal', '-s3', filepath],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )
            image_date = result.stdout.strip()
            if image_date:
                return datetime.strptime(image_date, "%Y:%m:%d %H:%M:%S")
        except Exception:
            pass
    # Fallback to filesystem mtime
    mtime = os.path.getmtime(filepath)
    return datetime.fromtimestamp(mtime)

def get_video_date(filepath, use_exif, use_file_date):
    if use_file_date:
        # Try to extract date from filename, e.g. PXL_20250907_135438515.mkv
        filename = os.path.basename(filepath)
        match = re.search(r'(\d{8})', filename)
        if match:
            date_str = match.group(1)
            try:
                # Fill in time as 00:00:00
                return datetime.strptime(date_str, '%Y%m%d')
            except Exception:
                pass

    if use_exif:
        for tag in ['-CreateDate', '-FileModifyDate']:
            try:
                result = subprocess.run(
                    ['exiftool', '-d', '%Y:%m:%d %H:%M:%S', tag, '-s3', filepath],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
                )
                video_date = result.stdout.strip()
                if video_date:
                    return datetime.strptime(video_date, "%Y:%m:%d %H:%M:%S")
            except Exception:
                pass
    # Fallback to filesystem mtime
    mtime = os.path.getmtime(filepath)
    return datetime.fromtimestamp(mtime)

def move_files(src_dir, exts, dest_type, use_exif, use_filename_date_for_video):
    for root, dirs, files in os.walk(src_dir):
        for name in files:
            if name.lower().endswith(exts):
                filepath = os.path.join(root, name)
                if dest_type == "pictures":
                    media_date = get_image_date(filepath, use_exif)
                else:
                    media_date = get_video_date(filepath, use_exif, use_filename_date_for_video)
                if media_date < datetime.now() - timedelta(days=DAYS):
                    year = media_date.strftime("%Y")
                    month = media_date.strftime("%m")
                    dest_dir = os.path.join(DEST_BASE, dest_type, year, month)
                    os.makedirs(dest_dir, exist_ok=True)
                    dest_path = os.path.join(dest_dir, name)
                    print(f"Moving {filepath} -> {dest_path}")
                    shutil.move(filepath, dest_path)


def main():
    use_exif = False
    use_filename_date_for_videos = False

    for arg in sys.argv[1:]:
        if arg == "--use-exif-datetime":
            use_exif = True
        if arg == "--use-filename-date-for-video":
            use_filename_date_for_videos = True

    move_files(PICTURE_SRC, IMAGE_EXTS, "pictures", use_exif, False)
    move_files(VIDEO_SRC, VIDEO_EXTS, "videos", use_exif, use_filename_date_for_videos)

if __name__ == "__main__":
    main()
