import streamlit as st
import math

st.title("Beam Shear Envelope + Stirrup Design (Pattern Loading)")

st.sidebar.header("Inputs")
L = st.sidebar.number_input("Span L (ft)", value=25.0, step=0.5)
D = st.sidebar.number_input("Unfactored dead load D (k/ft)", value=1.8, step=0.1)
LL = st.sidebar.number_input("Unfactored live load L (k/ft)", value=1.4, step=0.1)

fc = st.sidebar.number_input("Concrete strength f'c (psi)", value=4500.0, step=100.0)
bw = st.sidebar.number_input("Web width b_w (in)", value=12.0, step=1.0)
d_in = st.sidebar.number_input("Effective depth d (in)", value=17.5, step=0.5)

fyt = st.sidebar.number_input("Stirrup steel f_yt (psi)", value=40000.0, step=1000.0)
Av_leg = st.sidebar.number_input("Area per stirrup leg (in^2) (No.3=0.11)", value=0.11, step=0.01)
n_legs = st.sidebar.number_input("Number of legs crossing shear plane", value=2, step=1)

phi = st.sidebar.number_input("phi (shear)", value=0.75, step=0.05)

st.sidebar.subheader("Load factors")
fd = st.sidebar.number_input("Dead factor", value=1.2, step=0.1)
fl = st.sidebar.number_input("Live factor", value=1.6, step=0.1)

# Factored loads
wDu = fd * D
wLu = fl * LL

st.write(f"**Factored dead load:** wDu = {wDu:.2f} k/ft")
st.write(f"**Factored live load:** wLu = {wLu:.2f} k/ft")

half = L / 2.0

def reactions_case(case):
    """
    case = 1: D+L full
    case = 2: D full + L left half
    case = 3: D full + L right half
    """
    if case == 1:
        wu = wDu + wLu
        RA = RB = wu * L / 2.0
        return RA, RB
    elif case == 2:
        w_left = wDu + wLu
        w_right = wDu
        W = w_left*half + w_right*half
        M = (w_left*half)*(half/2.0) + (w_right*half)*(half + half/2.0)
        RB = M / L
        RA = W - RB
        return RA, RB
    elif case == 3:
        # mirror of case 2
        RA2, RB2 = reactions_case(2)
        return RB2, RA2
    else:
        raise ValueError("bad case")

def shear_at_x(case, x):
    """x in ft from left support"""
    RA, RB = reactions_case(case)
    if case == 1:
        wu = wDu + wLu
        return RA - wu*x
    elif case == 2:
        if x <= half:
            w = wDu + wLu
            return RA - w*x
        else:
            # subtract full left-half load plus dead on right portion
            V_half = RA - (wDu + wLu)*half
            return V_half - wDu*(x - half)
    elif case == 3:
        if x <= half:
            return RA - wDu*x
        else:
            V_half = RA - wDu*half
            return V_half - (wDu + wLu)*(x - half)

# Report key shears
st.subheader("Key Shear Values")
for c in [1, 2, 3]:
    RA, RB = reactions_case(c)
    Vmid = shear_at_x(c, half)
    st.write(f"**Case {c}:** RA={RA:.2f} k, RB={RB:.2f} k,  V(mid)={Vmid:.2f} k")

Venv_mid = max(abs(shear_at_x(2, half)), abs(shear_at_x(3, half)), abs(shear_at_x(1, half)))
st.write(f"### Shear envelope at midspan = ±{Venv_mid:.2f} k")

# Eq 6-22 check (pattern live load only)
Veq = wLu * L / 8.0
st.write(f"**Eq. 6-22 style check:** wLu*L/8 = {Veq:.2f} k")

# Shear design at x = d from support
st.subheader("Shear Reinforcement Design at x = d from support")
d_ft = d_in / 12.0
Vu = shear_at_x(1, d_ft)  # worst case is usually full D+L near support
st.write(f"Take Vu at x=d = {d_ft:.3f} ft: **Vu = {Vu:.2f} k** (from full-span D+L)")

# Concrete shear
sqrt_fc = math.sqrt(fc)
Vc = 2.0 * sqrt_fc * bw * d_in  # lb
Vc_k = Vc / 1000.0
st.write(f"Vc = 2*sqrt(fc')*bw*d = **{Vc_k:.2f} k**")

Vs_req = Vu/phi - Vc_k
Vs_req = max(Vs_req, 0.0)
st.write(f"Required Vs = Vu/phi - Vc = **{Vs_req:.2f} k**")

Av = n_legs * Av_leg
Vs_per_s = (Av * fyt * d_in) / 1000.0  # kips * in / s(in)
if Vs_req > 0:
    s_req = Vs_per_s / Vs_req
    st.write(f"Av = {Av:.3f} in², so Vs = ({Vs_per_s:.2f})/s  (k)")
    st.write(f"**Required spacing s ≤ {s_req:.2f} in**")
    st.write("Suggested: round down to a practical spacing (e.g., 4 in).")
else:
    st.write("Concrete alone satisfies Vu (Vs_req = 0).")
