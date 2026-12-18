import ezdxf,shapely as s
def load(w):
 polys=[]
 for e in ezdxf.readfile(f'simulation/output/{w}-montaz.dxf').modelspace().query('LWPOLYLINE[layer=="LETTER"]'):
  p=s.Polygon(e.get_points('xy'))
  if polys and polys[-1].contains(p):polys[-1]=polys[-1]-p
  else:polys.append(p)
 return polys
