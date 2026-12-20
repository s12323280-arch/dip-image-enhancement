# Experiment log

> Some scripts were run more than once (re-runs after code changes, and a final full run_all.py at 16:06-16:13). All entries are kept. Every run of exp4_processing_order.py, including the final re-run after exp5, froze the same pipeline (gamma_auto target 0.45, then auto denoise) with identical dev scores, so the held-out results of exp5 did not influence the pipeline choice.

Appended automatically by every analysis/experiment script (timestamp, script, parameters, key results).

## 2026-11-30 15:46 - run_analysis.py

**Parameters:** `{"reference": "camera", "page_threshold": "page < gauss31(page) - 10"}`

**Results:**

- camera sp05 impulse trace: {'pixel': (21, 113), 'value': 255, 'clean_value': 201, '3x3_sorted': [199, 200, 200, 200, 200, 201, 201, 201, 255], 'median3': 200.0, 'mean3': 206.33333333333334}
- page components: 4-adj=273, 8-adj=249; isolated impulses N4=0.799 N8=0.646
- scratch vs OpenCV max|diff|: Histogram equalisation/-=0.00e+00, Convolution 5x5 Gaussian/zero=0.00e+00, Convolution 5x5 Gaussian/replicate=0.00e+00, Convolution 5x5 Gaussian/reflect=0.00e+00, Convolution 5x5 Gaussian/symmetric=0.00e+00, Separable Gaussian 5x5/reflect=1.14e-13, Median 3x3/replicate=0.00e+00, Naive 4-loop conv (64x64 crop)/reflect=0.00e+00
- high-frequency energy fraction (D>64): {'clean': 0.0071786657953468455, 'gauss20': 0.022617657213336376, 'sp05': 0.051281663947568334, 'blur2': 0.0006363704970050742}

## 2026-11-30 15:47 - exp1_intensity_vs_he.py

**Parameters:** `{"images": ["astronaut", "camera", "cell", "chelsea", "coffee", "grass", "gravel", "moon", "motorcycle_left", "page", "text"], "methods": ["input (no processing)", "gamma 0.6", "gamma 0.8", "gamma 1.5", "auto-gamma", "stretch min-max", "stretch 1-99%", "HE (scratch)", "homomorphic D0=10"]}`

**Results:**

- lowcon  input (no processing)  PSNR 18.36  SSIM 0.7281  worse-than-input 0/11
- lowcon  gamma 0.6              PSNR 13.41  SSIM 0.6491  worse-than-input 11/11
- lowcon  gamma 0.8              PSNR 16.53  SSIM 0.7000  worse-than-input 11/11
- lowcon  gamma 1.5              PSNR 14.60  SSIM 0.7055  worse-than-input 8/11
- lowcon  auto-gamma             PSNR 17.19  SSIM 0.7097  worse-than-input 11/11
- lowcon  stretch min-max        PSNR 38.47  SSIM 0.9830  worse-than-input 0/11
- lowcon  stretch 1-99%          PSNR 23.01  SSIM 0.9107  worse-than-input 2/11
- lowcon  HE (scratch)           PSNR 16.25  SSIM 0.6896  worse-than-input 4/11
- lowcon  homomorphic D0=10      PSNR 18.50  SSIM 0.8659  worse-than-input 3/11
- illum   input (no processing)  PSNR 16.61  SSIM 0.9084  worse-than-input 0/11
- illum   gamma 0.6              PSNR 18.93  SSIM 0.9152  worse-than-input 4/11
- illum   gamma 0.8              PSNR 19.68  SSIM 0.9414  worse-than-input 1/11
- illum   gamma 1.5              PSNR 11.73  SSIM 0.6844  worse-than-input 11/11
- illum   auto-gamma             PSNR 18.61  SSIM 0.9090  worse-than-input 4/11
- illum   stretch min-max        PSNR 17.29  SSIM 0.9283  worse-than-input 1/11
- illum   stretch 1-99%          PSNR 15.95  SSIM 0.8909  worse-than-input 5/11
- illum   HE (scratch)           PSNR 13.78  SSIM 0.7892  worse-than-input 10/11
- illum   homomorphic D0=10      PSNR 15.14  SSIM 0.8253  worse-than-input 8/11
- best by SSIM: lowcon: stretch min-max
- best by SSIM: illum: gamma 0.8
- worsening: a) noise amplification (camera sky patch) clean std=1.26 PSNR=inf SSIM=1.000
- worsening: a) noise amplification (camera sky patch) lowcon+noise s=5 std=4.90 PSNR=13.89 SSIM=0.546
- worsening: a) noise amplification (camera sky patch) HE(lowcon+noise) std=22.54 PSNR=19.94 SSIM=0.337
- worsening: a) noise amplification (camera sky patch) stretch1-99(lowcon+noise) std=15.62 PSNR=22.31 SSIM=0.417
- worsening: b) HE on clean image astronaut std=nan PSNR=26.39 SSIM=0.965
- worsening: b) HE on clean image camera std=nan PSNR=22.03 SSIM=0.861
- worsening: b) HE on clean image cell std=nan PSNR=8.95 SSIM=0.287
- worsening: b) HE on clean image chelsea std=nan PSNR=15.20 SSIM=0.680
- worsening: b) HE on clean image coffee std=nan PSNR=18.07 SSIM=0.911
- worsening: b) HE on clean image grass std=nan PSNR=16.55 SSIM=0.780
- worsening: b) HE on clean image gravel std=nan PSNR=16.69 SSIM=0.760
- worsening: b) HE on clean image moon std=nan PSNR=11.33 SSIM=0.263
- worsening: b) HE on clean image motorcycle_left std=nan PSNR=19.68 SSIM=0.941
- worsening: b) HE on clean image page std=nan PSNR=14.21 SSIM=0.830
- worsening: b) HE on clean image text std=nan PSNR=13.17 SSIM=0.445

## 2026-11-30 15:48 - exp2_noise_filters.py

