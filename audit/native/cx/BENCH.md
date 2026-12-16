# CX proof benchmark

Commit `cd374beb64c0a1db50fcbab42034cbab1aa472c0` on Linux-6.18.64-x86_64-with-glibc2.41. Python 3.13.5.
One step visits one reference frame. Median of seven batches of 100 passes over 100 predecoded frames. Includes Python loop and individual binding calls. No simulated game step exists in CX-1.

|Step|Python µs|CX µs|Python steps/s|CX steps/s|
|---|---:|---:|---:|---:|
|Zone × 44|11.1464|4.3467|89,715|230,061|
|Goal|0.1830|0.1140|5,464,750|8,771,330|
|Combined|11.5746|4.6601|86,396|214,586|
