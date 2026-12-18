# -*- coding: utf-8 -*-
"""
Created on Fri Oct 16 07:12:55 2026

@author: raoul
"""

import numpy as np

d1 = 0
d2 = np.cos(np.pi/3)*32.5*0.5*np.sin(3*np.pi/2)
d3 = np.cos(np.pi/3)*32.5*np.sin(3*np.pi/2)
transition_piece = 230000
g = 9.81
d_steel = 7850
scale_factor = 2.1
t = 9.5

print("SWLmax, load transition piece 230tons:")
SWLmax = transition_piece/(1-6/100)
print(f"SWLmax has max load: {SWLmax:.0f} Kg")

mass_ch = (34/100)*SWLmax
mass_cb = (17/100)*SWLmax
mass_s = (6/100)*SWLmax

print(f"mass of the pilot house: {mass_ch:.2f} Kg")
print(f"mass of the crane beam: {mass_cb:.2f} Kg")
print(f"mass of the hijsgerei: {mass_s:.2f} Kg")

total_weight_crane = (mass_cb+mass_ch+mass_s+transition_piece)
print(f"total mass of the crane: {total_weight_crane:.0f} Kg")

print("TCG crane beam:")
tcg_crane_beam = d2-2
print(f"{tcg_crane_beam:.3f} m")

print("mass of the romp in kg:")

mass_zijhuid = (20/1000)*70*13*d_steel
mass_dek = (20/1000)*24*70*d_steel
mass_bodem = (20/1000)*24*70*d_steel
mass_voorschot = (20/1000)*24*13*d_steel
mass_achterschot = (10/1000)*24*13*d_steel

m_romp = scale_factor*(2*mass_zijhuid+mass_dek+mass_bodem+mass_voorschot+mass_achterschot)
print(f"{m_romp:.0f} Kg")

print("mass of the tankschotten in kg:")

mass_lt = (10/1000)*70*13*d_steel
mass_lb = (10/1000)*70*8*d_steel
mass_lh = (10/1000)*8*13*d_steel
mass_lt2 = (10/1000)*34*13*d_steel
mass_lb2 = (10/1000)*34*8*d_steel
mass_lh2 = (10/1000)*8*13*d_steel

m_schotten = scale_factor*(2*mass_lt+2*mass_lh2)
print(f"{m_schotten:.0f} Kg")

print("LCG of the romp in m:")

x_lpp = 65.619
x_zijhuid = 70*0.5-(70-x_lpp)
x_dek = x_zijhuid
x_bodem = x_zijhuid
x_voorschot = x_lpp
x_achterschot = x_lpp-70

moment_romp = scale_factor*(
    2*mass_zijhuid*x_zijhuid
    + mass_dek*x_dek
    + mass_bodem*x_bodem
    + mass_voorschot*x_voorschot
    + mass_achterschot*x_achterschot)

lcg_romp = (moment_romp/m_romp)
print(round(lcg_romp, 3), "m")

print("mass of ballast tank 3 in kg:")

d_water = 1025
volume_t3 = 70*8*13
mass_filled_t3 = (65/100)*volume_t3*d_water

print(f"{mass_filled_t3:.0f} kg")

print("mass of ballast tank 1 in kg:")

x_t3 = (24/2)-(8/2)

moment_crane = (
    mass_ch*-2
    + mass_cb*tcg_crane_beam
    + (mass_s+transition_piece)*(-2++d3))

moment_deck = 4*transition_piece*-6

mass_filled_t1 = mass_filled_t3-(moment_crane+moment_deck)/x_t3

print(f"{mass_filled_t1:.3f} kg")
print("% tank filling 1, with 65% ballast in tank 3:")

percentage_filled_t1 = 100-(100*(volume_t3*d_water-(mass_filled_t1))/(volume_t3*d_water))
print(f"{percentage_filled_t1:.4} %")

print("mass of ballast tank 2 in kg")

moment_t1_about_t3 = (8*2)*mass_filled_t1
moment_crane_about_t3 =(
    mass_ch*(x_t3-2)
    + mass_cb*(tcg_crane_beam+x_t3)
    + (mass_s+transition_piece)*(d3+x_t3-2))

moment_t1_t3 = mass_filled_t1*(2*x_t3)
moment_romp_t3 = m_romp*x_t3
moment_schotten_t3 = m_schotten*x_t3
moment_deck_t3 = (4*transition_piece)*(x_t3-6)

mass_displacement = 70*24*9.5*d_water
moment_buoyancy_t3 = mass_displacement*x_t3

mass_filled_t2 = (
    moment_buoyancy_t3
    - moment_crane_about_t3
    - moment_t1_t3
    - moment_romp_t3
    - moment_schotten_t3
    - moment_deck_t3 )/x_t3

print(f"{mass_filled_t2:.4f} kg")
print("% tank filling 2:")

