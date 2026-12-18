# -*- coding: utf-8 -*-
"""
Created on Thu Dec 17 2026

@author: raoul
"""
import numpy as np
from scipy.interpolate import interp1d
import json

g = 9.81
rho = 1.025              # t/m3, masses in ton
d_steel = 7.85           # t/m3
scale_factor = 2.1
t_hull = 0.020           # sides, deck, bottom and front
t_tank = 0.010
t_stern = 0.010
transition_piece = 230.0
GM_required = 1.0

# values from Opdracht_6.py
tp_diameter = 8.0
tp_height = 20.0
tp_gap = 1.0
deck_edge = 1.0
sling_height = 8.0
margin = 0.5
pile_top = 3
crane_edge = 6.0
crane_base = 5.0
jib_length = 32.5
pivot_height = 1
V_service = 5.0          # m/s
CF = 0.002
CP = 0.5

SWLmax = transition_piece/(1-6/100)
mass_ch = (34/100)*SWLmax
mass_cb = (17/100)*SWLmax
mass_s = (6/100)*SWLmax

jib_height = np.sin(np.pi/3)*jib_length
R_paal = np.cos(np.pi/3)*jib_length      # horizontal reach at 60 deg

# simple variation study, the first design is the chosen one:
# base, short, long, narrow, wide, more draught, more depth
L = np.array([100, 80, 130, 100, 100, 100, 100])
B = np.array([24, 24, 24, 20, 28, 24, 24])
H = np.array([6, 6, 6, 6, 6, 7, 8])
T = np.array([1.5, 1.5, 1.5, 1.5, 1.5, 2.5, 1.5])

print("SWLmax:")
print(f"{SWLmax:.3f} ton")

print("steel weight of the hull incl tank walls:")
# three tanks side by side: 1 port, 2 middle, 3 starboard (starboard is positive)
l_t = 0.20*L
b_t = 7.0
h_t = 0.60*H
v_tank = l_t*b_t*h_t
x_t1 = 0.47*L
x_t2 = 0.54*L
x_t3 = 0.47*L
y_t1 = -(B/2 - b_t/2)
y_t2 = 0*B
y_t3 = B/2 - b_t/2

f = d_steel*scale_factor
mass_bodem = L*B*t_hull*f
mass_dek = L*B*t_hull*f
mass_zijhuid = 2*L*H*t_hull*f
mass_stern = B*H*t_stern*f
mass_front = B*H*t_hull*f

# the bottom of a tank and the outer side of a side tank are already part of the
# hull. A side tank has a top, an inner side and two ends, the middle tank has
# both sides. The side tanks mirror each other, so their walls balance sideways
mass_top = l_t*b_t*t_tank*f
mass_side = l_t*h_t*t_tank*f
mass_ends = 2*b_t*h_t*t_tank*f
mass_tank_side = mass_top + mass_side + mass_ends
mass_tank_mid = mass_top + 2*mass_side + mass_ends
z_tank_side = (mass_top*h_t + (mass_side + mass_ends)*h_t/2)/mass_tank_side
z_tank_mid = (mass_top*h_t + (2*mass_side + mass_ends)*h_t/2)/mass_tank_mid

m_hull = (mass_bodem + mass_dek + mass_zijhuid + mass_stern + mass_front
          + 2*mass_tank_side + mass_tank_mid)
moment_x_hull = ((mass_bodem + mass_dek + mass_zijhuid)*L/2 + mass_front*L
                 + mass_tank_side*(x_t1 + x_t3) + mass_tank_mid*x_t2)
moment_z_hull = (mass_dek*H + (mass_zijhuid + mass_stern + mass_front)*H/2
                 + 2*mass_tank_side*z_tank_side + mass_tank_mid*z_tank_mid)
print(f"{m_hull[0]:.3f} ton")

