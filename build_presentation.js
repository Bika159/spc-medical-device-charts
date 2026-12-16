const pptxgen = require("pptxgenjs");
const path = require("path");
const { applyTheme } = require(process.env.SKILL_DIR + "/scripts/apply_theme.js");

const OUT = process.argv[2];
const THEME = {
  name: "SPC Device",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2B34", lt1: "FFFFFF", dk2: "0B3C49", lt2: "EEF5F6",
    accent1: "0E7C86", accent2: "E4572E", accent3: "2A9D8F", accent4: "F4A261",
    accent5: "5B6C75", accent6: "8AB17D", hlink: "0E7C86", folHlink: "5B6C75",
  },
};
const K = THEME.colors;
const SHEW = "8A9399", CUS = "E4572E", EW1 = "0E7C86", EW2 = "F4A261";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Do CUSUM and EWMA charts still pay off on a real device line?";

pres.defineSlideMaster({
  title: "DARK",
  background: { color: K.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.3, w: 8.8, h: 1.6,
      fontSize: 32, bold: true, color: K.lt1, valign: "bottom", fontFace: "Cambria", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.05, w: 8.8, h: 1.6,
      fontSize: 16, color: "CFE6E8", valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: K.lt1 },
  margin: [0.5, 0.5, 0.5, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.75,
      fontSize: 28, bold: true, color: K.dk2, valign: "middle", fontFace: "Cambria" }, text: "" } },
    { text: { text: "CUSUM & EWMA vs. Shewhart · Biomedical Industrial Systems",
      options: { x: 0.5, y: 5.2, w: 7, h: 0.3, fontSize: 10, color: K.accent5 } } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: K.accent5, align: "right" },
});

const T = (slide, text, o) => slide.addText(text, Object.assign({ isTextBox: true, margin: 0 }, o));
const card = (slide, x, y, w, h, fill) => slide.addShape(pres.shapes.ROUNDED_RECTANGLE,
  { x, y, w, h, fill: { color: fill || K.lt2 }, line: { color: fill || K.lt2 }, rectRadius: 0.08 });
const dot = (slide, x, y, d, color, label) => {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { color } });
  if (label) T(slide, label, { x, y, w: d, h: d, fontSize: 16, bold: true, color: K.lt1, align: "center", valign: "middle" });
};

// 1 ─ Title
let s = pres.addSlide({ masterName: "DARK" });
s.addText("Do CUSUM and EWMA charts still pay off on a real device line?", { placeholder: "title" });
s.addText([
  { text: "Robustness to autocorrelation, Phase I estimation and non-normality in catheter tubing extrusion", options: { breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 8 } },
  { text: "Ahmed Ali  ·  Ibrahim Othman", options: { breakLine: true, color: K.lt1, bold: true } },
  { text: "Faculty of Artificial Intelligence, Kafrelsheikh University · Topic 1: Statistical Process Control", options: { fontSize: 12 } },
], { placeholder: "body" });
s.addNotes("[Ahmed] Good morning. Our project is about statistical process control on a medical tubing extrusion line, where catheters are made. We ask: which monitoring chart catches a small problem first, and does that still hold under real factory conditions? Everything we show today comes from code in our public GitHub repository.");

// 2 ─ Problem
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("Small drifts are the dangerous ones", { placeholder: "title" });
T(s, [
  { text: "Catheter tubing is extruded non-stop; its outer diameter sets connector fit and flow.", options: { breakLine: true } },
  { text: "Die wear, a new resin lot or melt-temperature drift push the diameter off target little by little.", options: { breakLine: true } },
  { text: "In-line gauges give autocorrelated data and limits come from short start-up runs, yet textbooks assume neither.", options: {} },
], { x: 0.5, y: 1.3, w: 5.0, h: 3.0, fontSize: 16, color: K.dk1, paraSpaceAfter: 10, valign: "top" });
card(s, 5.9, 1.3, 3.6, 3.4, K.dk2);
T(s, "44", { x: 6.1, y: 1.5, w: 3.2, h: 1.2, fontSize: 66, bold: true, color: K.lt1, fontFace: "Cambria" });
T(s, "samples on average before a Shewhart chart notices a 1σ drift", { x: 6.1, y: 2.75, w: 3.2, h: 0.8, fontSize: 15, color: "CFE6E8" });
T(s, "≈ 11 hours of production at one sample every 15 min", { x: 6.1, y: 3.7, w: 3.2, h: 0.7, fontSize: 13, italic: true, color: K.accent4 });
s.addNotes("[Ahmed] Catheter tubing is extruded continuously, and an in-line laser gauge measures its diameter. If the diameter drifts slowly, connectors do not fit and flow changes, which is a patient-safety risk. The data are often correlated in time, and limits are set from short start-up runs. Factories usually use the Shewhart chart. Our simulation shows it needs about 44 samples to detect a drift of one standard deviation. That is about 11 hours of production in our example line.");