**Parameters:** `{"images": ["astronaut", "camera", "cell", "chelsea", "coffee", "grass", "gravel", "moon", "motorcycle_left", "page", "text"], "kernel_sizes": [3, 5, 7, 9, 11], "noises": ["gauss20", "sp05"]}`

**Results:**

- gauss20 none     k= 0  PSNR 22.26  SSIM 0.4232  EPI 0.6742
- gauss20 mean     k= 3  PSNR 27.43  SSIM 0.7104  EPI 0.7574
- gauss20 mean     k= 5  PSNR 26.51  SSIM 0.7009  EPI 0.6269
- gauss20 mean     k= 7  PSNR 25.66  SSIM 0.6532  EPI 0.5147
- gauss20 mean     k= 9  PSNR 24.94  SSIM 0.6130  EPI 0.4346
- gauss20 mean     k=11  PSNR 24.30  SSIM 0.5837  EPI 0.3781
- gauss20 median   k= 3  PSNR 26.75  SSIM 0.6586  EPI 0.7285
- gauss20 median   k= 5  PSNR 26.45  SSIM 0.6878  EPI 0.6805
- gauss20 median   k= 7  PSNR 25.76  SSIM 0.6619  EPI 0.6117
- gauss20 median   k= 9  PSNR 25.12  SSIM 0.6315  EPI 0.5458
- gauss20 median   k=11  PSNR 24.55  SSIM 0.6063  EPI 0.4986
- gauss20 gaussian k= 3  PSNR 27.83  SSIM 0.7066  EPI 0.7641
- gauss20 gaussian k= 5  PSNR 27.81  SSIM 0.7550  EPI 0.7643
- gauss20 gaussian k= 7  PSNR 27.34  SSIM 0.7521  EPI 0.7349
- gauss20 gaussian k= 9  PSNR 26.86  SSIM 0.7328  EPI 0.6940
- gauss20 gaussian k=11  PSNR 26.41  SSIM 0.7092  EPI 0.6508
- sp05    none     k= 0  PSNR 18.35  SSIM 0.3982  EPI 0.4778
- sp05    mean     k= 3  PSNR 25.16  SSIM 0.6156  EPI 0.6268
- sp05    mean     k= 5  PSNR 25.25  SSIM 0.6406  EPI 0.5506
- sp05    mean     k= 7  PSNR 24.73  SSIM 0.6220  EPI 0.4677
- sp05    mean     k= 9  PSNR 24.20  SSIM 0.5958  EPI 0.4037
- sp05    mean     k=11  PSNR 23.71  SSIM 0.5736  EPI 0.3562
- sp05    median   k= 3  PSNR 32.76  SSIM 0.9044  EPI 0.9278
- sp05    median   k= 5  PSNR 29.25  SSIM 0.7943  EPI 0.8138
- sp05    median   k= 7  PSNR 27.30  SSIM 0.7194  EPI 0.7094
- sp05    median   k= 9  PSNR 25.97  SSIM 0.6689  EPI 0.6202
- sp05    median   k=11  PSNR 25.04  SSIM 0.6342  EPI 0.5556
- sp05    gaussian k= 3  PSNR 25.00  SSIM 0.6149  EPI 0.6069
- sp05    gaussian k= 5  PSNR 25.89  SSIM 0.6715  EPI 0.6490
- sp05    gaussian k= 7  PSNR 25.90  SSIM 0.6905  EPI 0.6505
- sp05    gaussian k= 9  PSNR 25.67  SSIM 0.6901  EPI 0.6335
- sp05    gaussian k=11  PSNR 25.38  SSIM 0.6798  EPI 0.6076
- gauss20: best PSNR = gaussian k=3 (27.8344)
- gauss20: best SSIM = gaussian k=5 (0.7550)
- gauss20: best EPI = gaussian k=5 (0.7643)
- sp05: best PSNR = median k=3 (32.7564)
- sp05: best SSIM = median k=3 (0.9044)
- sp05: best EPI = median k=3 (0.9278)

## 2026-11-30 15:50 - exp3_spatial_vs_frequency.py

**Parameters:** `{"images": ["astronaut", "camera", "cell", "chelsea", "coffee", "grass", "gravel", "moon", "motorcycle_left", "page", "text"], "sigmas": [0.5, 1, 1.5, 2, 3, 4], "D0": [10, 20, 30, 40, 60, 80, 120], "padding": "2x"}`

**Results:**

