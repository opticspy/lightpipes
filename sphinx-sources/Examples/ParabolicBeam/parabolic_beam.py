"""
Non-diffracting and self-healing Parabolic-Gauss beam.
An even parabolic beam is synthesized via its angular spectrum, apodized with a 
Gaussian envelope, and propagated over 100 cm. An opaque disk is placed at 
z = 20 cm to demonstrate self-healing.
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from LightPipes import *

# Simulation parameters
wavelength = 632.8 * nm
size = 12 * mm
N = 512

# Parabolic-Gauss beam parameters
kt = 15000.0        # Transverse wavenumber [1/m] (controls fringe spacing)
a = 2.0             # Continuous order parameter (controls asymmetry/shape)
w0 = 3.0 * mm       # Gaussian apodization waist
w_obs = 0.1 * mm    # Radius of the central obstacle

# Create 2D coordinate grid
x = np.linspace(-size/2, size/2, N)
X, Y = np.meshgrid(x, x)
R2 = X**2 + Y**2

# Synthesize the even parabolic field via the angular spectrum integral
E_parabolic = np.zeros((N, N), dtype=complex)
n_waves = 300       # Number of plane waves used for numerical integration
eps = 1e-4          # Small offset to avoid singularity at sin(phi) = 0

for phi in np.linspace(eps, np.pi - eps, n_waves // 2):
    amp = 1.0 / np.sqrt(np.abs(np.sin(phi)))
    phase = a * np.log(np.abs(np.tan(phi / 2.0)))
    spectrum = amp * np.exp(1j * phase)
    
    kx = kt * np.cos(phi)
    ky = kt * np.sin(phi)
    # Sum contributions from +phi and -phi (symmetry of even mode)
    E_parabolic += spectrum * np.exp(1j * (kx * X + ky * Y))
    E_parabolic += spectrum * np.exp(1j * (kx * X - ky * Y))

# Normalize and apply Gaussian envelope (Parabolic-Gauss beam)
E_parabolic /= np.max(np.abs(E_parabolic))
E_parabolic *= np.exp(-R2 / (w0**2))

# Initialize LightPipes field and inject the complex amplitude
F = Begin(size, wavelength, N)
F.field = E_parabolic

# Propagation and animation setup
z = 0 * cm
dz = 1 * cm
n_steps = 100

fig, ax = plt.subplots(figsize=(6, 6))
ax.axis('off')
ims = []
vmax = np.max(Intensity(0, F)) * 0.85

for i in range(n_steps + 1):
    if i == 20:  # Place an opaque obstacle at z = 20 cm
        F = CircScreen(w_obs, 0, 0, F)
        
    I = Intensity(0, F)
    im = ax.imshow(I, animated=True, cmap='inferno', vmin=0, vmax=vmax)
    s = r'$z = {:4.0f}$ cm'.format(z / cm)
    t = ax.annotate(s, (30, 40), color='w', fontsize=12, fontweight='bold')
    ims.append([im, t])
    
    F = Forvard(dz, F)
    z += dz

# ani = animation.ArtistAnimation(fig, ims, interval=50, blit=True, repeat_delay=1000)
ani = animation.ArtistAnimation(fig, ims, interval=50, blit=False, repeat_delay=1000)
ani.save("parabolic_beam_self_healing.mp4", writer='ffmpeg', fps=20)
plt.show()