// 3 ─ Question + charts
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("Research question", { placeholder: "title" });
card(s, 0.5, 1.2, 9.0, 1.05, K.lt2);
T(s, "At the same false-alarm rate (ARL₀ = 370.4), how much faster do CUSUM and EWMA detect shifts of 0.25–1.5σ than Shewhart, and does the advantage survive real-world data problems?",
  { x: 0.7, y: 1.28, w: 8.6, h: 0.9, fontSize: 16, italic: true, color: K.dk2, valign: "middle" });
const charts = [
  ["Shewhart", "Baseline. Alarm when one point is beyond ±3σ", SHEW],
  ["CUSUM", "Adds up small deviations; alarm when the sum passes h", CUS],
  ["EWMA λ=0.1", "Weighted average of recent points, long memory", EW1],
  ["EWMA λ=0.2", "Weighted average, shorter memory", EW2],
];
charts.forEach(([n, d, c], i) => {
  const x = 0.5 + i * 2.3;
  card(s, x, 2.55, 2.1, 2.3, "F7FAFA");
  dot(s, x + 0.2, 2.75, 0.45, c);
  T(s, n, { x: x + 0.2, y: 3.32, w: 1.8, h: 0.4, fontSize: 16, bold: true, color: K.dk1 });
  T(s, d, { x: x + 0.2, y: 3.75, w: 1.75, h: 1.0, fontSize: 12, color: K.accent5, valign: "top" });
});
s.addNotes("[Ahmed] Our research question is on the slide. We compare four charts. Shewhart is the baseline, the current practice. CUSUM adds up small deviations over time. EWMA takes a weighted average where recent points count more; we test two memory lengths. To be fair, all four charts have the same false-alarm rate: one false alarm every 370 samples.");

// 4 ─ Method
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("Method: simulate, then check against exact math", { placeholder: "title" });
const steps = [
  ["Calibrate", "Tune h and L so every chart has ARL₀ = 370.4"],
  ["Exact ARL", "Solve integral equations (Brook–Evans, Crowder)"],
  ["Monte Carlo", "30 seeds × 1000 runs per condition, same data for all charts"],
  ["Analyse", "95% CI, Wilcoxon tests with Holm correction, sensitivity runs"],
];
steps.forEach(([h, d], i) => {
  const x = 0.5 + i * 2.3;
  dot(s, x, 1.45, 0.6, i === 2 ? K.accent2 : K.accent1, String(i + 1));
  if (i < 3) s.addShape(pres.shapes.LINE, { x: x + 0.7, y: 1.75, w: 1.5, h: 0, line: { color: "B7C9CC", width: 1.5, endArrowType: "triangle" } });
  T(s, h, { x, y: 2.25, w: 2.1, h: 0.4, fontSize: 17, bold: true, color: K.dk2 });
  T(s, d, { x, y: 2.7, w: 2.0, h: 1.1, fontSize: 13, color: K.dk1, valign: "top" });
});
card(s, 0.5, 4.05, 9.0, 0.9, K.lt2);
T(s, "Metric: Average Run Length (ARL) = how many samples until the chart raises an alarm. Lower is better after a shift; ≈370 is required before it.",
  { x: 0.7, y: 4.1, w: 8.6, h: 0.8, fontSize: 14, color: K.dk2, valign: "middle" });
s.addNotes("[Ahmed] Our method has four steps. First we calibrate the charts so they are equal in control. Second, we compute the exact average run length with integral equations from the literature. Third, we run a Monte Carlo simulation: 30 random seeds, 1000 runs each, and all charts see the same data. Fourth, we compute confidence intervals and significance tests, and we run sensitivity experiments. The main metric is ARL: how many samples until an alarm.");