- spatial   gaussian    sigma=0.5  PSNR 25.71 SSIM 0.5617 EPI 0.7237
- spatial   gaussian    sigma=1    PSNR 27.90 SSIM 0.7522 EPI 0.7702
- spatial   gaussian    sigma=1.5  PSNR 27.14 SSIM 0.7459 EPI 0.7221
- spatial   gaussian    sigma=2    PSNR 26.39 SSIM 0.7085 EPI 0.6506
- spatial   gaussian    sigma=3    PSNR 25.14 SSIM 0.6407 EPI 0.5243
- spatial   gaussian    sigma=4    PSNR 24.16 SSIM 0.5976 EPI 0.4334
- frequency ideal       D0=10      PSNR 19.77 SSIM 0.4863 EPI 0.0714
- frequency ideal       D0=20      PSNR 22.03 SSIM 0.5389 EPI 0.2336
- frequency ideal       D0=30      PSNR 23.42 SSIM 0.5889 EPI 0.3369
- frequency ideal       D0=40      PSNR 24.44 SSIM 0.6305 EPI 0.4267
- frequency ideal       D0=60      PSNR 25.61 SSIM 0.6722 EPI 0.5626
- frequency ideal       D0=80      PSNR 26.09 SSIM 0.6720 EPI 0.6387
- frequency ideal       D0=120     PSNR 26.01 SSIM 0.6177 EPI 0.6940
- frequency butterworth D0=10      PSNR 20.34 SSIM 0.5233 EPI 0.1426
- frequency butterworth D0=20      PSNR 22.72 SSIM 0.5963 EPI 0.3192
- frequency butterworth D0=30      PSNR 24.26 SSIM 0.6589 EPI 0.4484
- frequency butterworth D0=40      PSNR 25.36 SSIM 0.7036 EPI 0.5481
- frequency butterworth D0=60      PSNR 26.67 SSIM 0.7435 EPI 0.6729
- frequency butterworth D0=80      PSNR 27.26 SSIM 0.7381 EPI 0.7289
- frequency butterworth D0=120     PSNR 27.20 SSIM 0.6748 EPI 0.7481
- frequency gaussian    D0=10      PSNR 20.76 SSIM 0.5368 EPI 0.1866
- frequency gaussian    D0=20      PSNR 23.22 SSIM 0.6221 EPI 0.3792
- frequency gaussian    D0=30      PSNR 24.79 SSIM 0.6866 EPI 0.5209
- frequency gaussian    D0=40      PSNR 25.85 SSIM 0.7259 EPI 0.6200
- frequency gaussian    D0=60      PSNR 27.04 SSIM 0.7465 EPI 0.7222
- frequency gaussian    D0=80      PSNR 27.44 SSIM 0.7243 EPI 0.7522
- frequency gaussian    D0=120     PSNR 26.99 SSIM 0.6459 EPI 0.7447
- equivalence spatial sigma=2 vs GLPF D0=40.7: mean |diff| (interior) = 0.0000 grey levels
- wrap-around: mean |nopad - pad| on top 8 rows = 40.17
- runtime {'sigma': 1, 'kernel': 7, 'spatial_scratch_2D_ms': 24.479623000047468, 'spatial_scratch_separable_ms': 7.626178000009531, 'spatial_opencv_ms': 1.1223449999988588, 'freq_fft_padded_ms': 79.37692699999843, 'freq_fft_unpadded_ms': 15.402590000007876}
- runtime {'sigma': 2, 'kernel': 13, 'spatial_scratch_2D_ms': 71.31922899998244, 'spatial_scratch_separable_ms': 11.739473000034195, 'spatial_opencv_ms': 0.9896230000094874, 'freq_fft_padded_ms': 79.6792789999472, 'freq_fft_unpadded_ms': 16.099119000045903}
- runtime {'sigma': 4, 'kernel': 25, 'spatial_scratch_2D_ms': 268.0503819999558, 'spatial_scratch_separable_ms': 21.035863999941284, 'spatial_opencv_ms': 1.8600119999518938, 'freq_fft_padded_ms': 80.61806000000615, 'freq_fft_unpadded_ms': 16.023243000063303}
- runtime {'sigma': 8, 'kernel': 49, 'spatial_scratch_2D_ms': 978.7199009999767, 'spatial_scratch_separable_ms': 38.32083600002534, 'spatial_opencv_ms': 4.651265000006788, 'freq_fft_padded_ms': 78.94251300001542, 'freq_fft_unpadded_ms': 15.585399999963556}
- ringing {'filter': 'ideal', 'D0': 20, 'overshoot_pct': 9.71494421697085, 'undershoot_min': -5.290802830080079}
- ringing {'filter': 'butterworth', 'D0': 20, 'overshoot_pct': 3.355371271826215, 'undershoot_min': -0.012388860209806667}
- ringing {'filter': 'gaussian', 'D0': 20, 'overshoot_pct': 5.472600150824292e-10, 'undershoot_min': -1.0475442080713728e-09}
- ringing {'filter': 'ideal', 'D0': 10, 'overshoot_pct': 5.0435695803324165, 'undershoot_min': -13.178351030836268}
- ringing {'filter': 'ideal', 'D0': 40, 'overshoot_pct': 9.14440915284277, 'undershoot_min': -2.9340264811184715}
- ringing {'filter': 'ideal', 'D0': 80, 'overshoot_pct': 10.87966044703498, 'undershoot_min': -1.6468568855912527}
- HFE {'k2': 0.5, 'PSNR_blurred': 27.547791140027176, 'PSNR_hfe': 27.467049643962188, 'SSIM_blurred': 0.7387131905214092, 'SSIM_hfe': 0.7686761676231054}
- HFE {'k2': 1.0, 'PSNR_blurred': 27.547791140027176, 'PSNR_hfe': 26.485739824723428, 'SSIM_blurred': 0.7387131905214092, 'SSIM_hfe': 0.7886499983907126}
- HFE {'k2': 2.0, 'PSNR_blurred': 27.547791140027176, 'PSNR_hfe': 24.32459469247907, 'SSIM_blurred': 0.7387131905214092, 'SSIM_hfe': 0.8047535149883916}

## 2026-11-30 15:51 - exp4_processing_order.py

**Parameters:** `{"images": ["astronaut", "camera", "cell", "chelsea", "coffee", "grass", "gravel", "moon", "motorcycle_left", "page", "text"], "degradation": "lowlight", "orders": ["D-E", "E-D", "D-I-E", "I-D-E", "E-I-D"]}`

**Results:**

