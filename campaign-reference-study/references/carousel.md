# Local reference pass

For a public or otherwise authorized carousel, confirm that the intended slide is visible. Use a new working folder per download. Keep the metadata private because it may contain signed URLs. Avoid copying it into client deliveries. When using yt-dlp, check the installed version and actual output. Do not send cookies to other services or circumvent account restrictions.

```bash
mkdir reference-download
cd reference-download
yt-dlp --ignore-config --ignore-errors --ignore-no-formats-error --skip-download --write-info-json --write-all-thumbnails --no-progress -o '%(playlist_id,id)s-%(playlist_index,autonumber)02d-%(id)s.%(ext)s' "$POST_URL"
```

For a still, several thumbnail variants may include the highest-resolution accessible version. Compare decoded dimensions and the actual crop. Never assume a fixed numeric suffix. For moving entries identified in the metadata, select only their actual playlist indices and keep them separate.

```bash
yt-dlp --ignore-config --playlist-items "$VIDEO_INDICES" --no-progress -o 'clip-%(playlist_index)02d.%(ext)s' "$POST_URL"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$CLIP"
```

For four review frames set DURATION to the returned length in seconds. Inspect this sheet separately from the finished stills.

```bash
ffmpeg -n -v error -i "$CLIP" -vf "fps=4/$DURATION,scale=300:-2,tile=4x1" -frames:v 1 review.jpg
```

## Production observation

The first carousel contained three finished stills and three clips photographed from monitors. The fourth item was a neutral monochrome three-quarter portrait. Its dark corners measured close to 45 on an 8-bit scale. The other two finished images had corners around 31–32. In the second set there were seven stills, including two layouts with multiple images. Typical upper corners measured 245–250 in the single beauty portraits. These are clues to background separation. They are poor targets for global exposure, since face scale and hair coverage differ.

Use the pose and material behavior from a reference. The new campaign needs its own products and relationship to the lens. A tiny credit printed in the original reference appeared on a generated shoulder during testing. A dedicated face crop and a fresh shoot with a clean approved product reference prevented its transfer in the next take. Inspect all four corners, even when the model reports success.
