"""PinaEEG Simple. Modelo lineal exploratorio. Python 3, biblioteca estándar."""
from cmath import phase
from math import degrees, log10, pi, sqrt

R = 204000
PAIR_COUNT = 4

def response(f, buffered, extra_pf, contact, cable_pf, cf_nf, channels=8, all_cables_pf=100, body_pf=150):
    # Excitación del nodo corporal a 1 V. Todos los canales N son iguales.
    s = 2j*pi*f
    def lead(z, cable):
        # Thevenin visto tras el cable y la protección resistiva
        h = 1/(1+s*z*cable*1e-12)
        return h, R + z*h
    hn, zn = lead(10000, all_cables_pf)
    hp, zp = lead(contact, cable_pf)
    yd = s*47e-12
    yn = s*20e-12
    if buffered:
        # Seguidor ideal con 3 pF de entrada y condensador externo opcional
        p = hp/(1+zp*s*(3+extra_pf)*1e-12)
        n = (hn + zn*yd*p)/(1+zn*(yn+yd))
        iref = p*s*(3+extra_pf)*1e-12
    else:
        a = 1+zn*(yn+yd)
        b = 1+zp*channels*(yn+yd)
        det = a*b-channels*zn*zp*yd**2
        n = (hn*b+zn*yd*hp)/det
        p = (hp*a+channels*zp*yd*hn)/det
        iref = channels*(p*yn+yd*(p-n))
    # Corrientes absorbidas por cables y entradas desde el nodo corporal.
    inn = n*yn+yd*(n-p)
    body_y = s*body_pf*1e-12 + channels*(inn+s*all_cables_pf*1e-12*(n+R*inn))
    body_y += iref+s*cable_pf*1e-12*(1-contact*iref)/(1+s*contact*cable_pf*1e-12)
    # Cable BIAS variable y contacto de 10 kOhm.
    bias_lead = 1+10000*body_y
    plant = 1/(bias_lead + R*(body_y + s*all_cables_pf*1e-12*bias_lead))
    zf = 1e6/(1+s*1e6*cf_nf*1e-9)
    gain = 2*pi*100000/s
    loop = plant*(n+p)*PAIR_COUNT*zf/220000/(1+(1+2*PAIR_COUNT*zf/220000)/gain)
    return n-p, loop

def db(x):
    return 20*log10(abs(x))

if __name__ == "__main__":
    for name, buf, cap in [('directa',False,0), ('seguidor',True,0), ('compensada',True,15)]:
        for z, cable in [(10000,100),(50000,100),(10000,200),(50000,200)]:
            diff, loop = response(50,buf,cap,z,cable,10)
            print(name,z,cable,'rechazo dB',round(-db(diff),1),
                  'residuo uV por 10 mV antes de BIAS',round(10000*abs(diff/(1+loop)),2))
    for cf in [4.7,10,22,33,47]:
        margins = []
        reductions = []
        for z, cap in [(10000,0),(50000,0),(10000,15),(50000,15)]:
            for cable, common, body in [(100,100,150),(200,100,150),(200,200,300),(300,300,500)]:
                def loop_at(f):
                    return response(f,True,cap,z,cable,cf,8,common,body)[1]
                reductions.append(db(1+loop_at(50)))
                low, high = 1, 100000
                assert abs(loop_at(low))>1 and abs(loop_at(high))<1
                for _ in range(50):
                    mid = sqrt(low*high)
                    if abs(loop_at(mid))>1:
                        low = mid
                    else:
                        high = mid
                margins.append(degrees(phase(-loop_at(mid))))
        print(cf,'nF, menor margen estimado',round(min(margins),1),
              'grados, menor reduccion a 50 Hz',round(min(reductions),1),'dB')
    single = 1e6*sqrt(4*1.380649e-23*298.15*69*R)
    for count in (5,8):
        print(count,'canales, ruido resistivo con media comun uV RMS',round(single*sqrt(1-1/count),4))
