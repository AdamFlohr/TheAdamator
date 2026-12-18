# U.S. violent crime rate | Hall

A single eight-second shot at 24 fps. The camera pulls back from the recent years and settles near the centerline. The original previs engine projects the room and columns. The lighting, reflection, lens diffusion and depth of field are simulated in the scene shader. Pillow adds type after the lens effects. The shot is silent for placement under narration.

## Render from the extracted directory

Use a C++17 compiler, Python 3 with Pillow, and FFmpeg with libx264. On a Mac, the default compiler is c++ from the Command Line Tools. Linux builds use OpenMP. Use a fresh output filename for each render.

```sh
python3 render.py proof.png --width 960 --still 173
python3 render.py shot.mp4 --width 3840
ffmpeg -i shot.mp4 -vf scale=1920:1080:flags=lanczos -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -movflags +faststart shot-hd.mp4
```

## Changes

Adjust the camera position, target and lens in camera() in scene.cpp. The render function controls the focus pull, highlight diffusion and dust. The years and tick marks follow the camera using projection coordinates from the C++ scene. The embedded series in rates.hpp begins with 1996 and advances one year per entry. The endpoint text and timing are set in typeset() in render.py.

## Data

Rates are estimated violent crimes known to law enforcement per 100,000 inhabitants. The FBI category includes murder and nonnegligent manslaughter, rape, robbery, and aggravated assault. This graphic uses the FBI UCR national series as transcribed by Invokely for 1996–2016 and 2021–2025, and the U.S. Commission on Civil Rights' FBI Crime Data Explorer table for 2017–2020. Releases can revise estimates and reporting methods. The FBI shifted to NIBRS-only reporting in 2021. The 2021 bar uses the available national estimate and is marked by a reporting-change note in the graphic.

- FBI national annual series, accessed through Invokely: https://invokely.ai/en/violent-crime-rate/united-states
- U.S. Commission on Civil Rights, 2024, Table 2: https://www.usccr.gov/files/2024-09/federal-efforts-in-examining-racial-and-ethnic-disparities-among-victims-of-violent-crime.pdf#page=66
- FBI UCR 2025 annual report, page 7, confirms 2024 and 2025 rates: https://cde.ucr.cjis.gov/LATEST/resources/reports/UCR_Summary_of_Reported_Crimes_in_the_Nation_2025.pdf#page=7
- FBI release on the 2021 reporting transition: https://www.fbi.gov/news/press-releases/fbi-releases-2021-crime-in-the-nation-statistics