# crane and transition pieces
delta = rho*L*B*T
x_crane = L/2
y_crane = B/2 - crane_edge
z_crane = H + pivot_height
z_deck = H + tp_height/2
# three TPs stay on deck at x = L/2-9, L/2 and L/2+9
x_lift = L/2 - (tp_diameter + tp_gap)    # deck place of the lifted TP
y_edge = B/2 - deck_edge - tp_diameter/2

print("lifting condition, one TP in the crane:")
mass_lift = mass_ch + mass_cb + mass_s + transition_piece + 3*transition_piece
moment_x_lift = mass_lift*x_crane
moment_y_crane = (mass_ch*y_crane + mass_cb*(y_crane + R_paal/2)
                  + (mass_s + transition_piece)*(y_crane + R_paal))
moment_z_lift = (mass_ch*z_crane + mass_cb*(z_crane + jib_height/2)
                 + (mass_s + transition_piece)*(z_crane + jib_height)
                 + 3*transition_piece*z_deck)

# tank 3 is empty, tank 1 and 2 from vertical and longitudinal equilibrium
A = delta - m_hull - mass_lift
Bm = delta*L/2 - moment_x_hull - moment_x_lift
m1_lift = (Bm - A*x_t2)/(x_t1 - x_t2)
m2_lift = A - m1_lift
# y of the deck TPs from transverse equilibrium
y_tp = -(moment_y_crane + m1_lift*y_t1 + m2_lift*y_t2)/(3*transition_piece)

fill1_lift = m1_lift/(rho*v_tank)
fill2_lift = m2_lift/(rho*v_tank)

n_free = 1*(fill1_lift > 0.005) + 1*(fill2_lift > 0.005)
KG_lift = (moment_z_hull + moment_z_lift + m1_lift*fill1_lift*h_t/2
           + m2_lift*fill2_lift*h_t/2)/delta
KB = T/2
BM = B**2/(12*T)
GM_lift = KB + BM - KG_lift
GM_corr_lift = GM_lift - n_free*(l_t*b_t**3/12)/(L*B*T)

print(f"y of the TPs on deck: {y_tp[0]:.3f} m")
print(f"filling tank 1/2/3: {fill1_lift[0]*100:.3f} / {fill2_lift[0]*100:.3f} / 0 %")
print(f"KG = {KG_lift[0]:.3f} m")
print(f"GM = {GM_lift[0]:.3f} m")
print(f"G'M = {GM_corr_lift[0]:.3f} m")

print("transport condition, four TPs on deck:")
mass_transport = mass_ch + mass_cb + mass_s + 4*transition_piece
moment_x_transport = ((mass_ch + mass_cb + mass_s)*x_crane
                      + 3*transition_piece*L/2 + transition_piece*x_lift)
moment_y_transport = ((mass_ch + mass_cb + mass_s)*y_crane
                      + transition_piece*(3*y_tp + y_edge))
moment_z_transport = ((mass_ch + mass_cb + mass_s)*z_crane
                      + 4*transition_piece*z_deck)

# tank 1 and 2 with tank 3 empty, and how they change per ton in tank 3
A = delta - m_hull - mass_transport
Bm = delta*L/2 - moment_x_hull - moment_x_transport
m1_empty = (Bm - A*x_t2)/(x_t1 - x_t2)
m2_empty = A - m1_empty
dm1 = (x_t2 - x_t3)/(x_t1 - x_t2)
dm2 = -1 - dm1
# filling of tank 3 from transverse equilibrium
m3 = (-(moment_y_transport + m1_empty*y_t1 + m2_empty*y_t2)
      /(dm1*y_t1 + dm2*y_t2 + y_t3))
m1 = m1_empty + dm1*m3
m2 = m2_empty + dm2*m3

fill1 = m1/(rho*v_tank)
fill2 = m2/(rho*v_tank)
fill3 = m3/(rho*v_tank)

n_free = 1*(fill1 > 0.005) + 1*(fill2 > 0.005) + 1*(fill3 > 0.005)
KG = (moment_z_hull + moment_z_transport + m1*fill1*h_t/2
      + m2*fill2*h_t/2 + m3*fill3*h_t/2)/delta
