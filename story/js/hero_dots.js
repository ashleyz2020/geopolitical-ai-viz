// Opening chart: all 931 notable AI models, one dot each, driven by the hero's scroll steps.
//   step 0  dots drift in as a loose cloud (no encoding yet, just "this many models")
//   step 1  dots line up in one column per year (position = publication year)
//   step 2  color = who built it (sector)
//   step 3  color = where it was built (country)
// A "Milestone models" toggle (any step) lights up the field-defining models of each year in a high-contrast
// yellow, dims the rest, and labels them above their columns. Edit MILESTONES below to change the picks.
// Colors are the story's shared palette, stepped lighter for the dark background and checked for
// red-green colour blindness (deuteranopia / protanopia): categories differ in lightness as well as hue.
//
//   const hero = heroDots(document.querySelector("#heroDots"), window.WHO_BUILDS);
//   hero.setStep(2);
function heroDots(root, data) {
  const ENC = {
    sector: { field: "sector", keys: ["Academia only", "Academia + Industry", "Industry only", "Other"],
      names: { "Academia only": "Universities alone", "Academia + Industry": "University + company", "Industry only": "Companies alone", Other: "Other" },
      color: { "Academia only": "#3b8a12", "Academia + Industry": "#c34994", "Industry only": "#eca738", Other: "#4a4e5a" } },
    country: { field: "country", keys: ["China", "US + China", "US", "Other"],
      names: { China: "China", "US + China": "US + China together", US: "US", Other: "Rest of world" },
      color: { China: "#f0807b", "US + China": "#c34994", US: "#3987e5", Other: "#4a4e5a" } },
  };
  const NEUTRAL = "#c9d3ea";
  // Field-defining models, one or two per year. `name` must match the model name in the Epoch data exactly;
  // `label` is the short on-chart name (one line each), `why` shows in the tooltip.
  const MILESTONES = [
    { name: "AlexNet", label: "AlexNet", why: "Deep nets win ImageNet; the deep-learning era begins" },
    { name: "Word2Vec (large)", label: "Word2Vec", why: "Word embeddings that most later language models built on" },
    { name: "DQN", label: "DQN", why: "One network learns to play Atari games from raw pixels" },
    { name: "GANs", label: "GANs", why: "Generative adversarial networks: the start of modern image generation" },
    { name: "ResNet-152 (ImageNet)", label: "ResNet", why: "Residual connections make very deep networks trainable" },
    { name: "AlphaGo Lee", label: "AlphaGo", why: "Beats Lee Sedol at Go, a decade earlier than expected" },
    { name: "Transformer", label: "Transformer", why: "\u201cAttention Is All You Need\u201d: the architecture behind today's LLMs" },
    { name: "BERT-Large", label: "BERT", why: "Pretrain-then-fine-tune becomes the standard for language tasks" },
    { name: "GPT-2 (1.5B)", label: "GPT-2", why: "Fluent text generation; first staged release over misuse concerns" },
    { name: "GPT-3 175B (davinci)", label: "GPT-3", why: "Scale brings few-shot learning from prompts alone" },
    { name: "AlphaFold 2", label: "AlphaFold 2", why: "Solves protein structure prediction at CASP14" },
    { name: "DALL-E", label: "DALL\u00b7E", why: "Images generated from text descriptions" },
    { name: "GPT-3.5 (davinci-002)", label: "GPT-3.5", why: "The model family behind ChatGPT (launched Nov 2022)" },
    { name: "Stable Diffusion (LDM-KL-8-G)", label: "Stable Diff.", why: "Open-weights text-to-image anyone can run" },
    { name: "GPT-4 (Mar 2023)", label: "GPT-4", why: "Multimodal frontier model; sets the bar for the LLM race" },
    { name: "LLaMA-65B", label: "LLaMA", why: "Meta's weights spark the open-model ecosystem" },
    { name: "o1", label: "o1", why: "Reasoning models that \u201cthink\u201d before answering" },
    { name: "DeepSeek-R1", label: "DeepSeek-R1", why: "Chinese open reasoning model rivals US frontier at low cost" },
  ];
  const MS_COLOR = "#ffe600";
  const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const models = data.models;
  const msBy = new Map(MILESTONES.map(m => [m.name, m]));
  models.forEach(d => { d._ms = msBy.get(d.name) || null; });
  let hl = false;
  const lastYear = +data.lastDate.slice(0, 4);
  const years = d3.range(2012, lastYear + 1);
  const PER_ROW = 5, S = 10, R = 3.8;
  const W = 900, m = { t: 100, r: 8, b: 52, l: 8 };
  const maxN = d3.max(years, y => models.filter(d => d.year === y).length);
  const H = m.t + Math.ceil(maxN / PER_ROW) * S + m.b;
  const step = (W - m.l - m.r) / years.length, colW = (PER_ROW - 1) * S;
  const colX = y => m.l + (y - years[0]) * step + (step - colW) / 2;
  const baseY = H - m.b - S / 2;
  let current = -1;

  root.classList.add("hd");
  root.innerHTML = `<div class="hd-bar"><div class="hd-legend" aria-live="polite"></div>
    <button type="button" class="hd-ms-btn" aria-pressed="false"><i aria-hidden="true"></i>Milestone models</button></div>
    <svg viewBox="0 0 ${W} ${H}" role="img"></svg><div class="hd-tip" role="status"></div>`;
  const svg = d3.select(root).select("svg");
  const tip = d3.select(root).select(".hd-tip");
  const legend = d3.select(root).select(".hd-legend");
  const msBtn = d3.select(root).select(".hd-ms-btn");

  const gYears = svg.append("g").attr("class", "hd-years").style("opacity", 0);
  gYears.selectAll("text").data(years).join("text")
    .attr("x", y => colX(y) + colW / 2).attr("y", H - 30).attr("text-anchor", "middle")
    .text(y => y === lastYear ? `${y}*` : (y % 2 === 0 ? y : ""));
  // axis title, so the columns read as years without the caption
  gYears.append("text").attr("class", "hd-axis-title").attr("x", W / 2).attr("y", H - 6).attr("text-anchor", "middle")
    .text("each column = the models released that year");
  const gNote = svg.append("g").attr("class", "hd-notes");

  // cloud positions: a soft ellipse, seeded so the layout is the same every load
  const rand = d3.randomLcg(7), rx = d3.randomNormal.source(rand);
  const nx = rx(0, 1), ny = rx(0, 1);
  models.forEach(d => { d._cx = W / 2 + nx() * W * 0.2; d._cy = (H + m.t) / 2 - 20 + ny() * H * 0.16; });
  const dots = svg.append("g").selectAll("circle").data(models).join("circle")
    .attr("class", "hd-dot").attr("r", R).attr("fill", NEUTRAL)
    .attr("cx", d => d._cx).attr("cy", d => d._cy).style("opacity", 0)
    .on("mouseenter mousemove", (e, d) => showTip(e, d))
    .on("mouseleave", () => tip.classed("on", false));
  const gMs = svg.append("g").attr("class", "hd-ms").style("pointer-events", "none");
  const isMs = d => hl && d._ms;
  const opacityOf = d => (hl && !d._ms ? 0.3 : 1);

  // column positions for an encoding (dots sorted inside each year so colors stay grouped)
  function columns(enc) {
    const order = enc ? new Map(ENC[enc].keys.map((k, i) => [k, i])) : null;
    for (const y of years) {
      models.filter(d => d.year === y)
        .sort((a, b) => (order ? order.get(a[ENC[enc].field]) - order.get(b[ENC[enc].field]) : 0) || d3.ascending(a.date, b.date))
        .forEach((d, i) => { d._x = colX(y) + (i % PER_ROW) * S; d._y = baseY - Math.floor(i / PER_ROW) * S; });
    }
  }
  const topOf = y => baseY - Math.floor((models.filter(d => d.year === y).length - 1) / PER_ROW) * S;

  // on-chart labels for each step (numbers recomputed from the data, checked by check_story_numbers.py)
  function notesFor(s) {
    const yr = y => models.filter(d => d.year === y);
    if (s === 1) return [
      { y: 2012, lines: [`${yr(2012).length}`, "models in 2012"] },
      { y: 2023, lines: [`${yr(2023).length}`, "in 2023"] }];
    if (s === 2) return [
      { y: 2014, lines: [`${yr(2014).filter(d => d.sector === "Academia only").length} of ${yr(2014).length}`, "built by universities alone, 2014"] },
      { y: lastYear, lines: [`${yr(lastYear).filter(d => d.sector === "Academia only").length} of ${yr(lastYear).length}`, "in 2026 so far"], end: true }];
    if (s === 3) return [
      { y: lastYear, lines: [`${yr(lastYear).filter(d => d.country === "China").length} Chinese · ${yr(lastYear).filter(d => d.country === "US").length} US`, `of ${yr(lastYear).length} models in 2026 so far`], end: true }];
    return [];
  }
  function drawNotes(s) {
    const notes = notesFor(s);
    const g = gNote.selectAll("g.hd-note").data(notes, d => s + "-" + d.y).join(
      en => { const g = en.append("g").attr("class", "hd-note").style("opacity", 0);
        g.transition().delay(reduce ? 0 : 700).duration(reduce ? 0 : 400).style("opacity", 1); return g; },
      up => up,
      ex => ex.transition().duration(reduce ? 0 : 200).style("opacity", 0).remove());
    g.each(function (d) {
      const sel = d3.select(this); sel.selectAll("*").remove();
      const x = colX(d.y) + colW / 2, anchor = d.end ? "end" : "start", dx = d.end ? 6 : -6;
      // labels sit above the tallest column they run over, so they never cover dots
      const span = d.end ? d3.range(d.y - 3, d.y + 1) : d3.range(d.y, d.y + 4);
      const top = d3.min(span.filter(y => years.includes(y)), topOf);
      sel.append("line").attr("x1", x).attr("x2", x).attr("y1", topOf(d.y) - 8).attr("y2", top - 30);
      sel.append("text").attr("class", "hd-big").attr("x", x + dx).attr("y", top - 58).attr("text-anchor", anchor).text(d.lines[0]);
      sel.append("text").attr("class", "hd-small").attr("x", x + dx).attr("y", top - 38).attr("text-anchor", anchor).text(d.lines[1]);
    });
  }

  // the key always says what one dot is; once dots are colored it also says what each color means
  function drawLegend(enc) {
    const dot = `<span class="hd-key"><i style="background:${NEUTRAL}"></i>1 dot = 1 notable AI model (${models.length} in all)</span>`;
    if (!enc) { legend.html(dot); return; }
    const E = ENC[enc], counts = d3.rollup(models, v => v.length, d => d[E.field]);
    legend.html(`<span class="hd-key">1 dot = 1 model · color = ${enc === "sector" ? "who built it" : "country"}:</span>` +
      E.keys.map(k => `<span><i style="background:${E.color[k]}"></i>${E.names[k]} <b>${counts.get(k) || 0}</b></span>`).join(""));
  }

  function setStep(s) {
    if (s === current) return;
    const first = current < 0;
    current = s;
    const enc = s === 2 ? "sector" : s >= 3 ? "country" : null;
    if (s >= 1) columns(enc);
    const pos = d => s >= 1 ? [d._x, d._y] : [d._cx, d._cy];
    const fill = d => isMs(d) ? MS_COLOR : enc ? ENC[enc].color[d[ENC[enc].field]] : NEUTRAL;
    svg.attr("aria-label", `${models.length} notable AI models, one dot each` + (s >= 1 ? ", in a column per year" : "") +
      (enc ? `, colored by ${enc}` : "") + ".");
    if (reduce) {
      dots.interrupt().attr("cx", d => pos(d)[0]).attr("cy", d => pos(d)[1]).attr("fill", fill).style("opacity", opacityOf);
    } else if (first) {
      // drift in from slightly lower and scattered
      dots.attr("cy", d => pos(d)[1] + 40 + Math.abs(d._cx - W / 2) * 0.1)
        .transition().delay((d, i) => (i % 97) * 9).duration(1100).ease(d3.easeCubicOut)
        .attr("cx", d => pos(d)[0]).attr("cy", d => pos(d)[1]).attr("fill", fill).style("opacity", opacityOf);
    } else {
      dots.interrupt().style("opacity", opacityOf).transition().duration(1000).ease(d3.easeCubicInOut)
        .delay(d => s === 1 && enc === null ? Math.random() * 300 : (d.year - years[0]) * 25)
        .attr("cx", d => pos(d)[0]).attr("cy", d => pos(d)[1]).attr("fill", fill);
    }
    gYears.transition().duration(reduce ? 0 : 500).style("opacity", s >= 1 ? 1 : 0);
    drawNotes(hl ? -1 : s);
    drawLegend(enc);
    drawMilestones();
  }

  // ---------- milestone highlight ----------
  function drawMilestones() {
    const on = hl && current >= 1;            // labels only once the dots sit in year columns
    const byYear = d3.groups(on ? models.filter(d => d._ms) : [], d => d.year);
    const g = gMs.selectAll("g.hd-ms-year").data(byYear, d => d[0]).join(
      en => { const g = en.append("g").attr("class", "hd-ms-year").style("opacity", 0);
        g.transition().delay(reduce ? 0 : 900).duration(reduce ? 0 : 350).style("opacity", 1); return g; },
      up => up,
      ex => ex.transition().duration(reduce ? 0 : 150).style("opacity", 0).remove());
    g.each(function ([y, ms]) {
      const sel = d3.select(this); sel.selectAll("*").remove();
      const x = colX(y) + colW / 2, top = topOf(y) - 10;
      const lines = ms.sort((a, b) => d3.ascending(a.date, b.date)).map(d => d._ms.label);
      sel.append("line").attr("x1", x).attr("x2", x).attr("y1", top).attr("y2", top - 8);
      lines.forEach((t, i) => sel.append("text").attr("x", x).attr("y", top - 13 - (lines.length - 1 - i) * 13)
        .attr("text-anchor", "middle").text(t));
    });
    // bring milestone dots to the front so they sit on top of their neighbours
    if (hl) dots.filter(d => d._ms).raise();
    gMs.raise();
  }
  function setHighlight(on) {
    hl = on;
    msBtn.attr("aria-pressed", on).classed("on", on);
    const enc = current === 2 ? "sector" : current >= 3 ? "country" : null;
    const base = d => enc ? ENC[enc].color[d[ENC[enc].field]] : NEUTRAL;
    dots.interrupt().transition().duration(reduce ? 0 : 450)
      .attr("fill", d => isMs(d) ? MS_COLOR : base(d))
      .attr("r", d => isMs(d) ? R * 1.45 : R)
      .style("opacity", opacityOf);
    dots.classed("is-ms", d => isMs(d));
    if (current >= 1) {
      // put dots back on their column spots in case a step transition was cut short
      dots.attr("cx", d => d._x).attr("cy", d => d._y);
    }
    drawNotes(on ? -1 : current);
    drawMilestones();
    svg.attr("aria-label", svg.attr("aria-label").replace(/ Milestone models highlighted\.$/, "") +
      (on ? " Milestone models highlighted." : ""));
  }
  msBtn.on("click", () => setHighlight(!hl));

  function showTip(e, d) {
    const r = root.getBoundingClientRect();
    const labs = d.orgs.slice(0, 3).join(", ") + (d.orgs.length > 3 ? ` +${d.orgs.length - 3} more` : "");
    tip.html(`<b>${d.name}</b><br><span class="hd-muted">${d.date} · ${labs}</span><br>` +
      `<span class="hd-muted">${ENC.sector.names[d.sector]} · ${ENC.country.names[d.country]}</span>` +
      (d._ms ? `<br><span class="hd-ms-why">\u2605 ${d._ms.why}</span>` : "")).classed("on", true);
    const tw = tip.node().offsetWidth, th = tip.node().offsetHeight;
    let left = e.clientX - r.left + 14; if (left + tw > r.width) left = e.clientX - r.left - tw - 14;
    let top = e.clientY - r.top - th - 12; if (top < 0) top = e.clientY - r.top + 16;
    left = Math.max(4 - r.left, Math.min(left, window.innerWidth - r.left - tw - 4));
    top = Math.max(4 - r.top, Math.min(top, window.innerHeight - r.top - th - 4));
    tip.style("left", left + "px").style("top", top + "px");
  }

  return { setStep, setHighlight, steps: 4 };
}
