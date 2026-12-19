import sys, json, time, torch
from diffusers import StableDiffusionXLPipeline, LCMScheduler
torch.set_num_threads(4)
pipe = StableDiffusionXLPipeline.from_pretrained("segmind/SSD-1B", torch_dtype=torch.float32, use_safetensors=True)
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
pipe.load_lora_weights("latent-consistency/lcm-lora-ssd-1b")
pipe.fuse_lora()
jobs = json.load(open(sys.argv[1]))
for j in jobs:
    t = time.time()
    g = torch.Generator().manual_seed(j["seed"])
    im = pipe(prompt=j["prompt"], negative_prompt=j.get("neg"), num_inference_steps=j.get("steps", 6),
              guidance_scale=j.get("cfg", 1.5), width=j.get("w", 768), height=j.get("h", 1152), generator=g).images[0]
    im.save(j["out"]); print(j["out"], round(time.time() - t, 1), flush=True)