- input (degraded) PSNR 8.93 SSIM 0.3024 EPI 0.6850 0 ms
- D-E              PSNR 19.24 SSIM 0.6979 EPI 0.7168 13 ms
- E-D              PSNR 19.53 SSIM 0.7152 EPI 0.7357 18 ms
- D-I-E            PSNR 16.99 SSIM 0.5584 EPI 0.6796 97 ms
- I-D-E            PSNR 17.44 SSIM 0.6113 EPI 0.6849 93 ms
- E-I-D            PSNR 14.35 SSIM 0.6008 EPI 0.5640 95 ms
- best order: E-D
- grid top-5: auto/none/agamma.45 PSNR 19.53 SSIM 0.7152
- grid top-5: auto/none/agamma.50 PSNR 20.48 SSIM 0.7136
- grid top-5: gauss5/none/agamma.50 PSNR 20.48 SSIM 0.7033
- grid top-5: gauss5/none/agamma.45 PSNR 19.45 SSIM 0.7026
- grid top-5: gauss5/none/agamma+stretch PSNR 15.98 SSIM 0.6792
- FROZEN: [{"op": "enhance", "method": "gamma_auto", "target": 0.45}, {"op": "denoise", "method": "auto"}]
- dev robustness {'degradation': 'lowlight', 'PSNR_in': 8.927654618806784, 'PSNR_out': 19.529375821513042, 'SSIM_in': 0.30241108856360194, 'SSIM_out': 0.7152331770226934}
- dev robustness {'degradation': 'illum', 'PSNR_in': 16.612453431395434, 'PSNR_out': 18.281090763108065, 'SSIM_in': 0.9083976178760665, 'SSIM_out': 0.8607469546162999}
- dev robustness {'degradation': 'gauss20', 'PSNR_in': 22.25712113912223, 'PSNR_out': 23.712189083317742, 'SSIM_in': 0.4231901155241685, 'SSIM_out': 0.7185826096504757}
- dev robustness {'degradation': 'sp05', 'PSNR_in': 18.34819913665973, 'PSNR_out': 25.51337135203644, 'SSIM_in': 0.3981823656529619, 'SSIM_out': 0.8619516529894384}
- dev robustness {'degradation': 'lowcon', 'PSNR_in': 18.36193476950588, 'PSNR_out': 17.65817481244449, 'SSIM_in': 0.7281465288579265, 'SSIM_out': 0.707151423737941}
- dev robustness {'degradation': 'blur2', 'PSNR_in': 27.547791140027176, 'PSNR_out': 22.942274824076595, 'SSIM_in': 0.7387131905214092, 'SSIM_out': 0.71902869296553}

## 2026-11-30 15:56 - exp4_processing_order.py

**Parameters:** `{"images": ["astronaut", "camera", "cell", "chelsea", "coffee", "grass", "gravel", "moon", "motorcycle_left", "page", "text"], "degradation": "lowlight", "orders": ["D-E", "E-D", "D-I-E", "I-D-E", "E-I-D"]}`

**Results:**

- input (degraded) PSNR 8.93 SSIM 0.3024 EPI 0.6850 0 ms
- D-E              PSNR 19.24 SSIM 0.6979 EPI 0.7168 16 ms
- E-D              PSNR 19.53 SSIM 0.7152 EPI 0.7357 15 ms
- D-I-E            PSNR 16.99 SSIM 0.5584 EPI 0.6796 112 ms
- I-D-E            PSNR 17.44 SSIM 0.6113 EPI 0.6849 102 ms
- E-I-D            PSNR 14.35 SSIM 0.6008 EPI 0.5640 111 ms
- best order: E-D
- grid top-5: auto/none/agamma.45 PSNR 19.53 SSIM 0.7152
- grid top-5: auto/none/agamma.50 PSNR 20.48 SSIM 0.7136
- grid top-5: gauss5/none/agamma.50 PSNR 20.48 SSIM 0.7033
- grid top-5: gauss5/none/agamma.45 PSNR 19.45 SSIM 0.7026
- grid top-5: auto/homo5(mild)@pos0/agamma.50 PSNR 18.85 SSIM 0.6924
- FROZEN: [{"op": "enhance", "method": "gamma_auto", "target": 0.45}, {"op": "denoise", "method": "auto"}]
- dev robustness {'degradation': 'lowlight', 'PSNR_in': 8.927654618806784, 'PSNR_out': 19.529375821513042, 'SSIM_in': 0.30241108856360194, 'SSIM_out': 0.7152331770226934}
- dev robustness {'degradation': 'illum', 'PSNR_in': 16.612453431395434, 'PSNR_out': 18.281090763108065, 'SSIM_in': 0.9083976178760665, 'SSIM_out': 0.8607469546162999}
- dev robustness {'degradation': 'gauss20', 'PSNR_in': 22.25712113912223, 'PSNR_out': 23.712189083317742, 'SSIM_in': 0.4231901155241685, 'SSIM_out': 0.7185826096504757}
- dev robustness {'degradation': 'sp05', 'PSNR_in': 18.34819913665973, 'PSNR_out': 25.51337135203644, 'SSIM_in': 0.3981823656529619, 'SSIM_out': 0.8619516529894384}
- dev robustness {'degradation': 'lowcon', 'PSNR_in': 18.36193476950588, 'PSNR_out': 17.65817481244449, 'SSIM_in': 0.7281465288579265, 'SSIM_out': 0.707151423737941}
- dev robustness {'degradation': 'blur2', 'PSNR_in': 27.547791140027176, 'PSNR_out': 22.942274824076595, 'SSIM_in': 0.7387131905214092, 'SSIM_out': 0.71902869296553}

## 2026-11-30 15:56 - exp5_final_evaluation.py

**Parameters:** `{"config": [{"op": "enhance", "method": "gamma_auto", "target": 0.45}, {"op": "denoise", "method": "auto"}], "test_clean": ["brick", "coins", "hubble_deep_field", "ihc", "retina", "rocket"], "test_real": ["LIME_10", "LIME_2", "LIME_3", "LIME_9"]}`

**Results:**

- lowlight PSNR 11.73->19.63  SSIM 0.2933->0.6280  improved 6/6  15.4 ms
- illum    PSNR 20.47->16.37  SSIM 0.9063->0.7596  improved 1/6  8.8 ms
- gauss20  PSNR 22.54->18.91  SSIM 0.3585->0.5758  improved 5/6  23.7 ms
- sp05     PSNR 17.95->20.36  SSIM 0.3451->0.7691  improved 5/6  32.4 ms
- lowcon   PSNR 16.20->14.76  SSIM 0.6647->0.6401  improved 1/6  6.8 ms
- blur2    PSNR 28.12->17.89  SSIM 0.7857->0.6462  improved 0/6  7.1 ms
- real LIME_10: mean 18.3->103.3, noise 1.35->0.55, 24 ms
- real LIME_2: mean 38.3->102.8, noise 1.09->2.04, 20 ms
- real LIME_3: mean 44.3->110.5, noise 1.39->1.95, 18 ms
- real LIME_9: mean 27.8->84.0, noise 0.51->1.18, 23 ms
- worst cases: [('hubble_deep_field', 'illum'), ('hubble_deep_field', 'blur2')]

