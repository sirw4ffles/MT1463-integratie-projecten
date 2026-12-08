# -*- coding: utf-8 -*-
"""
Created on Wed Nov 11 18:45:42 2026

@author: raoul
"""
import numpy as np
from scipy.interpolate import interp1d
import json

g = 9.81
rho = 1025
d_s = 7850
scale_factor = 2.1
t_ballest = 0.010
transition_piece = 230000
d2 = np.cos(np.pi/3)*32.5*0.5
d3 = np.cos(np.pi/3)*32.5
lcg_cranehouse = 39.0   # Input_Gr98_V1.4.json: lcg_cranehouse_m
tcg_cranehouse = -2.0   # Input_Gr98_V1.4.json: tcg_cranehouse_m
# slewing angle 270 deg (Input json): the jib points to -y (starboard), so arms are subtracted
tcg_crane_beam = tcg_cranehouse-d2
lcb = 31.9109           # MainShipParticulars_Gr98_V1.4.json: COB_m[0]

print("SWLmax, load transition piece 230tons:")
SWLmax = transition_piece/(1-6/100)
print(f"SWLmax has max load: {SWLmax:.0f} Kg")

mass_ch = (34/100)*SWLmax
mass_cb = (17/100)*SWLmax
mass_s = (6/100)*SWLmax

total_weight_crane = (mass_cb+mass_ch+mass_s+transition_piece)
print(f"total mass of the crane: {total_weight_crane:.0f} Kg")

print("Weight of the hull excl ballest tanks:")
csv_data = np.genfromtxt('HullAreaData_Gr98_V1.4/HullAreaData_Gr98_V1.4.csv', 
                         delimiter=',', 
                         skip_header=2)
area = csv_data[:, 1]   # get the second column out of the data
t = np.array([0.010, 0.020, 0.020]) 

def weight_romp(d_s, t, area, scale_factor):
    return area*t*d_s*scale_factor

W_romp = weight_romp(d_s, t, area, scale_factor)

print(f"{W_romp.sum():.2f} Kg")

print("Weight of the Ballest tanks excl Hull:")
csv_tanks = np.genfromtxt('HullAreaData_Gr98_V1.4/TankBHD_Data_Gr98_V1.4.csv', 
                         delimiter=',', 
                         skip_header=2)

area_tank = csv_tanks[:,0]

def weight_ballesttanks(d_s, t_ballest, area_tank, scale_factor):
    return area_tank*t_ballest*d_s*scale_factor

W_tanks = weight_ballesttanks(d_s, t_ballest, area_tank, scale_factor)
print(f"{W_tanks.sum():.2f} Kg")

print("LCG of the romp zonder ballast:")

csv_data = np.genfromtxt('HullAreaData_Gr98_V1.4/HullAreaData_Gr98_V1.4.csv', 
                         delimiter=',', 
                         skip_header=2)
area = csv_data[:, 1]
lca = csv_data[:, 2] # get the third column out of the data
t = np.array([0.010, 0.020, 0.020]) 

def LCG_romp(d_s, t, area, scale_factor, lca):
    return area*t*d_s*scale_factor*lca
m_romp = area * t * d_s * scale_factor

lcg_romp = LCG_romp(d_s, t, area, scale_factor, lca)/ m_romp.sum()

print(f"{lcg_romp.sum():.3f} m")

print("Area of cubical dwarstankschot van tank 2:")

side_panel = 20*13*0.01          
bottom_top_panel = 20*8*0.01
caps = 8*13*0.01

area_t2 = 2*side_panel+2*bottom_top_panel+2*caps
print(f"{area_t2:.3f} m^2 ")

print("Area of dwarstankschot van tank 2:")

csv_tanks = np.genfromtxt('HullAreaData_Gr98_V1.4/TankBHD_Data_Gr98_V1.4.csv', delimiter=',', skip_header=2)
A_tank2 = csv_tanks[4, 0]

print(f"{A_tank2:.3f} m^2")

print("mass of ballast tank 1:")

csv_vtank1 = np.genfromtxt('HullAreaData_Gr98_V1.4/Tank1_Diagram_Volume_Gr98_V1.4.csv', delimiter=',', skip_header=2)
csv_vtank3 = np.genfromtxt('HullAreaData_Gr98_V1.4/Tank3_Diagram_Volume_Gr98_V1.4.csv', delimiter=',', skip_header=2)
v_t3 = csv_vtank3[8, 2]      # row 8 = 65 % filling of tank 3 (TankData json: 65.0 %)
m_tank3 = v_t3*rho

x_t3 = csv_vtank3[8, 4]
moment_t3 = m_tank3*x_t3

moment_crane = (
    mass_ch*tcg_cranehouse
    + mass_cb*tcg_crane_beam
    + (mass_s+transition_piece)*(tcg_cranehouse-d3))

moment_deck = 4*transition_piece*-6    # 4 pieces, all at tcg -6 m (Input json)

