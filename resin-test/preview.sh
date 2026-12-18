set -eu
mkdir -p renders
tmp=$(mktemp --suffix=.scad)
cat > "$tmp" <<SCAD
module piece(name,x,y,z,c) {color(c) translate([x,y,z]) import(str("$PWD/stl/",name,".stl"));}
piece("LED5",0,0,0,"#29495A");
piece("Gap265",0,0,22,"#337C77");
piece("Frame25",8,5,68,"#DD9046");
piece("Gap125",113,0,0,"#337C77");
piece("Frame15",121,50,0,"#DD9046");
piece("Frame35",121,84,0,"#DD9046");
piece("Foot",0,62,0,"#29495A");
piece("Foot",86,62,0,"#29495A");
SCAD
xvfb-run -a openscad --imgsize=1200,820 --viewall --autocenter --camera=0,0,0,55,0,-12,0 --colorscheme=Tomorrow -o renders/fixture.png "$tmp"
rm "$tmp"