## 2026-11-30 15:57 - exp5_final_evaluation.py

**Parameters:** `{"config": [{"op": "enhance", "method": "gamma_auto", "target": 0.45}, {"op": "denoise", "method": "auto"}], "test_clean": ["brick", "coins", "hubble_deep_field", "ihc", "retina", "rocket"], "test_real": ["LIME_10", "LIME_2", "LIME_3", "LIME_9"]}`

**Results:**

- lowlight PSNR 11.73->19.63  SSIM 0.2933->0.6280  improved 6/6  15.4 ms
- illum    PSNR 20.47->16.37  SSIM 0.9063->0.7596  improved 1/6  8.4 ms
- gauss20  PSNR 22.54->18.91  SSIM 0.3585->0.5758  improved 5/6  22.2 ms
- sp05     PSNR 17.95->20.36  SSIM 0.3451->0.7691  improved 5/6  27.9 ms
- lowcon   PSNR 16.20->14.76  SSIM 0.6647->0.6401  improved 1/6  7.3 ms
- blur2    PSNR 28.12->17.89  SSIM 0.7857->0.6462  improved 0/6  7.8 ms
- real LIME_10: mean 18.3->103.3, noise 1.35->0.55, 29 ms
- real LIME_2: mean 38.3->102.8, noise 1.09->2.04, 21 ms
- real LIME_3: mean 44.3->110.5, noise 1.39->1.95, 18 ms
- real LIME_9: mean 27.8->84.0, noise 0.51->1.18, 23 ms
- worst cases: [('hubble_deep_field', 'illum'), ('hubble_deep_field', 'blur2')]

## 2026-11-30 15:58 - exp5_final_evaluation.py

**Parameters:** `{"config": [{"op": "enhance", "method": "gamma_auto", "target": 0.45}, {"op": "denoise", "method": "auto"}], "test_clean": ["brick", "coins", "hubble_deep_field", "ihc", "retina", "rocket"], "test_real": ["LIME_10", "LIME_2", "LIME_3", "LIME_9"]}`

**Results:**

- lowlight PSNR 11.73->19.63  SSIM 0.2933->0.6280  improved 6/6  15.3 ms
- illum    PSNR 20.47->16.37  SSIM 0.9063->0.7596  improved 1/6  12.6 ms
- gauss20  PSNR 22.54->18.91  SSIM 0.3585->0.5758  improved 5/6  20.8 ms
- sp05     PSNR 17.95->20.36  SSIM 0.3451->0.7691  improved 5/6  26.8 ms
- lowcon   PSNR 16.20->14.76  SSIM 0.6647->0.6401  improved 1/6  7.0 ms
- blur2    PSNR 28.12->17.89  SSIM 0.7857->0.6462  improved 0/6  6.8 ms
- real LIME_10: mean 18.3->103.3, noise 1.35->0.55, 23 ms
- real LIME_2: mean 38.3->102.8, noise 1.09->2.04, 20 ms
- real LIME_3: mean 44.3->110.5, noise 1.39->1.95, 19 ms
- real LIME_9: mean 27.8->84.0, noise 0.51->1.18, 23 ms
- worst cases: [('hubble_deep_field', 'illum'), ('hubble_deep_field', 'blur2')]

## 2026-11-30 16:06 - run_analysis.py

**Parameters:** `{"reference": "camera", "page_threshold": "page < gauss31(page) - 10"}`

**Results:**

- camera sp05 impulse trace: {'pixel': (21, 113), 'value': 255, 'clean_value': 201, '3x3_sorted': [199, 200, 200, 200, 200, 201, 201, 201, 255], 'median3': 200.0, 'mean3': 206.33333333333334}
- page components: 4-adj=273, 8-adj=249; isolated impulses N4=0.799 N8=0.646
- scratch vs OpenCV max|diff|: Histogram equalisation/-=0.00e+00, Convolution 5x5 Gaussian/zero=0.00e+00, Convolution 5x5 Gaussian/replicate=0.00e+00, Convolution 5x5 Gaussian/reflect=0.00e+00, Convolution 5x5 Gaussian/symmetric=0.00e+00, Separable Gaussian 5x5/reflect=1.14e-13, Median 3x3/replicate=0.00e+00, Naive 4-loop conv (64x64 crop)/reflect=0.00e+00
- high-frequency energy fraction (D>64): {'clean': 0.0071786657953468455, 'gauss20': 0.022617657213336376, 'sp05': 0.051281663947568334, 'blur2': 0.0006363704970050742}

## 2026-11-30 16:06 - exp1_intensity_vs_he.py

**Parameters:** `{"images": ["astronaut", "camera", "cell", "chelsea", "coffee", "grass", "gravel", "moon", "motorcycle_left", "page", "text"], "methods": ["input (no processing)", "gamma 0.6", "gamma 0.8", "gamma 1.5", "auto-gamma", "stretch min-max", "stretch 1-99%", "HE (scratch)", "homomorphic D0=10"]}`

**Results:**

