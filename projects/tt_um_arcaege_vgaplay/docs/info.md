<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

VGA video playback ASIC - plays video from SPI flash over VGA, using a 25MHz clock. At 320x240 resolution, 30fps, it is capable of playing Bad Apple or any other monochrome video.

![ASIC floorplan](images/gds_render_compressed.jpg)

## How to test

Connect as described in the external hardware section below. Then, prepare the flash binary:

```bash
ffmpeg -i input.mp4 \                                        
  -vf "fps=30,scale=320:240:force_original_aspect_ratio=decrease,pad=320:240:(ow-iw)/2:(oh-ih)/2:black" \
  -pix_fmt monob -sws_dither ed -f rawvideo - | python3 encode.py > output.bin
```

`encode.py` is at the repository's root. Alternatively, there is a test binary (Bad Apple) under `test/video.bin`. Flash it with something like IMSProg and connect it as listed below, it should play the video over VGA.

## External hardware

### VGA connector

| VGA   | ASIC        |
|-------|-------------|
| vsync | `uo_out[4]` |
| hsync | `uo_out[3]` |
| blue  | `uo_out[2]` |
| green | `uo_out[1]` |
| red   | `uo_out[0]` |

### QSPI flash

Pretty much any JEDEC standard QSPI NOR flash should work here. The ASIC uses 4-byte addressing mode though, and this is usually only supported by 256Mb+ flash ICs. The one I used to test on the FPGA is the [BY25FQ256ESSIG](https://www.lcsc.com/product-detail/C46638715.html).

| Flash | ASIC         |
|-------|--------------|
| SCK   | `uo_out[6]`  |
| CS    | `uo_out[5]`  |
| IO0   | `uio_out[0]` |
| IO1   | `uio_out[1]` |
| IO2   | `uio_out[2]` |
| IO3   | `uio_out[3]` |