GM = KB + BM - KG
GM_corr = GM - n_free*(l_t*b_t**3/12)/(L*B*T)

print(f"filling tank 1/2/3: {fill1[0]*100:.3f} / {fill2[0]*100:.3f} / {fill3[0]*100:.3f} %")
print(f"KG = {KG[0]:.3f} m")
print(f"GM = {GM[0]:.3f} m")
print(f"G'M = {GM_corr[0]:.3f} m")

print("Influence of the filling of tank 3 on G'M, lifting condition:")
# try 0 to 100 % in steps of 1 %
k = 0
best_GM = 0.0
best_fill3 = 0.0
while k <= 100:
    fill3_try = k/100
    m3_try = fill3_try*rho*v_tank[0]
    A = delta[0] - m_hull[0] - mass_lift - m3_try
    Bm = delta[0]*L[0]/2 - moment_x_hull[0] - moment_x_lift[0] - m3_try*x_t3[0]
    m1_try = (Bm - A*x_t2[0])/(x_t1[0] - x_t2[0])
    m2_try = A - m1_try
    y_try = -(moment_y_crane[0] + m1_try*y_t1[0] + m2_try*y_t2[0]
              + m3_try*y_t3[0])/(3*transition_piece)
    fill1_try = m1_try/(rho*v_tank[0])
    fill2_try = m2_try/(rho*v_tank[0])
    KG_try = (moment_z_hull[0] + moment_z_lift[0] + m1_try*fill1_try*h_t[0]/2
              + m2_try*fill2_try*h_t[0]/2 + m3_try*fill3_try*h_t[0]/2)/delta[0]
    n_free = 1*(fill1_try > 0.005) + 1*(fill2_try > 0.005) + 1*(fill3_try > 0.005)
    GM_try = KB[0] + BM[0] - KG_try - n_free*(l_t[0]*b_t**3/12)/(L[0]*B[0]*T[0])

    # only fillings where tank 1 and 2 are possible and the TPs stay on deck
    if fill1_try >= 0 and fill1_try <= 1 and fill2_try >= 0 and fill2_try <= 1:
        if abs(y_try) <= y_edge[0]:
            print(f"tank 3: {k} %, y TPs = {y_try:.2f} m, G'M = {GM_try:.3f} m")
            if GM_try > best_GM:
                best_GM = GM_try
                best_fill3 = fill3_try
    k = k + 1

print(f"highest G'M = {best_GM:.3f} m with tank 3 filled {best_fill3*100:.0f} %")

print()
print("Warnings, chosen design:")
distance_deck = np.sqrt((tp_diameter + tp_gap)**2 + (y_tp - y_crane)**2)
distance_lift = np.sqrt((x_lift - x_crane)**2 + (y_edge - y_crane)**2)
distance_mid = abs(y_tp - y_crane)

ok_GM = (GM_corr_lift >= GM_required)*(GM_corr >= GM_required)
ok_tank2 = (x_t2 - l_t/2 >= 0)*(x_t2 + l_t/2 <= L)*(3*b_t <= B)*(h_t <= H)
ok_fill = ((fill1_lift >= 0)*(fill1_lift <= 1)*(fill2_lift >= 0)*(fill2_lift <= 1)
           *(fill1 >= 0)*(fill1 <= 1)*(fill2 >= 0)*(fill2 <= 1)
           *(fill3 >= 0)*(fill3 <= 1))
ok_reach = ((distance_deck <= R_paal)*(distance_lift <= R_paal)
            *(distance_mid <= R_paal)*(distance_mid >= crane_base + tp_diameter/2)
            *(abs(y_tp) <= y_edge))
ok_deck = tp_height + sling_height + margin <= pivot_height + jib_height
ok_pile = pile_top + tp_height + sling_height + margin <= (H-T) + pivot_height + jib_height

if not ok_GM[0]:
    print("WARNING: G'M is below the requirement")
if not ok_tank2[0]:
    print("WARNING: the tanks do not fit inside the barge next to each other")
