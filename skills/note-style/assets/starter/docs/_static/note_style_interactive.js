const exposure_chart = document.getElementById("exposure_chart");

if (exposure_chart) {
  const exposure_control = document.getElementById("exposure_time");
  const background_control = document.getElementById("background_rate");
  const exposure_value = document.getElementById("exposure_value");
  const background_value = document.getElementById("background_value");
  const snr_value = document.getElementById("snr_value");
  const signal_value = document.getElementById("signal_value");
  const background_count = document.getElementById("background_count");
  const curve = document.getElementById("exposure_curve");
  const marker = document.getElementById("exposure_marker");
  const chart_description = document.getElementById("exposure_chart_description");
  const status = document.getElementById("exposure_status");
  const maximum_time = 1800;
  const maximum_snr = 60;
  const plot_left = 64;
  const plot_bottom = 264;
  const plot_height = 240;

  function calculate_snr(exposure_time, background_rate) {
    return 2 * exposure_time / Math.sqrt((2 + background_rate) * exposure_time + 36);
  }

  function update_figure() {
    const exposure_time = Number(exposure_control.value);
    const background_rate = Number(background_control.value);
    const chart_width = Math.max(300, exposure_chart.getBoundingClientRect().width);
    const plot_right = chart_width - 24;
    const plot_width = plot_right - plot_left;
    const selected_snr = calculate_snr(exposure_time, background_rate);
    const curve_points = [];

    exposure_chart.setAttribute("viewBox", `0 0 ${chart_width} 320`);
    for (let sample_index = 0; sample_index <= 120; sample_index += 1) {
      const sample_time = maximum_time * sample_index / 120;
      const sample_snr = calculate_snr(sample_time, background_rate);
      const point_x = plot_left + plot_width * sample_time / maximum_time;
      const point_y = plot_bottom - plot_height * sample_snr / maximum_snr;
      curve_points.push(`${point_x.toFixed(2)},${point_y.toFixed(2)}`);
    }

    curve.setAttribute("points", curve_points.join(" "));
    marker.setAttribute("cx", plot_left + plot_width * exposure_time / maximum_time);
    marker.setAttribute("cy", plot_bottom - plot_height * selected_snr / maximum_snr);
    document.getElementById("exposure_axis").setAttribute("x2", plot_right);
    document.getElementById("exposure_axis_label").setAttribute("x", (plot_left + plot_right) / 2);
    for (const grid_line of exposure_chart.querySelectorAll(".note_style_chart_grid line")) {
      grid_line.setAttribute("x2", plot_right);
    }
    for (const tick_label of exposure_chart.querySelectorAll("[data-time]")) {
      tick_label.setAttribute("x", plot_left + plot_width * Number(tick_label.dataset.time) / maximum_time);
    }

    exposure_value.value = `${exposure_time} s`;
    background_value.value = `${background_rate.toFixed(1)} e⁻/s`;
    snr_value.value = selected_snr.toFixed(1);
    signal_value.value = `${2 * exposure_time} e⁻`;
    background_count.value = `${background_rate * exposure_time} e⁻`;
    exposure_control.setAttribute("aria-valuetext", `${exposure_time} seconds`);
    background_control.setAttribute("aria-valuetext", `${background_rate.toFixed(1)} electrons per second`);
    chart_description.textContent = `At ${exposure_time} seconds and a background rate of ${background_rate} electrons per second, the signal-to-noise ratio is ${selected_snr.toFixed(1)}. The point marks the selected exposure on the model curve.`;
  }

  update_figure();
  for (const control of [exposure_control, background_control]) {
    control.disabled = false;
    control.addEventListener("input", update_figure);
    control.addEventListener("change", () => {
      status.textContent = chart_description.textContent;
    });
  }
  new ResizeObserver(update_figure).observe(exposure_chart);
}
