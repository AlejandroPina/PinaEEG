"""Presupuesto paramétrico en USD y EUR. Sin pedidos ni cotización vinculante."""
usd_eur = 0.92  # hipótesis
tax = 0.21
for high in (False,True):
    bare = 60 if high else 25
    delivery_bare = 25 if high else 15
    delivery = 70 if high else 30
    other = 65 if high else 35
    loading = 30 if high else 15
    manual = 45 if high else 15
    assembly = 8.18+1.53+loading*3.07+1100*.0016+10*1.64+3.58+60*.0164
    def eur(cost):
        return round(cost*usd_eur*(1+tax),2)
    print("Escenario alto" if high else "Escenario bajo")
    print("Cinco PCB puestas en destino",eur(bare+delivery_bare),"EUR")
    print("Servicio base PCBA",round(assembly,2),"USD")
    for adc in (51.5642,207.0408):
        subtotal = bare + assembly + manual + 2*(adc+13*5.25+other) + delivery
        print("ADC",adc,"USD. Lote EUR",eur(subtotal),"por montada",eur(subtotal/2))
