set -eu
mkdir -p renders
for w in 800 700 1100; do
 file=$(mktemp --suffix=.scad)
 printf 'import("%s/stl/%s/O2.stl");\ntranslate([145,0,0])import("%s/stl/%s/M6.stl");\n' "$PWD" "$w" "$PWD" "$w" > "$file"
 xvfb-run -a openscad --imgsize=1200,820 --viewall --autocenter --camera=0,0,0,36,0,-12,0 --colorscheme=Tomorrow -o "renders/$w.png" "$file"
 rm "$file"
done
file=$(mktemp --suffix=.scad)
printf 'import("%s/stl/gauge.stl");\n' "$PWD" > "$file"
xvfb-run -a openscad --imgsize=750,300 --viewall --autocenter --camera=0,0,0,25,0,0,0 --colorscheme=Tomorrow -o renders/gauge.png "$file"
rm "$file"
