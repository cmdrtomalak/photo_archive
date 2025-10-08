By default this script uses the filesystem modified date

However due to the video and photo conversion kicking off in bulk
sometimes on older pictures we have additional options

--use-exif-datetime requires exiftool be installed and extracts the date
from photos and videos using exif tool

--use-filename-date-for-video extracts the date from the filename if it
can be extracted as the second field of the filename

% uv run archive_media.py --use-exif-datetime --use-filename-date-for-video

