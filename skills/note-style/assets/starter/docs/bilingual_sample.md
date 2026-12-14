# <span lang="zh-CN">曝光时间与信噪比</span> / Exposure time and signal-to-noise

<span lang="zh-CN">这篇短笔记用一个简化的光子计数模型，说明曝光时间、背景和读出噪声如何共同影响信噪比。中英文段落采用相同的内容层次，便于比较两种语言的正文、标点、公式和图表的阅读效果。</span>

This short note uses a simplified counting model to show how exposure time,
background, and read noise contribute to the signal-to-noise ratio. The paired
paragraphs provide the same explanation in Chinese and English so you can compare
the reading experience around equations and figures.

## <span lang="zh-CN">从计数到信噪比</span> / From counts to signal-to-noise

<span lang="zh-CN">设测量孔径内的源计数率为 $s$，背景计数率为 $b$，曝光时间为 $t$。这里的计数率以每秒电子数表示。若源与背景服从相互独立的泊松统计，并且各探测器采样的读出噪声相互独立，则有</span>

Let $s$ and $b$ be the source and background count rates within the measurement
aperture, in electrons per second, and let $t$ be the exposure time. For independent
Poisson signal and background counts, with independent detector read noise,

```{math}
:label: eq_exposure_snr
\mathrm{SNR}(t) = \frac{s t}{\sqrt{(s+b)t+n r^2}}.
```

<span lang="zh-CN">其中，$n$ 为探测器采样数，$r$ 为每次采样的读出噪声，以电子数的均方根值表示。式 {eq}`eq_exposure_snr` 与[信号和噪声笔记](signal_noise.md)中的模型一致。它忽略了背景估计误差、相关噪声和标定误差。</span>

Here $n$ is the number of detector samples and $r$ is the root-mean-square read
noise per sample, in electrons. Equation {eq}`eq_exposure_snr` uses the same model
as the [signal and noise note](signal_noise.md). It omits uncertainty in background
estimation, correlated noise, and calibration errors.

## <span lang="zh-CN">调整曝光条件</span> / Explore the exposure

<span lang="zh-CN">下图采用示例参数：源计数率为每秒 2 个电子，探测器采样数为 4，每次采样的读出噪声为 3 个电子。拖动滑块，或用键盘方向键，观察当前曝光时间在曲线上的位置，以及背景变化对整条曲线的影响。这些参数用于演示模型。</span>

The figure uses illustrative parameters, with a source rate of 2 electrons per
second, four detector samples, and read noise of 3 electrons per sample. Move a
slider or use its arrow keys to explore the selected exposure and the effect of
background on the curve. The axes retain the same scale as the background changes.

