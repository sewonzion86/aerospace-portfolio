# Aerospace engineering projects

[![tests](https://github.com/sewonzion86/aerospace-portfolio/actions/workflows/tests.yml/badge.svg)](https://github.com/sewonzion86/aerospace-portfolio/actions/workflows/tests.yml)

Propulsion, high-speed flow and flight dynamics. I am Sewon Zion S, a third-year aeronautical engineering student in Coimbatore, India. Each folder has a short page and the full report. All of them except the S-duct also have code with tests.

If you only open one, open the [compressor test rig](compressor-rig). It goes from the first calculation through flow and stress analysis to firmware and a test plan.

<table>
<tr>
<td width="50%" valign="top">
<a href="compressor-rig"><img src="compressor-rig/images/cad_section.jpg" alt="Section through the compressor test rig" width="100%"></a>
<h3><a href="compressor-rig">Desktop compressor test rig</a></h3>
A 72 mm mixed-flow compressor with its own instruments, for about ₹10,600. Flow analysis found that the first stator lost pressure, so I redesigned it before printing anything.<br>
<b>SolidWorks · OpenFOAM · CalculiX · Arduino · Python</b>
</td>
<td width="50%" valign="top">
<a href="mach5-inlet"><img src="mach5-inlet/images/mach_started.png" alt="Mach number in the three-ramp inlet" width="100%"></a>
<h3><a href="mach5-inlet">Three-ramp inlet at Mach 5</a></h3>
Rebuilds a published inlet from one condition and shows when it unstarts. The hand calculation and the CFD agree within 4% on the Mach number at the duct entry.<br>
<b>Gas dynamics · OpenFOAM · Python</b>
</td>
</tr>
<tr>
<td valign="top">
<a href="multirotor"><img src="multirotor/images/flight_to_a_point.gif" alt="Quadcopter flying to a point" width="100%"></a>
<h3><a href="multirotor">Quadcopter and hexacopter flight dynamics</a></h3>
Full six-degree-of-freedom model with motor mixing. A second, independent version found two errors in my Simulink model.<br>
<b>Simulink · MATLAB · Python</b>
</td>
<td valign="top">
<a href="s-duct-inlet"><img src="s-duct-inlet/images/speed.png" alt="Air speed through the S-duct" width="100%"></a>
<h3><a href="s-duct-inlet">Boundary-layer-ingesting S-duct</a></h3>
How much pressure an engine inlet loses when it swallows the slow air next to the skin. Two meshes and two turbulence models compared.<br>
<b>OpenFOAM · RANS · URANS</b>
</td>
</tr>
<tr>
<td valign="top">
<a href="propulsion-calculators"><img src="propulsion-calculators/images/blade_speed_limit.png" alt="Speed limit of tapered blades" width="100%"></a>
<h3><a href="propulsion-calculators">Propulsion and stress calculators</a></h3>
Thrust, blade stress, creep life and wall stress in one small module with twelve tests against exact solutions.<br>
<b>Python</b>
</td>
<td valign="top">
<a href="https://github.com/sewonzion86/Titan-GNC-TVC"><img src="https://raw.githubusercontent.com/sewonzion86/Titan-GNC-TVC/main/figures/landing.gif" alt="Lander touching down on Titan with one engine out" width="100%"></a>
<h3>In their own repositories</h3>
<a href="https://github.com/sewonzion86/Titan-GNC-TVC"><b>Titan lander</b></a>: guidance and thrust-vector control for a powered landing. It met all nine requirements in 200 random landings, and in 100 more with an engine failure.<br>
<a href="https://github.com/sewonzion86/Mini-Rocket-TVC-Recovery"><b>Mini rocket</b></a>: a model rocket that steers by swivelling its motor and lands under a parachute.
</td>
</tr>
</table>

## Run the code

```bash
git clone https://github.com/sewonzion86/aerospace-portfolio.git
cd aerospace-portfolio
pip install -r requirements.txt
python mach5-inlet/inlet_shocks.py
python propulsion-calculators/propulsion_tools.py
python multirotor/python/multirotor.py
```

The 26 tests run on every push. To run them yourself: `python -m pytest -q`

## How far to trust these results

These are student projects made with free or student software. Apart from the bench tests of the compressor instruments, the results are calculations and simulations, not measurements. Every report has a section on its limits, and says what was checked and what was not.

## Contact

[sewonzion86@gmail.com](mailto:sewonzion86@gmail.com) · [LinkedIn](https://www.linkedin.com/in/sewon-zion-2a2751406) · [ORCID](https://orcid.org/0009-0004-1728-158X)