volume_t2 = 20*8*13
total_mass_t2 = volume_t2*d_water
percentage_filled_t2 = 100-(100*(total_mass_t2-mass_filled_t2))/(total_mass_t2)

print(f"{percentage_filled_t2:.4} %")

print("LCG of tank 2 in m:")

lcg_buoyancy = 70*0.5-(70-x_lpp)

mass_ballast_l = scale_factor*2*mass_lt
mass_ballast_d = scale_factor*2*mass_lh2

moment_known = (
    m_romp*lcg_romp
    + mass_ballast_l*lcg_buoyancy
    + total_weight_crane*39
    + (4*transition_piece)*39
    + (mass_filled_t1+mass_filled_t3)*lcg_buoyancy)

lcg_t2 = (mass_displacement*lcg_buoyancy-moment_known)/(mass_filled_t2+mass_ballast_d)

print(f"{lcg_t2:.4f} m")

print("LCG of dwarsscheepse tankschotten van tank 2 tm loodlijn in m:")

lcg_dwarsschotten_t2 = lcg_t2

print(f"{lcg_dwarsschotten_t2:.4f} m")
print()

print("Antworden Deelopdracht 3:")
print("VCG from the crane and the load together:")

mass_crane_load = (4*transition_piece + mass_cb
                   + mass_ch + mass_s + transition_piece)
depth = 13
pivot = 13 + 1
tip_h = pivot + np.sin(np.pi/3)*32.5

kg_transtion_piece = tip_h*transition_piece
kg_transtion_pieces = 4*(23*transition_piece)
kg_cb = (pivot + np.sin(np.pi/3)*32.5*0.5)*mass_cb
kg_ch = pivot*mass_ch
kg_s  = tip_h*mass_s

VCG_crane_load = (kg_transtion_pieces + kg_cb
                  + kg_ch + kg_s + 
                  kg_transtion_piece)/mass_crane_load

print(f"{VCG_crane_load:.4f} m")
print("VCG from the hull excl ballast:")

kg_dek = depth*mass_dek
kg_zijhuid = 2*mass_zijhuid*depth/2
kg_bodem = mass_bodem*0
kg_achtershoot = mass_achterschot*depth/2
kg_voorschot = mass_voorschot*depth/2

VCG_romp = scale_factor*(kg_dek + kg_zijhuid + kg_bodem
            + kg_achtershoot + kg_voorschot)/m_romp

print(f"{VCG_romp:.4f} m")
print("VCG from the crane load:")

VCG_load = kg_transtion_piece/transition_piece

print(f"{VCG_load:.4f} m")
print("VCG from the schotten:")

kg_lt = mass_lt*depth/2
kg_lh2 = mass_lh2*depth/2

VCG_schotten = scale_factor*(2*kg_lt + 2*kg_lh2)/m_schotten

print(f"{VCG_schotten:.4f} m")
print("VCG of the tank fillings:")

z_t1 = ((percentage_filled_t1/100)*volume_t3/(70*8))/2
z_t2 = ((percentage_filled_t2/100)*volume_t3/(70*8))/2
z_t3 = ((65/100)*volume_t3/(70*8))/2

kg_t1 = z_t1*mass_filled_t1
kg_t2 = z_t2*mass_filled_t2
kg_t3 = z_t3*mass_filled_t3

VCG_schotten_filled = (kg_t1 + kg_t2 
                + kg_t3)/(mass_filled_t1
                          + mass_filled_t2
                          + mass_filled_t3)
                          
print(f"{VCG_schotten_filled:.4f} m")
print("Vertical of B from the vessel:")

vcb = t/2        # = 10/2 = 5.000 m

print(f"{vcb:.4f} m")
print("VVC of tank 3 in m:")

l_t3 = 70
b_t3 = 8
i_t3 = l_t3*b_t3**3/12                        # free surface moment of inertia [m^4]
volume_displaced = mass_displacement/d_water  

VVC_t3 = i_t3/volume_displaced

print(f"{VVC_t3:.4f} m")
print("BM in m:")

I_wl = (70*24**3)/12
BM = I_wl/(70*24*9.5)

print(f"{BM:.4f} m")
print("GM excl vloeistof correction:")

KG_vessel = (VCG_crane_load*mass_crane_load
             + VCG_romp*m_romp
             + VCG_schotten*m_schotten
             + VCG_schotten_filled*(mass_filled_t1 + mass_filled_t2 + mass_filled_t3)
            )/mass_displacement

GM = vcb + BM - KG_vessel
print(f"{GM:.4f} m")
print("G'M WITH vloeistof correction:")

VVC_t2 = (20*8**3/12)/volume_displaced
KG_vessel_correction = 2*VVC_t3 + VVC_t2

gm_ = GM - KG_vessel_correction

print(f"{gm_:.4f} m")
print("Voldoet het vaartuig aan de stabiliteitseisen van de opdrachtgever?")

GM_required = 1.0

if gm_ >= GM_required:
    print("ja")
else:
    print("nee")