# all transverse moments must sum to zero thus tank 1 has to deliver
moment_t1 = -(moment_t3 + moment_crane + moment_deck)

moment_arm = csv_vtank1[:, 2]*rho*csv_vtank1[:, 4]
v_tank1 = float(interp1d(moment_arm, csv_vtank1[:, 2], kind='cubic')(moment_t1))
m_tank1 = v_tank1*rho
percentage_filling_t1 = float(interp1d(moment_arm, csv_vtank1[:, 1], kind='cubic')(moment_t1))

print(f"{m_tank1:.2f} kg")
print(f"{v_tank1:.3f} m^3")
print("% tank filling 1, with 65% ballast in tank 3:")
print(f"{percentage_filling_t1 :.4f} %")

print("mass of ballast tank 2:")

csv_vtank2 = np.genfromtxt('HullAreaData_Gr98_V1.4/Tank2_Diagram_Volume_Gr98_V1.4.csv', delimiter=',', skip_header=2)
displacement = rho*10563.7476 #extracted out of mainschipD, as using lines of code to extract the value is not viable

m_tank2 = displacement - (W_romp.sum() + W_tanks.sum() + total_weight_crane + 4*transition_piece + m_tank1 + m_tank3)
v_tank2 = m_tank2/rho

print(f"{m_tank2:.2f} Kg")

full_volume_tank2 = csv_vtank2[10, 2]
total_mass_tank2 = full_volume_tank2*rho
percentage_filled_t2 = 100-(100*(total_mass_tank2-m_tank2))/(total_mass_tank2)

print("% of ballast tank 2:")
print(f"{percentage_filled_t2:.3f} %")
print("LCG of tank 2 in m:")

total_moment = lcb*displacement
lcg_t3 = csv_vtank3[8, 3]
lcg_t1 = float(interp1d(moment_arm, csv_vtank1[:, 3], kind='cubic')(moment_t1))

moment_L_hull    = (m_romp*lca).sum()
moment_L_bhd     = (W_tanks*csv_tanks[:, 1]).sum()
moment_L_crane   = total_weight_crane*lcg_cranehouse   # jib slewed 270 deg: all crane parts at lcg 39
moment_L_deck    = 4*transition_piece*39               
moment_L_tank1   = m_tank1*lcg_t1
moment_L_tank3   = m_tank3*lcg_t3

moment_excl_tank2 = (moment_L_hull + moment_L_bhd + moment_L_crane
                     + moment_L_deck + moment_L_tank1 + moment_L_tank3)

lcg_t2 = (total_moment - moment_excl_tank2)/m_tank2

print(f"{lcg_t2:.3f} m")

lcg_aft2 = lcg_t2 - 10      # tank 2 is 20 m long
lcg_fwd2 = lcg_t2 + 10
print(f"lcg aft_bhd tnk2: {lcg_t2 - 10:.3f} m")
print(f"lcg fwd_bhd tnk2: {lcg_t2 + 10:.3f} m")

print("Valt tank 2 nog binnen de lengte loodlijnen lpp:")

lpp = 65.6185   # MainShipParticulars_Gr98_V1.4.json: Lpp_at_85%H_m
if lcg_fwd2 <= lpp:
    print("true")
else:
    print("false")
    
print("is the height of the crane boom high enough to lift the transition piece on the fundatiepaal:")
jib_length = 32.5
pivot_height = 1
height_tip_deck = pivot_height + np.sin(np.pi/3)*jib_length
height_tip_water = height_tip_deck + (13 - 9.5)

h_pile = 3      # foundation pile sticks 3 m above sea level (Hoofdopdracht)
h_piece = 20    # transition piece is 20 m high (Hoofdopdracht)
h_sling = 8     
h_needed = h_pile + h_piece + h_sling

if height_tip_water >= h_needed:
    print("true")
else:
    print("false")

print("does the crane have enough reach to lift the transition pieces off the deck:")

lcg_crane = lcg_cranehouse
tcg_crane = tcg_cranehouse
lcg_pieces = np.array([22.825, 31.325, 46.675, 55.175])   # Input_Gr98_V1.4.json
tcg_pieces = np.array([-6, -6, -6, -6])

distance = np.sqrt((lcg_pieces - lcg_crane)**2 + (tcg_pieces - tcg_crane)**2)
print(f"reach of the crane: {d3:.3f} m")
print(f"distance to the pieces: {distance.round(3)} m")

if np.all(distance <= d3 + 0.001):
    print("true")
else:
    print("false")

print(f"SWLmax: {SWLmax:.0f} kg, load: {transition_piece} kg")

if SWLmax >= transition_piece:
    print("true")
else:
    print("false")

print("SWL at the jib angle needed to reach each piece (100 % at 60 deg or more, 50 % at 0 deg, linear in between):")

jib_angle_needed = np.degrees(np.arccos(distance/jib_length))
SWL_available = SWLmax*(0.5 + 0.5*np.minimum(jib_angle_needed, 60)/60)
load_needed = transition_piece + mass_s      # SWL includes the hook and lifting equipment

