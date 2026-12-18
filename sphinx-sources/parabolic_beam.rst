.. _parabolic-beam:

Non-diffracting Parabolic Beams
===============================

Parabolic beams (also known as Weber beams) constitute the fourth and final family of fundamental non-diffracting solutions to the three-dimensional Helmholtz equation—alongside plane waves, Bessel beams, and Mathieu beams. First predicted theoretically by Bandres *et al.* in 2004, these optical fields arise from solving the wave equation in parabolic cylindrical coordinates.

Unlike Bessel and Mathieu beams, whose transverse profiles are governed by discrete integer orders, parabolic beams are parameterized by a continuous order parameter :math:`a \in (-\infty, \infty)`. Their transverse intensity distribution forms a set of confocal parabolic fringes described by parabolic cylinder functions. Similar to Airy and Bessel beams, ideal parabolic beams carry infinite energy and are non-diffracting over infinite distances. In practice, apodizing the field with a Gaussian envelope produces a finite-energy **Parabolic-Gauss beam** that remains invariant over a well-defined propagation range :math:`z_{\max} \approx w_0 k / k_t`, and exhibits remarkable self-healing properties when partially obstructed.

Mathematical Representation
---------------------------

Any non-diffracting wave field can be synthesized as a superposition of plane waves whose wave vectors lie on a cone with transverse wavenumber :math:`k_t`. In frequency space (the angular spectrum on a ring of radius :math:`k_t`), the complex angular spectrum :math:`A_e(\varphi; a)` for an even stationary parabolic beam of continuous order :math:`a` is given by:

.. math::

   A_e(\varphi; a) = \frac{1}{2\sqrt{\pi |\sin\varphi|}} \exp\left(i a \ln\left|\tan\frac{\varphi}{2}\right|\right)

where :math:`\varphi \in [0, 2\pi)` is the azimuthal angle in the Fourier plane. By numerically integrating this angular spectrum and multiplying the resulting field by a Gaussian aperture of waist :math:`w_0`, we can inject a Parabolic-Gauss beam directly into a LightPipes field structure.

Self-healing Parabolic-Gauss Beam Propagation
---------------------------------------------

The script below generates an even Parabolic-Gauss beam (:math:`a = 2.0`) at :math:`z = 0` and propagates it over a distance of 100 cm using the FFT propagation algorithm (``Forvard``). At :math:`z = 20` cm, a circular opaque obstacle (``CircScreen``) is placed in the center of the beam. As the animation progresses, the surrounding parabolic fringes diffract inward and reconstruct the damaged intensity profile.

.. plot:: ./Examples/ParabolicBeam/parabolic_beam.py

.. code-block:: python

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
   w_obs = 0.6 * mm    # Radius of the central obstacle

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

   ani = animation.ArtistAnimation(fig, ims, interval=50, blit=False, repeat_delay=1000)
   # ani.save("parabolic_beam_self_healing.mp4", writer='ffmpeg', fps=20)
   plt.show()

Self-healing Parabolic beam.
----------------------------

In the video below we demonstrate the self-healing feature of parabolic beams. 
A 1.2 mm diameter disk is placed in the path of the main lobe at z = 20 cm. After disturbing the beam, the beam's shape recovers.

.. raw:: html

    <html>
    <head>
    <script>
    window.onload = function () {
     
      var v = document.getElementById("myVideo");
      var p = document.getElementById("pbr");
      var c = document.getElementById("currentPbr");
     
      p.addEventListener('input',function(){
        c.innerHTML = p.value;
        v.playbackRate = p.value;
      },false);
     
    };
    </script>
     
    <style>
    .holder {
       width:500px;
       height:500;
       margin: 0 auto;
       margin-bottom:14em;
    }
     
    #pbr {
       width:100%;
    }
    </style>
     
    </head>
    <body>
     
    <div class="holder">
      <video width="500" height="500" id="myVideo" controls autoplay loop muted>
        <source src="_static/parabolic_beam_self_healing.mp4" 
              type='video/mp4' />
      </video>
     
      <form>
        <input id="pbr" type="range" value="1" 
                        min="0.1" max="4" step="0.1" >
     
        <p>Playback Rate <span id="currentPbr">1</span></p>
      </form>
    </div>
     
    </body>
    </html>


References
----------

1. **Theoretical foundation:** M. A. Bandres, J. C. Gutiérrez-Vega, and S. Chávez-Cerda, *"Parabolic nondiffracting optical wave fields,"* Optics Letters **29** (1), 44–46 (2004).
2. **First experimental observation:** C. López-Mariscal, M. A. Bandres, J. C. Gutiérrez-Vega, and S. Chávez-Cerda, *"Observation of parabolic nondiffracting optical fields,"* Optics Express **13** (7), 2364–2369 (2005).
3. **Parabolic-Gauss beams (Helmholtz-Gauss family):** J. C. Gutiérrez-Vega and M. A. Bandres, *"Helmholtz–Gauss waves,"* Journal of the Optical Society of America A **22** (2), 289–298 (2005).
4. **Laser cavity generation:** Y.-H. Hsieh *et al.*, *"On-demand generation of nondiffracting Helmholtz–Gauss laser beams,"* Scientific Reports **15**, 14974 (2025).
