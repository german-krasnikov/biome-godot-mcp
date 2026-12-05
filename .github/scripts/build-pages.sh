#!/usr/bin/env bash
set -euo pipefail

site_dir="${1:-site}"
python3 .github/scripts/build_docs.py "$site_dir"
gallery_url="https://german-krasnikov.github.io/biome-html/godot/"
mkdir -p "$site_dir/html"

write_redirect() {
  local path="$1"
  local url="$2"
  cat > "$site_dir/$path" <<HTML
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Playable demos have moved</title>
  <link rel="canonical" href="$url">
  <meta http-equiv="refresh" content="0;url=$url">
</head>
<body>
  <p>Playable demos have moved. <a href="$url">Continue to the new site</a>.</p>
</body>
</html>
HTML
}

write_redirect html/index.html "$gallery_url"
write_redirect html/godot.html "${gallery_url}godot.html"

python3 .github/scripts/check_docs.py "$site_dir"
