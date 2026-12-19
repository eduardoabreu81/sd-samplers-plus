"""Registration, with stand-ins for Forge Neo's modules."""

import functools
import os
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lib_samplers_plus.register import register, rename_old_names  # noqa: E402


def sampler_data(name, constructor=None, aliases=(), options=None):
    return types.SimpleNamespace(name=name, constructor=constructor, aliases=list(aliases), options=options or {})


def webui(samplers=("Euler a",), neo=True):
    """The parts of Forge Neo that the extension touches, as a sys.modules patch."""
    sd_samplers = types.SimpleNamespace(all_samplers=[sampler_data(x) for x in samplers])
    sd_samplers.get_sampler_and_scheduler = functools.cache(lambda *a: a)
    if neo:
        sd_samplers.add_sampler = sd_samplers.all_samplers.append
    modules = types.ModuleType("modules")
    modules.sd_samplers = sd_samplers
    modules.sd_samplers_common = types.SimpleNamespace(SamplerData=sampler_data)
    modules.sd_samplers_kdiffusion = types.SimpleNamespace(
        sampler_extra_params={}, KDiffusionSampler=lambda func, model: func
    )
    k_diffusion = types.ModuleType("k_diffusion")
    k_diffusion.sampling = types.ModuleType("k_diffusion.sampling")
    k_diffusion.sampling.sample_dpmpp_2s_ancestral = object()
    return modules, mock.patch.dict(
        sys.modules, {"modules": modules, "k_diffusion": k_diffusion, "k_diffusion.sampling": k_diffusion.sampling}
    )


def names(modules):
    return [x.name for x in modules.sd_samplers.all_samplers]


class Register(unittest.TestCase):
    def test_adds_both_once(self):
        modules, patch = webui()
        with patch:
            self.assertEqual(register(), ["DPM++ 2S a", "DDPM Flow"])
            self.assertEqual(register(), [])  # Reload UI runs the script again
        self.assertEqual(names(modules), ["Euler a", "DPM++ 2S a", "DDPM Flow"])
        self.assertEqual(
            modules.sd_samplers_kdiffusion.sampler_extra_params, {"sample_dpmpp_2s_ancestral": ["eta", "s_noise"]}
        )

    def test_each_entry_builds_its_own_function(self):
        modules, patch = webui()
        with patch:
            register()
        built = {x.name: x.constructor(None) for x in modules.sd_samplers.all_samplers[1:]}
        self.assertEqual(built["DPM++ 2S a"], "sample_dpmpp_2s_ancestral")
        self.assertEqual(built["DDPM Flow"].__name__, "sample_ddpm")

    def test_lives_next_to_another_extensions_ddpm(self):
        modules, patch = webui(samplers=("Euler a", "DDPM"))
        with patch:
            self.assertEqual(register(), ["DPM++ 2S a", "DDPM Flow"])
        self.assertEqual(names(modules), ["Euler a", "DDPM", "DPM++ 2S a", "DDPM Flow"])
        self.assertIsNone(modules.sd_samplers.all_samplers[1].constructor)

    def test_leaves_another_dpmpp_2s_a_alone(self):
        modules, patch = webui(samplers=("Euler a", "DPM++ 2S a"))
        with patch:
            self.assertEqual(register(), ["DDPM Flow"])
        self.assertIsNone(modules.sd_samplers.all_samplers[1].constructor)

    def test_does_nothing_outside_forge_neo(self):
        modules, patch = webui(neo=False)
        with patch:
            self.assertEqual(register(), [])
        self.assertEqual(names(modules), ["Euler a"])


class OldNames(unittest.TestCase):
    def test_renames_the_v0_1_0_name_on_paste(self):
        params = {"Sampler": "DDPM - Anima", "Hires sampler": "DDPM - Anima Karras", "Steps": 20}
        rename_old_names("", params)
        self.assertEqual(params, {"Sampler": "DDPM Flow", "Hires sampler": "DDPM Flow Karras", "Steps": 20})

    def test_leaves_other_names_alone(self):
        params = {"Sampler": "DDPM", "Hires sampler": "Use same sampler"}
        rename_old_names("", params)
        self.assertEqual(params, {"Sampler": "DDPM", "Hires sampler": "Use same sampler"})
        rename_old_names("", {})


if __name__ == "__main__":
    unittest.main()