- lowcon  input (no processing)  PSNR 18.36  SSIM 0.7281  worse-than-input 0/11
- lowcon  gamma 0.6              PSNR 13.41  SSIM 0.6491  worse-than-input 11/11
- lowcon  gamma 0.8              PSNR 16.53  SSIM 0.7000  worse-than-input 11/11
- lowcon  gamma 1.5              PSNR 14.60  SSIM 0.7055  worse-than-input 8/11
- lowcon  auto-gamma             PSNR 17.19  SSIM 0.7097  worse-than-input 11/11
- lowcon  stretch min-max        PSNR 38.47  SSIM 0.9830  worse-than-input 0/11
- lowcon  stretch 1-99%          PSNR 23.01  SSIM 0.9107  worse-than-input 2/11
- lowcon  HE (scratch)           PSNR 16.25  SSIM 0.6896  worse-than-input 4/11
- lowcon  homomorphic D0=10      PSNR 18.50  SSIM 0.8659  worse-than-input 3/11
- illum   input (no processing)  PSNR 16.61  SSIM 0.9084  worse-than-input 0/11
- illum   gamma 0.6              PSNR 18.93  SSIM 0.9152  worse-than-input 4/11
- illum   gamma 0.8              PSNR 19.68  SSIM 0.9414  worse-than-input 1/11
- illum   gamma 1.5              PSNR 11.73  SSIM 0.6844  worse-than-input 11/11
- illum   auto-gamma             PSNR 18.61  SSIM 0.9090  worse-than-input 4/11
- illum   stretch min-max        PSNR 17.29  SSIM 0.9283  worse-than-input 1/11
- illum   stretch 1-99%          PSNR 15.95  SSIM 0.8909  worse-than-input 5/11
- illum   HE (scratch)           PSNR 13.78  SSIM 0.7892  worse-than-input 10/11
- illum   homomorphic D0=10      PSNR 15.14  SSIM 0.8253  worse-than-input 8/11
- best by SSIM: lowcon: stretch min-max
- best by SSIM: illum: gamma 0.8
- worsening: a) noise amplification (camera sky patch) clean std=1.26 PSNR=inf SSIM=1.000
- worsening: a) noise amplification (camera sky patch) lowcon+noise s=5 std=4.90 PSNR=13.89 SSIM=0.546
- worsening: a) noise amplification (camera sky patch) HE(lowcon+noise) std=22.54 PSNR=19.94 SSIM=0.337
- worsening: a) noise amplification (camera sky patch) stretch1-99(lowcon+noise) std=15.62 PSNR=22.31 SSIM=0.417
- worsening: b) HE on clean image astronaut std=nan PSNR=26.39 SSIM=0.965
- worsening: b) HE on clean image camera std=nan PSNR=22.03 SSIM=0.861
- worsening: b) HE on clean image cell std=nan PSNR=8.95 SSIM=0.287
- worsening: b) HE on clean image chelsea std=nan PSNR=15.20 SSIM=0.680
- worsening: b) HE on clean image coffee std=nan PSNR=18.07 SSIM=0.911
- worsening: b) HE on clean image grass std=nan PSNR=16.55 SSIM=0.780
- worsening: b) HE on clean image gravel std=nan PSNR=16.69 SSIM=0.760
- worsening: b) HE on clean image moon std=nan PSNR=11.33 SSIM=0.263
- worsening: b) HE on clean image motorcycle_left std=nan PSNR=19.68 SSIM=0.941
- worsening: b) HE on clean image page std=nan PSNR=14.21 SSIM=0.830
- worsening: b) HE on clean image text std=nan PSNR=13.17 SSIM=0.445

## 2026-11-30 16:07 - exp2_noise_filters.py

**Parameters:** `{"images": ["astronaut", "camera", "cell", "chelsea", "coffee", "grass", "gravel", "moon", "motorcycle_left", "page", "text"], "kernel_sizes": [3, 5, 7, 9, 11], "noises": ["gauss20", "sp05"]}`

**Results:**

- gauss20 none     k= 0  PSNR 22.26  SSIM 0.4232  EPI 0.6742
- gauss20 mean     k= 3  PSNR 27.43  SSIM 0.7104  EPI 0.7574
- gauss20 mean     k= 5  PSNR 26.51  SSIM 0.7009  EPI 0.6269
- gauss20 mean     k= 7  PSNR 25.66  SSIM 0.6532  EPI 0.5147
- gauss20 mean     k= 9  PSNR 24.94  SSIM 0.6130  EPI 0.4346
- gauss20 mean     k=11  PSNR 24.30  SSIM 0.5837  EPI 0.3781
- gauss20 median   k= 3  PSNR 26.75  SSIM 0.6586  EPI 0.7285
- gauss20 median   k= 5  PSNR 26.45  SSIM 0.6878  EPI 0.6805
- gauss20 median   k= 7  PSNR 25.76  SSIM 0.6619  EPI 0.6117
- gauss20 median   k= 9  PSNR 25.12  SSIM 0.6315  EPI 0.5458
- gauss20 median   k=11  PSNR 24.55  SSIM 0.6063  EPI 0.4986
- gauss20 gaussian k= 3  PSNR 27.83  SSIM 0.7066  EPI 0.7641
- gauss20 gaussian k= 5  PSNR 27.81  SSIM 0.7550  EPI 0.7643
- gauss20 gaussian k= 7  PSNR 27.34  SSIM 0.7521  EPI 0.7349
- gauss20 gaussian k= 9  PSNR 26.86  SSIM 0.7328  EPI 0.6940
- gauss20 gaussian k=11  PSNR 26.41  SSIM 0.7092  EPI 0.6508
- sp05    none     k= 0  PSNR 18.35  SSIM 0.3982  EPI 0.4778
- sp05    mean     k= 3  PSNR 25.16  SSIM 0.6156  EPI 0.6268
- sp05    mean     k= 5  PSNR 25.25  SSIM 0.6406  EPI 0.5506
- sp05    mean     k= 7  PSNR 24.73  SSIM 0.6220  EPI 0.4677
- sp05    mean     k= 9  PSNR 24.20  SSIM 0.5958  EPI 0.4037
- sp05    mean     k=11  PSNR 23.71  SSIM 0.5736  EPI 0.3562
- sp05    median   k= 3  PSNR 32.76  SSIM 0.9044  EPI 0.9278
- sp05    median   k= 5  PSNR 29.25  SSIM 0.7943  EPI 0.8138
- sp05    median   k= 7  PSNR 27.30  SSIM 0.7194  EPI 0.7094
- sp05    median   k= 9  PSNR 25.97  SSIM 0.6689  EPI 0.6202
- sp05    median   k=11  PSNR 25.04  SSIM 0.6342  EPI 0.5556
- sp05    gaussian k= 3  PSNR 25.00  SSIM 0.6149  EPI 0.6069
- sp05    gaussian k= 5  PSNR 25.89  SSIM 0.6715  EPI 0.6490
- sp05    gaussian k= 7  PSNR 25.90  SSIM 0.6905  EPI 0.6505
- sp05    gaussian k= 9  PSNR 25.67  SSIM 0.6901  EPI 0.6335
- sp05    gaussian k=11  PSNR 25.38  SSIM 0.6798  EPI 0.6076
- gauss20: best PSNR = gaussian k=3 (27.8344)
- gauss20: best SSIM = gaussian k=5 (0.7550)
- gauss20: best EPI = gaussian k=5 (0.7643)
- sp05: best PSNR = median k=3 (32.7564)
- sp05: best SSIM = median k=3 (0.9044)
- sp05: best EPI = median k=3 (0.9278)

