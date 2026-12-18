# U.S. violent crime rate previs

Eight seconds at 24 fps. The camera starts at a shallow angle and settles on the chart. The C++ scene uses the shared previs rasterizer, adapted for the slate backdrop and directional lighting. The compositor places text using the scene camera and applies diffusion before adding type.

## Render

Use a C++17 compiler available as `c++`, FFmpeg, Python 3, NumPy and Pillow.

```sh
python3 render.py US-Violent-Crime-Previs.mp4
python3 render.py US-Violent-Crime-Previs-4K.mp4 --width 3840
python3 render.py check.png --width 960 --still 144
```

Change `stage()` and `camera()` in `crime.cpp` to adjust the shot. Match camera timing and coordinates in `camera_projector()` in `render.py` so labels follow the bars. The scene stores one estimated rate per calendar year from 1996 through 2025.

## Data

Rates are estimated violent crimes known to law enforcement per 100,000 inhabitants. The FBI category includes murder and nonnegligent manslaughter, rape, robbery, and aggravated assault. This graphic uses the FBI UCR national series as transcribed by Invokely for 1996–2016 and 2021–2025, and the U.S. Commission on Civil Rights' FBI Crime Data Explorer table for 2017–2020. Releases can revise estimates and reporting methods. The FBI shifted to NIBRS-only reporting in 2021. The 2021 bar uses the available national estimate and is marked by a reporting-change note in the graphic.

- FBI national annual series, accessed through Invokely: https://invokely.ai/en/violent-crime-rate/united-states
- U.S. Commission on Civil Rights, 2024, Table 2: https://www.usccr.gov/files/2024-09/federal-efforts-in-examining-racial-and-ethnic-disparities-among-victims-of-violent-crime.pdf#page=66
- FBI UCR 2025 annual report, page 7, confirms 2024 and 2025 rates: https://cde.ucr.cjis.gov/LATEST/resources/reports/UCR_Summary_of_Reported_Crimes_in_the_Nation_2025.pdf#page=7
- FBI release on the 2021 reporting transition: https://www.fbi.gov/news/press-releases/fbi-releases-2021-crime-in-the-nation-statistics