print(f"jib angle needed: {jib_angle_needed.round(2)} deg")
print(f"SWL available: {SWL_available.round(0)} kg, needed: {load_needed:.0f} kg")

if np.all(SWL_available >= load_needed - 1):
    print("true")
else:
    print("false")
print()

print("Antworden Deelopdracht 4")
print("VCB of the vessel:")

json_mainship = json.load(open('HullAreaData_Gr98_V1.4/MainShipParticulars_Gr98_V1.4.json'))
vcb_vessel = json_mainship['VOLUME RELATED DATA (MOULDED)']['COB_m'][2]

print(f"{vcb_vessel:.3f}m")
print("VCG of the hull excl ballast:")

area = csv_data[:,1]
vca = csv_data[:,4]
t = np.array([0.010, 0.020, 0.020])

KG_hull = (m_romp*vca).sum()/m_romp.sum()

print(f"{KG_hull:.3f}m")
print("VCG of the ballast tanks:")

area_tank = csv_tanks[:,0]
vcg_tank = csv_tanks[:,3]

VCG_tanks = (W_tanks*vcg_tank).sum()/W_tanks.sum()

print(f"{VCG_tanks:.3f}m")
print("VCG of tank 3:")

vcg_tank3 = csv_vtank3[8, 5]     # row 8 = 65 % filling of tank 3 (TankData V1.4 json: 65.0 %)

print(f"{vcg_tank3:.3f}m")
print("VCG of tank 2:")

t = 13/2 # depth of tank
vcg_tank2 = (percentage_filled_t2/100)*t

print(f"{vcg_tank2:.3f}m")
print("VCG of tank 1:")

vcg_tank1 = percentage_filling_t1 = float(interp1d(moment_arm, csv_vtank1[:, 5], kind='cubic')(moment_t1))

print(f"{vcg_tank1:.3f}m")
print("moment of inertia due to ballast correction tank 3:")

json_tank3 = json.load(open('HullAreaData_Gr98_V1.4/TankData_Gr98_V1.4.json'))
I_t3 = json_tank3['Tank3']['Inertia_WB_plane_m4'][0]

print(f"{I_t3:.3f}m^4")
print("moment of inertia due to ballast correction tank 2:")

csv_wl2 = np.genfromtxt('Tank2_Diagram_Waterplane_Gr98_V1.4.csv', delimiter=',', skip_header=2)
I_t2 = csv_wl2[0, 6]

print(f"{I_t2:.3f}m^4")
print("moment of inertia due to ballast correction tank 1:")

wp_t1 = np.genfromtxt('Tank1_Diagram_Waterplane_Gr98_V1.4.csv', delimiter=',', skip_header=2)
I_t1 = float(interp1d(moment_arm, wp_t1[:, 6], kind='cubic')(moment_t1))

print(f"{I_t1:.3f}m^4")
print("GM excl vloeistof correction:")

# metacentre height of the shape
I_T = json_mainship['DATA OF UNDERWATER AREAS (MOULDED)']['Inertia_WPA_around_COF_m4'][0]
V = json_mainship['VOLUME RELATED DATA (MOULDED)']['Buoyant_Volume_m3']
KM = vcb_vessel + I_T/V                    # KM = KB + BM, with BM = I_T/V

# heights above the keel of the crane parts and deck cargo (same as deelopdracht 3)
deck_height = 13
vcg_tp_deck = deck_height + 20/2                                       # 4 TPs on deck
vcg_house = deck_height + pivot_height                                 # crane house
vcg_jib = deck_height + pivot_height + (jib_length/2)*np.sin(np.pi/3)  # jib, mid-length
vcg_tip = deck_height + height_tip_deck                                # jib tip
vcg_spreader = vcg_tip
vcg_tp_hook = vcg_tip

# KG = sum(mass * vcg) / sum(mass)
items = [(m_romp.sum(), KG_hull),
         (W_tanks.sum(), VCG_tanks),
         (m_tank3, vcg_tank3),
         (m_tank2, vcg_tank2),
         (m_tank1, vcg_tank1),
         (mass_ch, vcg_house),
         (mass_cb, vcg_jib),
         (mass_s, vcg_spreader),
         (transition_piece, vcg_tp_hook),
         (4*transition_piece, vcg_tp_deck)]

KG = sum(m*z for m, z in items)/sum(m for m, z in items)
GM = KM - KG

print(f"{GM:.3f}m")
print("G'M incl vloeistof correction:")

FSC = (I_t1 + I_t2 + I_t3)/V               # free surface correction
GM_corr = GM - FSC

print(f"{GM_corr:.3f}m")
print("Voldoet het vaartuig aan de stabiliteitseisen van de opdrachtgever?")

GM_required = 1.0
if GM_corr >= GM_required:
    print("ja")
else:
    print("nee")
