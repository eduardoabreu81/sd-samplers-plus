# 🎲 Samplers Plus for Forge Neo

<div align="center">

[![Forge Neo](https://img.shields.io/badge/Forge-Neo-blue)](https://github.com/Haoming02/sd-webui-forge-classic/tree/neo)
[![Version](https://img.shields.io/badge/Version-0.1.1-brightgreen)](https://github.com/eduardoabreu81/sd-samplers-plus)
[![License](https://img.shields.io/badge/License-AGPL--3.0-green.svg)](LICENSE)

> **Extension for [Stable Diffusion WebUI Forge - Neo](https://github.com/Haoming02/sd-webui-forge-classic/tree/neo)**

</div>

Adds **DDPM Flow** and **DPM++ 2S a** to the **Sampling method** dropdown. **DDPM Flow** is DDPM rewritten so it also works on flow models like **Anima**, where the usual formula breaks the image.

<p align="center"><img src=".github/images/ddpm-flow.jpg" alt="The same Anima seed with Euler a, with DDPM Flow and with the usual DDPM formula, which comes out with blown-out colors" width="900"></p>

<p align="center">Anime on <b>Anima Turbo</b>, 8 steps, with the Beta and Simple schedules:</p>

<p align="center"><img src=".github/images/ddpm-flow-anime.jpg" alt="Anima Turbo: the same seed with Euler, Euler a, ER SDE and DDPM Flow, on the Beta and the Simple schedule" width="900"></p>

<p align="center">Also on <b>Moss</b> and <b>Krea 2</b>, with the same seed for each sampler:</p>

<p align="center"><img src=".github/images/ddpm-flow-moss.jpg" alt="Moss: the same seed with Euler, Euler a and DDPM Flow" width="900"></p>

<p align="center"><img src=".github/images/ddpm-flow-krea2.jpg" alt="Krea 2: the same seed with Euler, Euler a and DDPM Flow" width="900"></p>

---

## 🆕 What's New

### v0.1.1 - DDPM Flow

- **DDPM - Anima is now DDPM Flow** - it works on every flow model (Anima, Moss, Krea 2, Flux, Z-Image...), not only Anima, so the name says that now
- **Images made with v0.1.0 still load** - pasting their infotext picks DDPM Flow by itself, also for the Hires sampler

### v0.1.0 - First Release

- **DDPM - Anima**, DDPM for flow models (Anima, Flux, Z-Image...) that also works on SD 1.5 and SDXL
- **DPM++ 2S a**, the original sampler for SD 1.5 and SDXL

---

## 🎯 Features

| Sampler | Model calls per step | Automatic schedule |
|---|---|---|
| **DDPM Flow** | 1 | the model's own |
| **DPM++ 2S a** | 2, so it takes about twice as long as Euler a | Karras |

- Both work in txt2img, img2img, Hires. fix, the X/Y/Z plot and the API
- Images made in reForge or A1111 with **DPM++ 2S a** load with it, instead of falling back to the first sampler on the list
- The noise comes from Forge's own seeded generator, as with Euler a, so the same seed gives the same image

### DDPM Flow

- **Flow models (Anima, Moss, Krea 2, Flux, Z-Image...):** the DDPM in ComfyUI and reForge is written for SD and SDXL. On a flow model it aims at the wrong noise level at every step, and the colors blow out. DDPM Flow takes the model type into account.
- **SD 1.5, SDXL, Illustrious, NoobAI:** DDPM Flow gives the same result as the usual DDPM. DDPM and **Euler a** are the same math there. With the same seed and schedule type they give the same image, apart from small details that come from rounding. DDPM has no eta, so it stays the same if you change **Eta for k-diffusion samplers**.

On a flow model, DDPM Flow and Euler a give different images.

### DPM++ 2S a

Forge Neo already carries this sampler but only lists its flow version, as *DPM++ 2s a RF*. This entry is the original one for SD 1.5 and SDXL. On a flow model, Forge switches to the RF version by itself.

---

## 📦 Installation

1. Open Forge Neo and go to **Extensions** → **Install from URL**
2. Paste:

```text
https://github.com/eduardoabreu81/sd-samplers-plus
```

3. Click **Install** and restart the WebUI

There are no settings. To hide one of the two, use **Settings** → **Hide Samplers**.

---

## 🤝 Other sampler extensions

Both work side by side with **[Kitchen Samplers](https://github.com/sca-285/sd-kitchen-samplers)** and **[sd_forge_neo_extra_samplers](https://github.com/Panchovix/sd_forge_neo_extra_samplers)**. Kitchen Samplers has its own **DDPM**, the usual one for SD and SDXL, and it stays on the list next to **DDPM Flow**. If another extension already lists a **DPM++ 2S a**, that one is kept.

**Not supported:** reForge. It has DPM++ 2S a built in, but not DDPM Flow.

---

## 🧪 Tests

```bash
python -m unittest discover -s tests
```

---

## 🙏 Credits

- [Denoising Diffusion Probabilistic Models](https://arxiv.org/abs/2006.11239) by Ho, Jain and Abbeel, for DDPM
- [k-diffusion](https://github.com/crowsonkb/k-diffusion) by Katherine Crowson, for DPM++ 2S a, which Forge Neo already ships
- Everyone who asked for them in [this discussion](https://github.com/Haoming02/sd-webui-forge-classic/discussions/924)

## 📄 License

[AGPL-3.0](LICENSE)

---

<div align="center">

Made with ❤️ for the Stable Diffusion community

**[Report Bug](https://github.com/eduardoabreu81/sd-samplers-plus/issues)** • **[Request Feature](https://github.com/eduardoabreu81/sd-samplers-plus/issues)** • **[☕ Ko-fi](https://ko-fi.com/eduardoabreu81)**

</div>
