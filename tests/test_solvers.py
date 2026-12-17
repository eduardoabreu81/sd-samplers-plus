"""The math, checked against the reference formulas and against a toy dataset whose perfect denoiser is known."""

import os
import sys
import types
import unittest

import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lib_samplers_plus.solvers import sample_ddpm  # noqa: E402

MEAN, STD = 0.7, 0.5


class ToyModel:
    """Perfect denoiser for data drawn from N(MEAN, STD), with Forge's `inner_model.predictor`."""

    def __init__(self, prediction_type):
        predictor = types.SimpleNamespace(prediction_type=prediction_type)
        self.inner_model = types.SimpleNamespace(predictor=predictor)
        self.flow = prediction_type == "const"

    def __call__(self, x, sigma):
        sigma = sigma.view(-1, *[1] * (x.ndim - 1))
        alpha = 1 - sigma if self.flow else torch.ones_like(sigma)
        return MEAN + alpha * STD**2 * (x - alpha * MEAN) / (alpha**2 * STD**2 + sigma**2)


def karras(n, low, high, rho=7.0):
    ramp = torch.linspace(0, 1, n, dtype=torch.float64)
    sigmas = (high ** (1 / rho) + ramp * (low ** (1 / rho) - high ** (1 / rho))) ** rho
    return torch.cat([sigmas, sigmas.new_zeros([1])])


def noises(n, shape, seed=1):
    gen = torch.Generator().manual_seed(seed)
    fixed = iter([torch.randn(shape, dtype=torch.float64, generator=gen) for _ in range(n)])
    return lambda sigma, sigma_next: next(fixed)


def comfy_ddpm(model, x, sigmas, noise_sampler):
    """ComfyUI's sample_ddpm (GPL-3.0), kept here only as the reference."""
    s_in = x.new_ones([x.shape[0]])
    for i in range(len(sigmas) - 1):
        sigma, sigma_prev = sigmas[i], sigmas[i + 1]
        eps = (x - model(x, sigma * s_in)) / sigma
        x = x / torch.sqrt(1.0 + sigma**2.0)
        alpha_cumprod = 1 / ((sigma * sigma) + 1)
        alpha_cumprod_prev = 1 / ((sigma_prev * sigma_prev) + 1)
        alpha = alpha_cumprod / alpha_cumprod_prev
        x = (1.0 / alpha).sqrt() * (x - (1 - alpha) * eps / (1 - alpha_cumprod).sqrt())
        if sigma_prev > 0:
            x = x + ((1 - alpha) * (1.0 - alpha_cumprod_prev) / (1.0 - alpha_cumprod)).sqrt() * noise_sampler(
                sigma, sigma_prev
            )
            x = x * torch.sqrt(1.0 + sigma_prev**2.0)
    return x


class DDPM(unittest.TestCase):
    def test_sdxl_matches_comfyui(self):
        sigmas = karras(20, 0.0292, 14.6146)
        shape = (2, 4, 8, 8)
        x = noises(1, shape, seed=2)(0, 0) * sigmas[0]
        for kind in ("epsilon", "v_prediction"):
            model = ToyModel(kind)
            ours = sample_ddpm(model, x, sigmas, disable=True, noise_sampler=noises(20, shape))
            torch.testing.assert_close(ours, comfy_ddpm(model, x, sigmas, noises(20, shape)), rtol=0, atol=1e-10)

    def test_flow_lands_on_the_data(self):
        steps, shape = 200, (20000, 1)
        sigmas = torch.linspace(1, 0, steps + 1, dtype=torch.float64)
        x = noises(1, shape, seed=2)(0, 0)
        model = ToyModel("const")
        ours = sample_ddpm(model, x, sigmas, disable=True, noise_sampler=noises(steps, shape))
        self.assertAlmostEqual(ours.mean().item(), MEAN, delta=0.02)
        self.assertAlmostEqual(ours.std().item(), STD, delta=0.02)
        # why the flow version exists: the original formula misses
        theirs = comfy_ddpm(model, x, sigmas, noises(steps, shape))
        self.assertGreater(abs(theirs.mean().item() - MEAN), 0.1)

    def test_edges(self):
        model = ToyModel("const")
        x = noises(1, (1, 4, 1, 8, 8))(0, 0)  # 5D latents, as Anima and the video models use
        for sigmas in ([1.0, 0.0], [1.0, 1.0, 0.5, 0.5, 0.0], [0.4, 0.2, 0.1]):
            seen = []
            sigmas = torch.tensor(sigmas, dtype=torch.float64)
            out = sample_ddpm(model, x, sigmas, callback=seen.append, disable=True, noise_sampler=noises(9, x.shape))
            self.assertTrue(torch.isfinite(out).all())
            self.assertEqual(out.shape, x.shape)
            self.assertEqual([d["i"] for d in seen], list(range(len(sigmas) - 1)))


if __name__ == "__main__":
    unittest.main()
