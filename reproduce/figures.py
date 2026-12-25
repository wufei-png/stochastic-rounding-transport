"""Two standalone vector figures. Coordinates in the exchange diagram are to scale."""
from html import escape

INK, MUTED, RULE = '#152d45', '#455d71', '#d8e2ea'
ORANGE, BLUE, GREEN = '#b5420b', '#2466ad', '#00735f'


class Canvas:
    def __init__(self, height, title, description):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" '
            f'viewBox="0 0 1000 {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
            '<rect width="100%" height="100%" fill="#ffffff"/>',
            '<g font-family="DejaVu Sans, Arial, sans-serif" font-size="16">',
        ]

    def text(self, x, y, label, size=16, color=INK, bold=False, align='start'):
        self.parts.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{align}" '
                          f'fill="{color}" font-size="{size}" font-weight="{700 if bold else 400}">'
                          f'{escape(label)}</text>')

    def line(self, points, color=RULE, width=1, dash='none'):
        xy = ' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
        self.parts.append(f'<polyline points="{xy}" fill="none" stroke="{color}" '
                          f'stroke-width="{width}" stroke-linecap="round" '
                          f'stroke-linejoin="round" stroke-dasharray="{dash}"/>')

    def point(self, x, y, color, square=False):
        shape = (f'rect x="{x-8:.2f}" y="{y-8:.2f}" width="16" height="16"' if square
                 else f'circle cx="{x:.2f}" cy="{y:.2f}" r="8"')
        self.parts.append(f'<{shape} fill="{color}" stroke="white" stroke-width="2"/>')

    def svg(self):
        return '\n'.join(self.parts+['</g>', '</svg>', ''])


def exchange():
    g = Canvas(426, 'One exchange at terminal time',
               'Two coarse atoms and two fine atoms in units of h. Swapping fine partners '
               'reduces one squared length from 9/8 to 1/8 and preserves the other at 5/16.')
    g.text(32,36,'One exchange at terminal time',24,INK,True)
    for x, title, sq in [(610,'Coarse atom',True), (790,'Fine atom',False)]:
        g.point(x,28,INK if sq else GREEN,sq)
        g.text(x+18,34,title)
    g.line([(32,57),(968,57)])
    g.line([(500,75),(500,401)])
    for shift, swap in [(0,False),(500,True)]:
        g.text(shift+250,95,'After the exchange' if swap else 'Shared thresholds',
               19,INK,True,'middle')
        def pt(i,j):
            return shift+115+i*66, 335-j*66
        for i in range(5):
            g.line([pt(i,0),pt(i,3)])
        for j in range(4):
            g.line([pt(0,j),pt(4,j)])
        a,b,u,v = pt(0,0), pt(4,2), pt(2,1), pt(3,3)
        g.line([b if swap else a, v],ORANGE,4)
        g.line([a if swap else b, u],BLUE,4,'9 5')
        for (x,y),name,dx,dy,coarse in [
                (a,'A',-25,6,True),(b,'B',15,6,True),
                (u,'U',1,30,False),(v,'V',-5,-14,False)]:
            g.point(x,y,INK if coarse else GREEN,coarse)
            g.text(x+dx,y+dy,name,17,INK,True)
        g.text(shift+152,389,'BV² = 1/8' if swap else 'AV² = 9/8',18,ORANGE,True,'middle')
        g.text(shift+342,389,'AU² = 5/16' if swap else 'BU² = 5/16',18,BLUE,True,'middle')
    return g.svg()


def curves(rows, means, threshold):
    g = Canvas(475, 'Gaussian smoothing and the limiting plateau',
               'For N = 1, 4 and 16 the normalised distances keep decreasing. '
               'In the limit the excess above the mean vanishes at c = 0.217586.')
    styles = [(BLUE,'10 5'),(GREEN,'2 5'),(ORANGE,'none'),(INK,'none')]
    for x,label,(color,dash) in zip([330,465,600,745],['N = 1','N = 4','N = 16','Limit'],styles):
        g.line([(x,30),(x+37,30)],color,3,dash)
        g.text(x+48,36,label)
    g.text(28,37,'Table 1',22,INK,True)
    g.line([(28,57),(972,57)])
    for zoom, left in [(False,83),(True,568)]:
        top, bottom, width = 124, 388, 392
        g.text(left,94,'Excess above each mean (× 10³)' if zoom else 'First Wasserstein distance / h',
               19,INK,True)
        start, end = (.18,.32) if zoom else (0,.35)
        ymin, ymax = (0,2.2) if zoom else (.014,.032)
        def X(c):
            return left+width*(c-start)/(end-start)
        def Y(y):
            return bottom-(bottom-top)*(y-ymin)/(ymax-ymin)
        yticks = [i/2 for i in range(5)] if zoom else [i/1000 for i in range(14,33,3)]
        for y in yticks:
            g.line([(left,Y(y)),(left+width,Y(y))])
            g.text(left-10,Y(y)+5,f'{y:.1f}' if zoom else f'{y:.3f}',14,MUTED,False,'end')
        for j in range(8):
            x = X(start+j*(end-start)/7)
            g.line([(x,bottom),(x,bottom+6)],MUTED)
            g.text(x,414,f'{start+j*(end-start)/7:.2f}',14,MUTED,False,'middle')
        g.text(left+width/2,451,'Noise standard deviation / h',16,INK,False,'middle')
        if zoom:
            x = X(threshold)
            g.line([(x,top),(x,bottom)],MUTED,1.5,'4 4')
            g.text(x+10,152,f'c* = {threshold:.6f}',16,INK,True)
        for i,(color,dash) in enumerate(styles):
            if zoom and i < 2:
                continue
            points = [(X(c),Y(1000*(ys[i]-means[i]) if zoom else ys[i]))
                      for c,*ys in rows if start <= c <= end]
            g.line(points,color,3 if i == 3 else 2.5,dash)
        if zoom:
            excess = 1000*(next(row[3] for row in rows if row[0] == .22)-means[2])
            x,y = X(.22),Y(excess)
            g.line([(x,y),(x+30,y-50),(x+58,y-50)],ORANGE,1.5)
            g.point(x,y,ORANGE)
            g.text(x+64,y-45,f'{excess:.3f} at c = 0.22',16,ORANGE,True)
    return g.svg()
