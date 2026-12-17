"""The sampling math. Only needs torch, so it can be tested without the WebUI."""

import torch
from tqdm.auto import trange


def _default_noise_sampler(x):
    # Forge replaces `torch` inside k_diffusion.sampling so that every image of a batch gets the noise of its own seed.
    # Asking k_diffusion for the noise, instead of calling torch here, keeps batches reproducible.
    from k_diffusion.sampling import default_noise_sampler

    return default_noise_sampler(x)


def _is_flow(model):
    return model.inner_model.predictor.prediction_type == "const"


@torch.no_grad()
def sample_ddpm(model, x, sigmas, extra_args=None, callback=None, disable=None, noise_sampler=None):
    """DDPM ancestral sampling (Ho et al., 2020): each step draws from q(x_next | x, x0).

    Written for x = alpha * x0 + sigma * noise, which covers both families with one formula:
    alpha = 1 for SD / SDXL (Forge keeps those latents unscaled) and alpha = 1 - sigma for flow models.

    For SD / SDXL this is the sampler ComfyUI and reForge call "ddpm". Their formula has alpha = 1 built in,
    so on a flow model it aims at the wrong noise level; this one does not.
    """
    extra_args = {} if extra_args is None else extra_args
    noise_sampler = _default_noise_sampler(x) if noise_sampler is None else noise_sampler
    s_in = x.new_ones([x.shape[0]])
    flow = _is_flow(model)

    for i in trange(len(sigmas) - 1, disable=disable):
        sigma, sigma_next = sigmas[i], sigmas[i + 1]
        denoised = model(x, sigma * s_in, **extra_args)
        if callback is not None:
            callback({"x": x, "i": i, "sigma": sigma, "sigma_hat": sigma, "denoised": denoised})

        if sigma_next == 0:
            x = denoised
            continue

        alpha = 1 - sigma if flow else torch.ones_like(sigma)
        alpha_next = 1 - sigma_next if flow else alpha

        # how much of the current noise survives the step; the rest is replaced with new noise
        if alpha_next > 0:
            keep = ((sigma_next * alpha) / (sigma * alpha_next)).clamp(max=1.0)
        else:
            keep = torch.ones_like(sigma)  # sigma = sigma_next = 1: pure noise stays as it is

        noise = (x - alpha * denoised) / sigma
        fresh = noise_sampler(sigma, sigma_next)
        x = alpha_next * denoised + sigma_next * (keep * noise + (1 - keep**2).sqrt() * fresh)

    return x
