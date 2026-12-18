set -eu
mkdir -p renders
tmp=$(mktemp --suffix=.scad)
printf 'color("#287e89") import("%s/stl/Forma-1_5-2_5-3_5.stl");\n' "$PWD" > "$tmp"
xvfb-run -a openscad --imgsize=1200,900 --viewall --autocenter --camera=0,0,0,32,0,-12,0 --colorscheme=Tomorrow -o renders/tray.png "$tmp"
rm "$tmp"