// 5 ─ Validation
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("The simulation is validated", { placeholder: "title" });
T(s, "< 0.8%", { x: 0.5, y: 1.3, w: 4.0, h: 1.3, fontSize: 66, bold: true, color: K.accent1, fontFace: "Cambria" });
T(s, "largest gap between simulated and exact ARL across all 32 chart × shift cells", { x: 0.5, y: 2.65, w: 3.9, h: 0.8, fontSize: 15, color: K.dk1 });
T(s, "The exact value falls inside the 95% CI in 30 of 32 cells", { x: 0.5, y: 3.55, w: 3.9, h: 0.6, fontSize: 13, italic: true, color: K.accent5 });
const vrows = [
  [{ text: "Check vs. textbook", options: { bold: true, color: K.lt1, fill: { color: K.dk2 } } },
   { text: "Published", options: { bold: true, color: K.lt1, fill: { color: K.dk2 } } },
   { text: "Our solver", options: { bold: true, color: K.lt1, fill: { color: K.dk2 } } }],
  ["CUSUM h=4, ARL₀", "168", "167.7"],
  ["CUSUM h=5, ARL₀", "465", "465.4"],
  ["CUSUM h=5, ARL at 1σ", "10.4", "10.38"],
  ["EWMA λ=0.1, L=2.814, ARL₀", "500", "499.6"],
  ["Shewhart 3σ, ARL₀", "370.4", "370.4"],
];
s.addTable(vrows, { x: 4.9, y: 1.4, w: 4.6, colW: [2.4, 1.0, 1.2], fontSize: 13, color: K.dk1,
  border: { type: "solid", pt: 0.5, color: "D5E1E3" }, fill: { color: "FFFFFF" }, rowH: 0.42, align: "left" });
s.addNotes("[Ahmed] Before trusting the results, we validated the simulation. The difference between simulated and exact values is always under 0.8 percent. Our exact solver also reproduces the values published in Montgomery's textbook and in Lucas and Saccucci. So the model is correct. Now my colleague will present the results.");

// 6 ─ Main result chart
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("CUSUM and EWMA catch small shifts ~4× faster", { placeholder: "title" });
const shifts = ["0.25", "0.5", "0.75", "1", "1.5", "2", "3"];
s.addChart(pres.charts.LINE, [
  { name: "Shewhart", labels: shifts, values: [281.2, 154.6, 81.2, 43.7, 15.0, 6.31, 1.99] },
  { name: "CUSUM", labels: shifts, values: [122.1, 35.3, 16.2, 9.95, 5.53, 3.84, 2.49] },
  { name: "EWMA λ=0.1", labels: shifts, values: [89.7, 28.3, 14.7, 9.75, 5.80, 4.16, 2.76] },
  { name: "EWMA λ=0.2", labels: shifts, values: [121.6, 36.4, 16.5, 9.81, 5.24, 3.59, 2.31] },
], {
  x: 0.4, y: 1.1, w: 5.9, h: 3.95, chartColors: [SHEW, CUS, EW1, EW2], lineSize: 2, lineDataSymbolSize: 6,
  valAxisLogScaleBase: 10, valAxisMinVal: 1, valAxisMaxVal: 1000,
  showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt",
  showValAxisTitle: true, valAxisTitle: "ARL (samples, log scale)", valAxisTitleFontSize: 11, valAxisTitleFontFace: "+mn-lt",
  showCatAxisTitle: true, catAxisTitle: "Shift size δ (in σ)", catAxisTitleFontSize: 11, catAxisTitleFontFace: "+mn-lt",
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelColor: K.accent5, valAxisLabelColor: K.accent5, valGridLine: { color: "E3ECEE", size: 0.75 }, catGridLine: { style: "none" },
});
card(s, 6.6, 1.15, 2.9, 1.75, K.dk2);
T(s, "−77%", { x: 6.8, y: 1.25, w: 2.6, h: 0.8, fontSize: 40, bold: true, color: K.lt1, fontFace: "Cambria" });
T(s, "samples to detect a 1σ shift: 43.7 → 9.8 (p < 10⁻⁷)", { x: 6.8, y: 2.05, w: 2.55, h: 0.75, fontSize: 13, color: "CFE6E8" });
card(s, 6.6, 3.1, 2.9, 1.9, K.lt2);
T(s, "But at 3σ Shewhart wins", { x: 6.8, y: 3.2, w: 2.6, h: 0.4, fontSize: 15, bold: true, color: K.accent2 });
T(s, "2.0 samples vs 2.3–2.8. Big sudden faults still need a Shewhart check.", { x: 6.8, y: 3.6, w: 2.55, h: 1.3, fontSize: 13, color: K.dk1, valign: "top" });
s.addNotes("[Ibrahim] This is our main result. The vertical axis is the number of samples needed to detect a shift, on a log scale. The grey line, Shewhart, is much higher for small shifts. At a one-sigma shift it needs 44 samples, while CUSUM and EWMA need about 10. That is 77 percent faster, and it is statistically significant. But look at the right side: for a very large shift of 3 sigma, Shewhart is slightly faster. So each chart has its place.");

