#!/bin/sh
# Renders both prototype letters with OpenSCAD.
set -eu
cd "$(dirname "$0")"
scad=$(mktemp --suffix=.scad)
part() { printf 'translate([%s])color("%s")import("%s/stl/%s.stl");\n' "$1" "$2" "$PWD" "$3"; }
{
  x=0
  for n in O2 A7; do
    part "$x,0,0" '#38474c' "$n-Pokrywa"
    part "$x,0,32" '#2f8f88' "$n-Ramka"
    part "$x,0,70" '#c9995c' "$n-Atrapa"
    part "$((x + 1)),0,125" '#f4f1e8' "$n-Mleczna"
    x=130
  done
} > "$scad"
xvfb-run -a openscad --imgsize=1600,1300 --viewall --autocenter --camera=0,0,0,62,0,18,0 --colorscheme=Tomorrow -o Zestaw.png "$scad" 2>/dev/null
{
  part '0,0,0' '#2f8f88' O2-Ramka; part '110,0,0' '#2f8f88' A7-Ramka
  printf 'translate([91.6,-130,8.2])rotate([0,180,0])color("#2f8f88")import("%s/stl/O2-Ramka.stl");\n' "$PWD"
  printf 'translate([200.5,-130,8.2])rotate([0,180,0])color("#2f8f88")import("%s/stl/A7-Ramka.stl");\n' "$PWD"
} > "$scad"
xvfb-run -a openscad --imgsize=1600,1600 --viewall --autocenter --camera=0,0,0,25,0,0,0 --colorscheme=Tomorrow -o Ramki.png "$scad" 2>/dev/null
rm "$scad"