## 2026-11-30 16:08 - exp3_spatial_vs_frequency.py

**Parameters:** `{"images": ["astronaut", "camera", "cell", "chelsea", "coffee", "grass", "gravel", "moon", "motorcycle_left", "page", "text"], "sigmas": [0.5, 1, 1.5, 2, 3, 4], "D0": [10, 20, 30, 40, 60, 80, 120], "padding": "2x"}`

**Results:**

- spatial   gaussian    sigma=0.5  PSNR 25.71 SSIM 0.5617 EPI 0.7237
- spatial   gaussian    sigma=1    PSNR 27.90 SSIM 0.7522 EPI 0.7702
- spatial   gaussian    sigma=1.5  PSNR 27.14 SSIM 0.7459 EPI 0.7221
- spatial   gaussian    sigma=2    PSNR 26.39 SSIM 0.7085 EPI 0.6506
- spatial   gaussian    sigma=3    PSNR 25.14 SSIM 0.6407 EPI 0.5243
- spatial   gaussian    sigma=4    PSNR 24.16 SSIM 0.5976 EPI 0.4334
- frequency ideal       D0=10      PSNR 19.77 SSIM 0.4863 EPI 0.0714
- frequency ideal       D0=20      PSNR 22.03 SSIM 0.5389 EPI 0.2336
- frequency ideal       D0=30      PSNR 23.42 SSIM 0.5889 EPI 0.3369
- frequency ideal       D0=40      PSNR 24.44 SSIM 0.6305 EPI 0.4267
- frequency ideal       D0=60      PSNR 25.61 SSIM 0.6722 EPI 0.5626
- frequency ideal       D0=80      PSNR 26.09 SSIM 0.6720 EPI 0.6387
- frequency ideal       D0=120     PSNR 26.01 SSIM 0.6177 EPI 0.6940
- frequency butterworth D0=10      PSNR 20.34 SSIM 0.5233 EPI 0.1426
- frequency butterworth D0=20      PSNR 22.72 SSIM 0.5963 EPI 0.3192
- frequency butterworth D0=30      PSNR 24.26 SSIM 0.6589 EPI 0.4484
- frequency butterworth D0=40      PSNR 25.36 SSIM 0.7036 EPI 0.5481
- frequency butterworth D0=60      PSNR 26.67 SSIM 0.7435 EPI 0.6729
- frequency butterworth D0=80      PSNR 27.26 SSIM 0.7381 EPI 0.7289
- frequency butterworth D0=120     PSNR 27.20 SSIM 0.6748 EPI 0.7481
- frequency gaussian    D0=10      PSNR 20.76 SSIM 0.5368 EPI 0.1866
- frequency gaussian    D0=20      PSNR 23.22 SSIM 0.6221 EPI 0.3792
- frequency gaussian    D0=30      PSNR 24.79 SSIM 0.6866 EPI 0.5209
- frequency gaussian    D0=40      PSNR 25.85 SSIM 0.7259 EPI 0.6200
- frequency gaussian    D0=60      PSNR 27.04 SSIM 0.7465 EPI 0.7222
- frequency gaussian    D0=80      PSNR 27.44 SSIM 0.7243 EPI 0.7522
- frequency gaussian    D0=120     PSNR 26.99 SSIM 0.6459 EPI 0.7447
- equivalence spatial sigma=2 vs GLPF D0=40.7: mean |diff| (interior) = 0.0000 grey levels
- wrap-around: mean |nopad - pad| on top 8 rows = 40.17
- runtime {'sigma': 1, 'kernel': 7, 'spatial_scratch_2D_ms': 21.228277999853162, 'spatial_scratch_separable_ms': 6.858504999854631, 'spatial_opencv_ms': 0.550511000028564, 'freq_fft_padded_ms': 86.23569399992448, 'freq_fft_unpadded_ms': 16.988815000104296}
- runtime {'sigma': 2, 'kernel': 13, 'spatial_scratch_2D_ms': 71.57128899984855, 'spatial_scratch_separable_ms': 11.66073200010942, 'spatial_opencv_ms': 1.5539049998096743, 'freq_fft_padded_ms': 83.1879359998311, 'freq_fft_unpadded_ms': 16.101893000040945}
- runtime {'sigma': 4, 'kernel': 25, 'spatial_scratch_2D_ms': 242.91105699990112, 'spatial_scratch_separable_ms': 19.72351599988542, 'spatial_opencv_ms': 1.7778829999315349, 'freq_fft_padded_ms': 82.88302699997985, 'freq_fft_unpadded_ms': 15.884170999925118}
- runtime {'sigma': 8, 'kernel': 49, 'spatial_scratch_2D_ms': 988.9963010000429, 'spatial_scratch_separable_ms': 40.26403299985759, 'spatial_opencv_ms': 4.943230999970183, 'freq_fft_padded_ms': 86.16737799980001, 'freq_fft_unpadded_ms': 14.8734950000744}
- ringing {'filter': 'ideal', 'D0': 20, 'overshoot_pct': 9.71494421697085, 'undershoot_min': -5.290802830080079}
- ringing {'filter': 'butterworth', 'D0': 20, 'overshoot_pct': 3.355371271826215, 'undershoot_min': -0.012388860209806667}
- ringing {'filter': 'gaussian', 'D0': 20, 'overshoot_pct': 5.472600150824292e-10, 'undershoot_min': -1.0475442080713728e-09}
- ringing {'filter': 'ideal', 'D0': 10, 'overshoot_pct': 5.0435695803324165, 'undershoot_min': -13.178351030836268}
- ringing {'filter': 'ideal', 'D0': 40, 'overshoot_pct': 9.14440915284277, 'undershoot_min': -2.9340264811184715}
- ringing {'filter': 'ideal', 'D0': 80, 'overshoot_pct': 10.87966044703498, 'undershoot_min': -1.6468568855912527}
- HFE {'k2': 0.5, 'PSNR_blurred': 27.547791140027176, 'PSNR_hfe': 27.467049643962188, 'SSIM_blurred': 0.7387131905214092, 'SSIM_hfe': 0.7686761676231054}
- HFE {'k2': 1.0, 'PSNR_blurred': 27.547791140027176, 'PSNR_hfe': 26.485739824723428, 'SSIM_blurred': 0.7387131905214092, 'SSIM_hfe': 0.7886499983907126}
- HFE {'k2': 2.0, 'PSNR_blurred': 27.547791140027176, 'PSNR_hfe': 24.32459469247907, 'SSIM_blurred': 0.7387131905214092, 'SSIM_hfe': 0.8047535149883916}