// 7 ─ Practical meaning
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("What this means on a real line", { placeholder: "title" });
s.addChart(pres.charts.BAR, [{ name: "Hours to detect a 1σ drift", labels: ["Shewhart", "CUSUM", "EWMA λ=0.1", "EWMA λ=0.2"], values: [10.97, 2.30, 2.37, 2.40] }], {
  x: 0.4, y: 1.1, w: 5.4, h: 3.9, barDir: "bar", chartColors: [SHEW, CUS, EW1, EW2], invertedColors: [SHEW, CUS, EW1, EW2],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0\" h\"", dataLabelFontSize: 12, dataLabelFontFace: "+mn-lt", dataLabelColor: K.dk1,
  showTitle: true, title: "Hours to detect a 1σ drift", titleFontSize: 13, titleColor: K.dk2, titleFontFace: "+mn-lt",
  showLegend: false, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
  catAxisLabelFontSize: 12, catAxisLabelColor: K.accent5, catAxisLabelFontFace: "+mn-lt", catAxisOrientation: "maxMin",
});
card(s, 6.1, 1.15, 3.4, 1.7, K.lt2);
T(s, "14 → 3", { x: 6.3, y: 1.25, w: 3.0, h: 0.8, fontSize: 40, bold: true, color: K.accent1, fontFace: "Cambria" });
T(s, "extra out-of-spec units made before the alarm (1σ drift)", { x: 6.3, y: 2.05, w: 3.0, h: 0.7, fontSize: 13, color: K.dk1 });
T(s, "Assumptions: 1,000 units/h, one sample every 15 min, specification limits at ±4σ. Same false-alarm rate for all charts: about one every 3.9 days.",
  { x: 6.1, y: 3.1, w: 3.4, h: 1.6, fontSize: 12, italic: true, color: K.accent5, valign: "top" });
s.addNotes("[Ibrahim] To make the numbers practical, we assumed a line that makes 1000 units per hour and measures one unit every 15 minutes. Shewhart needs about 11 hours to detect a one-sigma drift. CUSUM needs about 2.3 hours. The number of extra out-of-spec units drops from about 14 to about 3. And the false-alarm rate is the same for all charts. We also tested shifts that start later in the run; the ranking stays the same, and CUSUM becomes slightly better than EWMA.");

