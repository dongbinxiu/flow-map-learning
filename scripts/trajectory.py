"""Construct a static scientific figure from the Lorenz equations via RK4."""
def velocity(p):
    x,y,z=p
    return (10*(y-x), x*(28-z)-y, x*y-8*z/3)

def shift(p,d,s):return tuple(a+s*b for a,b in zip(p,d))
def step(p,h):
    a=velocity(p)
    b=velocity(shift(p,a,h/2))
    c=velocity(shift(p,b,h/2))
    d=velocity(shift(p,c,h))
    return tuple(s+h*(i+2*j+2*k+l)/6 for s,i,j,k,l in zip(p,a,b,c,d))

def write_trajectory(path):
    p=(1.,1.,1.)
    points=[]
    for i in range(23801):
        if i>=4000 and i%2==0:points.append(p)
        p=step(p,.005)
    # Same sample and highlight in the two views. x versus z and time versus x.
    def portrait(i):
        x,y,z=points[i]
        return (300+x*14.55,370-z*7.55)
    def trace(i):return (47+(i-8400)*.35,186-points[i][0]*7.6)
    def line(f,start,end,stroke,thickness,opacity):
        coords=' '.join('%.2f,%.2f'%f(j) for j in range(start,end+1))
        return f'<polyline fill="none" points="{coords}" stroke="{stroke}" stroke-width="{thickness}" stroke-opacity="{opacity}"/>'
    def highlight(f):
        t=line(f,9050,9130,'#bc491f',2.8,1)
        for j in range(9050,9131,10):
            x,y=f(j)
            t+=f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.4" fill="#bd4b23" stroke="#fff" stroke-width="1.3"/>'
        return t
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 380" fill="none" stroke-linecap="round" stroke-linejoin="round">','<title>Lorenz 63. The highlighted samples follow the same orbit in both views.</title>']
    svg+=['<style>#signal{display:none}#signal:target{display:inline}#signal:target + #phase{display:none}</style><g id="signal" font-family="sans-serif" font-size="16" fill="#405c61">']
    for tick in [-20,-10,0,10,20]:
        y=186-tick*7.6
        svg.append(f'<path d="M47 {y}H572" stroke="#c2d9d7"/><text x="36" text-anchor="end" y="{y+5}">{tick}</text>')
    for tick in [0,3,6,9,12,15]:
        x=47+tick*35
        svg.append(f'<text x="{x}" y="363" text-anchor="middle">{104+tick}</text>')
    svg+=['<text x="47" y="19" font-style="italic">x(t)</text><text x="591" y="363" font-style="italic">t</text>',line(trace,8400,9900,'#08655f',2.15,1),highlight(trace),'</g><g id="phase">']
    for i in range(0,9900,90):
        svg.append(line(portrait,i,i+90,'#086d66' if points[i+45][0]<0 else '#123f55',1.12,.55))
    svg+=[highlight(portrait),'</g></svg>']
    path.write_text(''.join(svg),encoding='utf8')
