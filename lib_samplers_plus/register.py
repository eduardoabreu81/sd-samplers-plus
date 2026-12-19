"""Adds the samplers to Forge Neo's own list. A name that is already there is left alone."""

import logging

from . import solvers

logger = logging.getLogger("samplers-plus")

# (label, function, aliases, options)
ENTRIES = [
    # Forge Neo has this function but only lists its flow twin ("DPM++ 2s a RF"), and switches to that one by
    # itself on flow models. Same name, alias and options as reForge and A1111, so their infotext loads.
    (
        "DPM++ 2S a",
        "sample_dpmpp_2s_ancestral",
        ["k_dpmpp_2s_a"],
        {"scheduler": "karras", "uses_ensd": True, "second_order": True},
    ),
    # A name of its own: the "DDPM" of ComfyUI, reForge and other extensions only works on SD / SDXL
    ("DDPM Flow", solvers.sample_ddpm, ["ddpm_flow"], {"uses_ensd": True}),
]

# Names from earlier versions. Infotext is matched by the exact name, not by alias, so they are renamed on paste.
OLD_NAMES = {"DDPM - Anima": "DDPM Flow"}


def rename_old_names(infotext, params):
    for key in ("Sampler", "Hires sampler"):
        value = params.get(key)
        if not isinstance(value, str):
            continue
        for old, new in OLD_NAMES.items():
            if value == old or value.startswith(old + " "):  # old infotext may append the schedule type
                params[key] = new + value[len(old) :]
                break


def register():
    from modules import sd_samplers, sd_samplers_common, sd_samplers_kdiffusion

    if not hasattr(sd_samplers, "add_sampler") or not hasattr(sd_samplers_kdiffusion, "sampler_extra_params"):
        logger.warning("Samplers Plus needs Forge Neo; nothing was added")
        return []

    import k_diffusion.sampling

    added = []
    for label, func, aliases, options in ENTRIES:
        if label in {x.name for x in sd_samplers.all_samplers}:
            continue  # another extension's, or ours from before a Reload UI
        if isinstance(func, str):
            if not hasattr(k_diffusion.sampling, func):
                logger.warning("%s is not available in this version of Forge Neo", label)
                continue
            # lets Forge pass the eta and s_noise of its settings to the sampler
            sd_samplers_kdiffusion.sampler_extra_params.setdefault(func, ["eta", "s_noise"])

        def constructor(model, func=func):
            return sd_samplers_kdiffusion.KDiffusionSampler(func, model)

        sd_samplers.add_sampler(sd_samplers_common.SamplerData(label, constructor, aliases, options))
        added.append(label)

    sd_samplers.get_sampler_and_scheduler.cache_clear()  # names looked up before this point were resolved without ours
    return added