// 8 ─ Sensitivity
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("Sensitivity: where the advantage breaks", { placeholder: "title" });
const sens = [
  ["Non-normal data", "370 → 86", "Shewhart false alarms rise 4×. EWMA λ=0.1 stays at 287: the robust choice.", K.accent1],
  ["Autocorrelation φ=0.5", "370 → ~50", "CUSUM/EWMA false alarms rise ~7×. Shewhart is barely affected.", K.accent2],
  ["Only 25 Phase I points", "41–59%", "of charts end up with ARL₀ < 200. Need 200–500 points to be safe.", K.accent4],
];
sens.forEach(([h, big, d, c], i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 1.2, 2.85, 3.75, "F7FAFA");
  dot(s, x + 0.2, 1.4, 0.4, c);
  T(s, h, { x: x + 0.75, y: 1.4, w: 2.0, h: 0.45, fontSize: 15, bold: true, color: K.dk1, valign: "middle" });
  T(s, big, { x: x + 0.2, y: 2.1, w: 2.5, h: 0.8, fontSize: 32, bold: true, color: c, fontFace: "Cambria" });
  T(s, i < 2 ? "in-control ARL₀" : "", { x: x + 0.2, y: 2.85, w: 2.5, h: 0.35, fontSize: 12, color: K.accent5 });
  T(s, d, { x: x + 0.2, y: 3.25, w: 2.45, h: 1.5, fontSize: 13, color: K.dk1, valign: "top" });
});
s.addNotes("[Ibrahim] We also tested where the method breaks. First, with non-normal data, Shewhart gives four times more false alarms, while EWMA with lambda 0.1 is robust. Second, if measurements are correlated over time, CUSUM and EWMA give about seven times more false alarms. Third, if the factory estimates the mean and standard deviation from only 25 points, about half of the charts have too many false alarms. Even with these problems, CUSUM and EWMA still detect a one-sigma shift in about 10 samples.");

// 9 ─ Recommendations
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("Recommendations for a device factory", { placeholder: "title" });
const recs = [
  ["Use EWMA or CUSUM for drift-prone dimensions", "λ = 0.1–0.2 or k = 0.5; keep Shewhart for sudden large faults."],
  ["Collect 200–500 Phase I observations", "before trusting the designed false-alarm rate."],
  ["Test the data for autocorrelation first", "If lag-1 correlation > 0.25, chart model residuals instead."],
];
recs.forEach(([h, d], i) => {
  const y = 1.25 + i * 1.05;
  dot(s, 0.5, y, 0.6, K.accent1, String(i + 1));
  T(s, h, { x: 1.3, y: y - 0.02, w: 5.0, h: 0.38, fontSize: 16, bold: true, color: K.dk1 });
  T(s, d, { x: 1.3, y: y + 0.36, w: 5.0, h: 0.4, fontSize: 14, color: K.accent5 });
});
card(s, 6.6, 1.2, 2.9, 3.6, K.dk2);
T(s, "Standards link", { x: 6.8, y: 1.35, w: 2.5, h: 0.4, fontSize: 16, bold: true, color: K.lt1 });
T(s, [
  { text: "ISO 13485 §7.5.6, §8.2.5: monitor validated processes", options: { bullet: true, breakLine: true } },
  { text: "FDA QMSR (21 CFR 820), effective 2026", options: { bullet: true, breakLine: true } },
  { text: "ISO 14971: missed drift = patient risk; false alarm = production cost", options: { bullet: true } },
], { x: 6.8, y: 1.85, w: 2.55, h: 2.8, fontSize: 13, color: "CFE6E8", paraSpaceAfter: 8, valign: "top" });
s.addNotes("[Ibrahim] From the results we give three recommendations. One: use EWMA or CUSUM for dimensions that tend to drift, and keep Shewhart for sudden big faults. Two: collect at least 200 to 500 points before setting the limits. Three: check autocorrelation first. These connect to ISO 13485, which requires monitoring of validated processes, to the new FDA regulation, and to ISO 14971 risk management.");

// 10 ─ Conclusion
s = pres.addSlide({ masterName: "DARK" });
s.addText("Answer: 57–82% faster detection of small shifts, if the false-alarm rate is protected", { placeholder: "title" });
s.addText([
  { text: "Limitations: validated simulation, not plant data; step shifts only; illustrative cost model.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true, fontSize: 8 } },
  { text: "Code & all results: github.com/Bika159/spc-medical-device-charts  ·  python run_all.py", options: { breakLine: true, color: K.accent4 } },
  { text: " ", options: { breakLine: true, fontSize: 8 } },
  { text: "Thank you. Questions?", options: { bold: true, color: K.lt1, fontSize: 20 } },
], { placeholder: "body" });
s.addNotes("[Ibrahim] To answer our research question: CUSUM and EWMA detect small shifts 57 to 82 percent faster than Shewhart at the same false-alarm rate, but only if the factory protects the false-alarm rate with enough Phase I data and handles autocorrelation. Our limitations: we used a validated simulation, not real plant data, and only step shifts. All code is on GitHub and reproduces every number with one command. Thank you, we are happy to take questions.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