```{raw} html
<figure id="exposure_figure" class="note_style_figure">
  <fieldset class="note_style_controls">
    <legend><span lang="zh-CN">模型参数</span> / Model parameters</legend>
    <div class="note_style_control">
      <div class="note_style_control_heading">
        <label for="exposure_time"><span lang="zh-CN">曝光时间</span> / Exposure time</label>
        <output id="exposure_value" for="exposure_time" aria-live="off">300 s</output>
      </div>
      <input id="exposure_time" name="exposure_time" type="range"
        min="10" max="1800" step="10" value="300" disabled>
    </div>
    <div class="note_style_control">
      <div class="note_style_control_heading">
        <label for="background_rate"><span lang="zh-CN">背景计数率</span> / Background rate</label>
        <output id="background_value" for="background_rate" aria-live="off">5.0 e⁻/s</output>
      </div>
      <input id="background_rate" name="background_rate" type="range"
        min="0" max="20" step="0.5" value="5" disabled>
    </div>
  </fieldset>
  <svg id="exposure_chart" class="note_style_chart" viewBox="0 0 720 320"
    role="img" aria-labelledby="exposure_chart_title exposure_chart_description">
    <title id="exposure_chart_title">Signal-to-noise versus exposure time</title>
    <desc id="exposure_chart_description">The model predicts increasing signal-to-noise with exposure time. At 300 seconds and a background rate of 5 electrons per second, the signal-to-noise ratio is 13.0.</desc>
    <g class="note_style_chart_grid" aria-hidden="true">
      <line x1="64" x2="696" y1="24" y2="24"></line>
      <line x1="64" x2="696" y1="104" y2="104"></line>
      <line x1="64" x2="696" y1="184" y2="184"></line>
    </g>
    <g class="note_style_chart_axes" aria-hidden="true">
      <line id="exposure_axis" x1="64" x2="696" y1="264" y2="264"></line>
      <line x1="64" x2="64" y1="24" y2="264"></line>
      <text x="52" y="269" text-anchor="end">0</text>
      <text x="52" y="189" text-anchor="end">20</text>
      <text x="52" y="109" text-anchor="end">40</text>
      <text x="52" y="29" text-anchor="end">60</text>
      <text x="64" y="15">SNR</text>
      <text data-time="0" x="64" y="287" text-anchor="start">0</text>
      <text data-time="600" x="274.67" y="287" text-anchor="middle">600</text>
      <text data-time="1200" x="485.33" y="287" text-anchor="middle">1200</text>
      <text data-time="1800" x="696" y="287" text-anchor="end">1800</text>
      <text id="exposure_axis_label" x="380" y="313" text-anchor="middle">Exposure time (s)</text>
    </g>
    <polyline id="exposure_curve" class="note_style_chart_curve"
      points="64.00,264.00 116.67,227.59 169.33,212.07 222.00,200.22 274.67,190.25 327.33,181.47 380.00,173.55 432.67,166.26 485.33,159.48 538.00,153.11 590.67,147.09 643.33,141.37 696.00,135.90"
      aria-hidden="true"></polyline>
    <circle id="exposure_marker" class="note_style_chart_marker"
      cx="169.33" cy="212.07" r="5" aria-hidden="true"></circle>
  </svg>
  <dl class="note_style_metrics">
    <div><dt><span lang="zh-CN">信噪比</span> / SNR</dt><dd><output id="snr_value" for="exposure_time background_rate" aria-live="off">13.0</output></dd></div>
    <div><dt><span lang="zh-CN">源计数</span> / Signal</dt><dd><output id="signal_value" for="exposure_time" aria-live="off">600 e⁻</output></dd></div>
    <div><dt><span lang="zh-CN">背景计数</span> / Background</dt><dd><output id="background_count" for="exposure_time background_rate" aria-live="off">1500 e⁻</output></dd></div>
  </dl>
  <p id="exposure_status" class="note_style_status" role="status"></p>
  <noscript><p>The figure shows the initial 300-second exposure. Enable JavaScript to use the sliders.</p></noscript>
  <figcaption><span lang="zh-CN">图：源和背景计数随曝光时间累积，读出噪声方差保持为 36。圆点标出当前选择的曝光时间。</span><br>Figure. Source and background counts accumulate with exposure time, while the read-noise variance remains 36. The point marks the selected exposure.</figcaption>
</figure>
```

## <span lang="zh-CN">如何理解曲线</span> / Reading the curve

<span lang="zh-CN">短曝光时，读出噪声的固定贡献较为显著；曝光时间增加后，泊松噪声逐渐主导。此时，信噪比近似随 $\sqrt{t}$ 增长。提高背景计数率会增加噪声，因此相同曝光时间对应的信噪比会降低。</span>

For short exposures, the fixed read-noise contribution is more significant.
As the exposure grows, Poisson noise increasingly dominates and the signal-to-noise
ratio approaches a $\sqrt{t}$ dependence. Increasing the background rate adds noise
and reduces the signal-to-noise ratio at a given exposure time.

| <span lang="zh-CN">示例条件</span> / Condition | <span lang="zh-CN">曝光时间</span> / Exposure | SNR |
| --- | --- | --- |
| <span lang="zh-CN">初始背景</span> / Background 5 e⁻/s | 300 s | 13.0 |
| <span lang="zh-CN">相同背景，更长曝光</span> / Same background, longer exposure | 1200 s | 26.1 |
| <span lang="zh-CN">相同曝光，更亮背景</span> / Background 10 e⁻/s | 300 s | 10.0 |

<span lang="zh-CN">这张表给出了固定的参考值，便于将交互图与文字推导相互核对。下一步使用真实项目资料时，应把计数率、测量孔径和噪声项的定义一并记录下来。</span>

The table supplies fixed reference values for checking the interactive figure
against the derivation. When adapting the example to a real project, record how
its count rates, measurement aperture, and noise terms are defined.