if not ok_fill[0]:
    print("WARNING: a tank filling is below 0% or above 100%")
if not ok_reach[0]:
    print("WARNING: a TP position is outside the reach of the crane")
if not ok_deck:
    print("WARNING: crane is not high enough to lift a TP off the deck")
if not ok_pile[0]:
    print("WARNING: crane is not high enough to place a TP on the pile")
if ok_GM[0]*ok_tank2[0]*ok_fill[0]*ok_reach[0]*ok_deck*ok_pile[0]:
    print("none")

print()
print("Variation study (base, short, long, narrow, wide, draught, depth):")
valid = ok_GM*ok_tank2*ok_fill*ok_reach*ok_deck*ok_pile
resistance = 0.5*rho*V_service**2*(CF*(L*B + 2*L*T) + CP*B*T)
points_R = interp1d([resistance.min(), resistance.max()], [10, 6])(resistance)
points_LSW = interp1d([m_hull.min(), m_hull.max()], [10, 6])(m_hull)
points_cargo = 10.0      # all designs carry 4 TPs
points_crane = 10.0      # all designs have the same SWLmax
score = 0.23*points_R + 0.30*points_cargo + 0.23*points_LSW + 0.24*points_crane

print(f"L: {L} m")
print(f"B: {B} m")
print(f"H: {H} m")
print(f"T: {T} m")
print(f"light ship weight: {m_hull.round(0)} ton")
print(f"resistance: {resistance.round(0)} kN")
print(f"G'M lifting: {GM_corr_lift.round(2)} m")
print(f"score: {score.round(3)}")
print(f"meets all checks: {valid}")

print()
print("Chosen dimensions:")
print(f"L = {L[0]} m, B = {B[0]} m, H = {H[0]} m, T = {T[0]} m")
print(f"speed = {V_service} m/s")

# antwoordenblad, same structure as json_export_v6.py
# the calculation measures x from the stern, the rompgenerator and the answer
# sheet measure from App (slider Lpp/L0.85H = 0.94)
x_app = (1 - 0.94)*L[0]

# deviation of the balance when it is calculated again with the output of the
# rompgenerator (Gr4_V1.0): x from App, y positive to port, lifting condition
V_buoyant = 3600.0             # m3, MainShipParticulars
x_COB = 44.0002
m_shell = 3744*t_hull*f        # HullAreaData: shell, deck and transom
m_deck = 2400*t_hull*f
m_transom = 144*t_stern*f
m_water1 = 404.9892*rho        # TankData
m_water2 = 23.7686*rho
# the generator lists the hull faces of the tanks as well, so for the tank walls
# the masses above are used. TPs and crane house come from Cargo_data, the boom,
# sling and hanging TP from the crane geometry
masses = np.array([m_shell, m_deck, m_transom,
                   mass_tank_side[0], mass_tank_mid[0], mass_tank_side[0],
                   m_water1, m_water2,
                   transition_piece, transition_piece, transition_piece,
                   mass_ch, mass_cb, mass_s + transition_piece])
x_gen = np.array([45.9233, 44.0002, -5.9998,
                  41, 48, 41,
                  41, 48,
                  35, 44, 53,
                  44, 44, 44])
y_gen = np.array([0, 0, 0,
                  8.5, 0, -8.5,
                  8.5, 0,
                  4.351, 4.351, 4.351,
                  -6, -6 - R_paal/2, -6 - R_paal])
# weight minus buoyancy, from ton to kg
dev_vertical = (np.sum(masses) - V_buoyant*rho)*1000
dev_long = (np.sum(masses*x_gen) - V_buoyant*rho*x_COB)*1000
dev_trans = np.sum(masses*y_gen)*1000

print()
print("Deviation with the rompgenerator output:")
print(f"vertical: {dev_vertical:.1f} kg")
print(f"longitudinal: {dev_long:.1f} kgm")
print(f"transverse: {dev_trans:.1f} kgm")