## 2026-11-30 16:13 - exp4_processing_order.py

**Parameters:** `{"images": ["astronaut", "camera", "cell", "chelsea", "coffee", "grass", "gravel", "moon", "motorcycle_left", "page", "text"], "degradation": "lowlight", "orders": ["D-E", "E-D", "D-I-E", "I-D-E", "E-I-D"]}`

**Results:**

- input (degraded) PSNR 8.93 SSIM 0.3024 EPI 0.6850 0 ms
- D-E              PSNR 19.24 SSIM 0.6979 EPI 0.7168 14 ms
- E-D              PSNR 19.53 SSIM 0.7152 EPI 0.7357 14 ms
- D-I-E            PSNR 16.99 SSIM 0.5584 EPI 0.6796 97 ms
- I-D-E            PSNR 17.44 SSIM 0.6113 EPI 0.6849 94 ms
- E-I-D            PSNR 14.35 SSIM 0.6008 EPI 0.5640 97 ms
- best order: E-D
- grid top-5: auto/none/agamma.45 PSNR 19.53 SSIM 0.7152
- grid top-5: auto/none/agamma.50 PSNR 20.48 SSIM 0.7136
- grid top-5: gauss5/none/agamma.50 PSNR 20.48 SSIM 0.7033
- grid top-5: gauss5/none/agamma.45 PSNR 19.45 SSIM 0.7026
- grid top-5: auto/homo5(mild)@pos0/agamma.50 PSNR 18.85 SSIM 0.6924
- FROZEN: [{"op": "enhance", "method": "gamma_auto", "target": 0.45}, {"op": "denoise", "method": "auto"}]
- dev robustness {'degradation': 'lowlight', 'PSNR_in': 8.927654618806784, 'PSNR_out': 19.529375821513042, 'SSIM_in': 0.30241108856360194, 'SSIM_out': 0.7152331770226934}
- dev robustness {'degradation': 'illum', 'PSNR_in': 16.612453431395434, 'PSNR_out': 18.281090763108065, 'SSIM_in': 0.9083976178760665, 'SSIM_out': 0.8607469546162999}
- dev robustness {'degradation': 'gauss20', 'PSNR_in': 22.25712113912223, 'PSNR_out': 23.712189083317742, 'SSIM_in': 0.4231901155241685, 'SSIM_out': 0.7185826096504757}
- dev robustness {'degradation': 'sp05', 'PSNR_in': 18.34819913665973, 'PSNR_out': 25.51337135203644, 'SSIM_in': 0.3981823656529619, 'SSIM_out': 0.8619516529894384}
- dev robustness {'degradation': 'lowcon', 'PSNR_in': 18.36193476950588, 'PSNR_out': 17.65817481244449, 'SSIM_in': 0.7281465288579265, 'SSIM_out': 0.707151423737941}
- dev robustness {'degradation': 'blur2', 'PSNR_in': 27.547791140027176, 'PSNR_out': 22.942274824076595, 'SSIM_in': 0.7387131905214092, 'SSIM_out': 0.71902869296553}

## 2026-11-30 16:13 - exp5_final_evaluation.py

**Parameters:** `{"config": [{"op": "enhance", "method": "gamma_auto", "target": 0.45}, {"op": "denoise", "method": "auto"}], "test_clean": ["brick", "coins", "hubble_deep_field", "ihc", "retina", "rocket"], "test_real": ["LIME_10", "LIME_2", "LIME_3", "LIME_9"]}`

**Results:**

- lowlight PSNR 11.73->19.63  SSIM 0.2933->0.6280  improved 6/6  16.0 ms
- illum    PSNR 20.47->16.37  SSIM 0.9063->0.7596  improved 1/6  7.9 ms
- gauss20  PSNR 22.54->18.91  SSIM 0.3585->0.5758  improved 5/6  20.0 ms
- sp05     PSNR 17.95->20.36  SSIM 0.3451->0.7691  improved 5/6  27.7 ms
- lowcon   PSNR 16.20->14.76  SSIM 0.6647->0.6401  improved 1/6  7.8 ms
- blur2    PSNR 28.12->17.89  SSIM 0.7857->0.6462  improved 0/6  6.8 ms
- real LIME_10: mean 18.3->103.3, noise 1.35->0.55, 26 ms
- real LIME_2: mean 38.3->102.8, noise 1.09->2.04, 21 ms
- real LIME_3: mean 44.3->110.5, noise 1.39->1.95, 18 ms
- real LIME_9: mean 27.8->84.0, noise 0.51->1.18, 22 ms
- worst cases: [('hubble_deep_field', 'illum'), ('hubble_deep_field', 'blur2')]
