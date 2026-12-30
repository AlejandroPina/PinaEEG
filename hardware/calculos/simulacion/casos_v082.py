"""Casos pedidos por ChatGPT sobre la v0.81 y cambios de la v0.82: C97 = 10 nF, C74 y C86 = 22 uF (14 uF efectivos supuestos). Usa los modelos de casos_v081.py.
Uso: python casos_v082.py ; python lanza.py 12 *.cir ; python analiza_v081.py *.txt      (81 = v0.81, 82 = v0.82)"""
from casos_v081 import cir
if __name__ == "__main__":
    L = []; N = dict(c97="10n", cin=14); OFF = "0 0"; HOLD = "0 0 3m 0 3.001m 1"; P = "0 0 5m 0 5.001m 1 35m 1 35.001m 0"
    REB = "0 0 5m 0 5.001m 1 5.3m 1 5.301m 0 5.9m 0 5.901m 1 6.1m 1 6.101m 0 7m 0 7.001m 1"
    for s, x in (("81", {}), ("82", N)):
        for vb in (4.4, 5.8, 6.6):                                     # U4 averiado antes de pulsar, 0,4 y 1 A; SW4 pegado y con rebotes
            for e in ("u4", "r12"):
                for il in (.4, 1):
                    L.append(cir(f"D_previo_{e}_{vb}_{il}A_{s}", ev=e, ta=1e-3, vb=f"PWL(0 0 10u {vb})", fin=20e-3, paso="500n", btn=HOLD, an=OFF, iload=il, **x))
            L.append(cir(f"D_rebote_u4_{vb}_{s}", ev="u4", ta=1e-3, vb=f"PWL(0 0 10u {vb})", fin=30e-3, paso="1u", btn=REB, an=OFF, iload=1, **x))
            for k in (1, 4, 6, 8, 12):                                 # U14 en corto: hasta donde aguantan los retardos
                L.append(cir(f"C_{vb}_x{k}_{s}", ev="u14", k=k, vb=f"PWL(0 0 10u {vb})", fin=24e-3, ta=20e-3, paso="500n", btn="0 0 3m 0 3.001m 1", **x))
    L += [cir(f"A_{v}_{r}_82", vb=f"PWL(0 0 {t} {v})", fin=t + .08, btn=f"0 0 {t+.02} 0 {t+.020001} 1", k=k, **N) for v in (4.35, 4.8, 5.8) for r, t, k in (("10us", 1e-5, 1), ("300ms", .3, 1), ("10us_x4", 1e-5, 4))]
    L += [cir("A_pegado_desde_el_principio_82", vb="PWL(0 0 10u 5)", btn="0 1", fin=.04, **N), cir("A_pegado_corte_vuelta_82", vb="PWL(0 5 30m 5 60m 3.9 80m 3.9 90m 5.8)", btn=HOLD, fin=.12, **N),
          cir("A_c97corto_soltado_82", vb="PWL(0 0 10u 5 40m 5 45m 4 60m 4 60.01m 5.8)", btn=P, fin=.09, extra="RCC97 KB KICK 1", **N),
          cir("A_c97corto_pegado_82", vb="PWL(0 0 10u 5 40m 5 45m 4 60m 4 60.01m 5.8)", btn=HOLD, fin=.09, extra="RCC97 KB KICK 1", **N),
          cir("A_c97corto_pegado_u4_82", ev="u4", ta=1e-3, vb="PWL(0 0 10u 5.8)", btn=HOLD, fin=.02, paso="1u", an=OFF, extra="RCC97 KB KICK 1", **N),
          cir("B_u17corto_82", vb="PWL(0 0 10u 5 40m 5 45m 4)", btn=P, fin=.07, extra="RU17X VBAT VPWR 0.1", **N),
          cir("D_u17corto_u4_82", ev="u4", vb="PWL(0 0 10u 5.8)", btn=P, fin=.04, paso="1u", extra="RU17X VBAT VPWR 0.1", **N), cir("D_u16abierto_u4_82", ev="u4", u16=False, vb="PWL(0 0 10u 5.8)", btn=P, fin=.04, paso="1u", **N),
          cir("B_previa_5.0_v08", False, vb="PWL(0 0 10u 4 25m 4 25.001m 5)", fin=.035, paso="5u", an=OFF), cir("B_previa_5.0_82", vb="PWL(0 0 10u 4 25m 4 25.001m 5)", fin=.035, paso="5u", an=OFF, **N)]
    for ms in (.1, .2):
        for il in (.12, .3): L.append(cir(f"B_micro_{ms}ms_{int(il*1e3)}mA_82", vb="PWL(0 0 10u 5.0)", rbt=f"PWL(0 0.3 40m 0.3 40.001m 1e6 {40+ms}m 1e6 {40.001+ms}m 0.3)", btn=P, iload=il, fin=60e-3, paso="10u", **N))
    print(" ".join(L))