# in the answer sheet starboard is negative (slewing angle 270 = starboard)
antwoordblad = {
    "Project_info": {"groupnumber": 4, "study_year": 2026,
                     "name_rhino_file": "Gr4_V1.0_bak.3dm",
                     "name_Grasshopper_file": "Gr4_V1.0_bak.gh",
                     "group_version": 1.0},
    "CONSTANTS": {"SPECIFIC_GRAVITY_STEEL": 7850,
                  "SPECIFIC_GRAVITY_SEAWATER": 1025},
    "main_dimensions": {"is_ship_shape": False, "length_m": float(L[0]),
                        "breadth_m": float(B[0]), "depth_m": float(H[0]),
                        "draught_m": float(T[0])},
    "ship_construction": {"shell_thickness_mm": 20, "stern_thickness_mm": 10,
                          "bulkhead_thickness_mm": 10, "stiffening_factor": 2.1},
    "crane": {"has_crane": True, "swl_max_ton": round(SWLmax, 3),
              "tp_in_hook": True, "weight_tp_in_crane_ton": transition_piece,
              "length_cranehouse_m": 6, "pivot_height_m": pivot_height,
              "length_jib_m": jib_length, "slewing_angle_deg": 270,
              "jib_angle_deg": 60, "lcg_cranehouse_m": round(float(x_crane[0] - x_app), 3),
              "tcg_cranehouse_m": float(-y_crane[0])},
    "deckcargo": {"weight_transition_piece_ton": 230,
                  "transition_pieces": [
                      {"lcg_m": round(float(L[0]/2 + 9 - x_app), 3), "tcg_m": round(float(-y_tp[0]), 3)},
                      {"lcg_m": round(float(L[0]/2 - x_app), 3), "tcg_m": round(float(-y_tp[0]), 3)},
                      {"lcg_m": round(float(L[0]/2 - 9 - x_app), 3), "tcg_m": round(float(-y_tp[0]), 3)},
                      {"lcg_m": None, "tcg_m": None}]},     # this TP hangs in the crane
    "tanks": {"nr_wb_tanks": 3, "nr_wb_tanks_empty": 1,
              "calculated_tank1_filling_percentage": round(float(fill1_lift[0])*100, 3),
              "calculated_tank2_filling_percentage": round(float(fill2_lift[0])*100, 3),
              "calculated_tank3_filling_percentage": 0.0,
              "set_tankfillings_in_rhino": True,
              "lcg_tank2": round(float(x_t2[0] - x_app), 3),
              "set_position_tank2_in_rhino": True},
    "equilibrium_deviations": {
        "deviation_vertical_force_equilibrium": round(float(dev_vertical), 1),
        "deviation_longitudinal_moment_equilibrium": round(float(dev_long), 1),
        "deviation_transverse_moment_equilibrium": round(float(dev_trans), 1)},
    "stability": {"initial_stability_without_fse": round(float(GM_lift[0]), 3),
                  "initial_stability_with_fse": round(float(GM_corr_lift[0]), 3)},
    "resistance_holtrop_mennen": {"design_speed_knots": 14, "c_stern": None,
                                  "entrance_angle_location": 33,
                                  "total_resistance_kN": None},
    "hull_longitudinal_strength": {"maximum_moment_Nm": None,
                                   "location_max_moment_m": None,
                                   "maximum_deflection_m": None,
                                   "location_max_deflection_m": None},
    "scoring_design_competition": {"total_resistance_kN": None,
                                   "cargo_weight_ton": 4*transition_piece,
                                   "hull_weight_ton": round(float(m_hull[0]), 3),
                                   "swl_max_ton": round(SWLmax, 3)},
    "student_comments": "Barge, lifting condition: 3 TPs on deck and 1 in the crane. "
                        "Tanks 20 x 7 x 3.6 m side by side (1 port, 2 middle, 3 starboard), "
                        "lcg 41/48/41 m from App, tcg 8.5/0.0/-8.5 m."
}

json.dump(antwoordblad, open("OUTPUT/antwoordenblad_Gr_4_V1.0.json", "w"), indent=4)
