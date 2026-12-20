/* SDG 13 dashboard. Every figure shown comes from data.js, which src/build.py writes. */
(function () {
  "use strict";
  const { el, svg, lineChart, bars, choices, countryList, dates } = window.SDGKit;
  const D = window.SDG_DATA, H = D.head;
  const $ = (id) => document.getElementById(id);
  const last = (s) => s[s.length - 1];
  const tonnes = (v) => (v < 1 ? v.toFixed(2) : v.toFixed(1));
  const big = (v) => `${v >= 100 ? Math.round(v).toLocaleString("en-GB") : v.toFixed(1)} million tonnes`;
  const person = (id) => last(D.countries[id].s.person)[1];
  const THE = new Set(["USA", "GBR", "ARE", "NLD", "PHL", "MDV", "SYC", "SLB", "MHL", "COM", "CAF", "DOM", "RUS", "CYM", "TCA", "VGB", "FRO"]);
  const inText = (id) => `${THE.has(id) ? "the " : ""}${D.countries[id].name.replace(/^(.*), The$/, "the $1")}`;
  const dateOf = (day) => new Date(Date.UTC(2023, 0, day)).toLocaleDateString("en-GB", { day: "numeric", month: "long", timeZone: "UTC" });

  $("finding").replaceChildren("The average person in the United States causes as much carbon dioxide ",
    el("b", {}, `in about ${Math.round(H.usa_days)} days as the average person in Kenya does in a whole year`), ".");

  /* A year as 365 dots, one row per month */
  function year(host) {
    const root = svg("svg", { viewBox: "0 0 356 136", "aria-hidden": "true" }), dots = [];
    const lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    lengths.forEach((n, m) => {
      root.append(svg("text", { x: 0, y: 11 + m * 11 }, new Date(Date.UTC(2023, m, 1)).toLocaleDateString("en-GB", { month: "short", timeZone: "UTC" })));
      for (let d = 0; d < n; d++) { const c = svg("circle", { cx: 34 + d * 10.5, cy: 8 + m * 11, r: 3.6 }); dots.push(c); root.append(c); }
    });
    host.append(root);
    return (n, cls) => dots.forEach((c, i) => c.setAttribute("class", i < n ? cls : ""));
  }

  (function () {
    const paint = year($("guess-year")), slider = $("guess"), truth = Math.ceil(H.usa_days);
    const reset = () => { $("guess-out").textContent = dateOf(+slider.value); paint(+slider.value, "on"); $("answer").textContent = ""; };
    slider.addEventListener("input", reset);
    $("check").addEventListener("click", () => {
      paint(truth, "truth");
      $("answer").replaceChildren(Math.abs(slider.value - truth) <= 4 ? "Very close. " : `You said ${dateOf(+slider.value)}. `,
        el("b", {}, `It is ${dateOf(truth)}.`), ` The average is ${tonnes(H.usa)} tonnes a year in the United States and ${tonnes(H.kenya)} tonnes in Kenya.`);
    });
    reset();
  })();

  /* Any two countries */
  const names = Object.fromEntries(Object.entries(D.regions).map(([k, r]) => [k, r.name]));
  const fast = $("fast"), slow = $("slow");
  for (const s of [fast, slow]) countryList(s, D.countries, names, (id, c) => c.s.person && last(c.s.person)[0] === H.last && last(c.s.person)[1] > 0);
  const paint = year($("pair-year"));
  let lines, measure = "person";
  function draw() {
    const a = person(fast.value), b = person(slow.value), A = inText(fast.value), B = inText(slow.value);
    const days = (365 * b) / a, whole = Math.min(365, Math.ceil(days));
    paint(whole, "on");
    $("pair-says").replaceChildren(...(fast.value === slow.value ? ["Choose two different countries."]
      : days < 365 ? [`By `, el("b", {}, dateOf(whole)), `, the average person in ${A} has caused as much CO₂ as the average person in ${B} does all year (${tonnes(a)} against ${tonnes(b)} tonnes a year).`]
        : [`The average person in ${A} does not reach the yearly figure for ${B}. `, el("b", {}, `A whole year comes to ${Math.round((100 * a) / b)}% of it`), ` (${tonnes(a)} against ${tonnes(b)} tonnes a year).`]));
    const rows = [[fast.value, "var(--c1)"], [slow.value, "var(--c2)"]].filter((r, i, all) => !i || r[0] !== all[0][0])
      .map(([id, colour]) => ({ name: D.countries[id].name, colour, values: D.countries[id].s[measure] }));
    if (measure === "person") rows.push({ name: "World", colour: "var(--c3)", values: D.regions.WLD.s.person });
    const view = { series: rows, height: 330, from: 1970, to: H.last, format: measure === "person" ? (v) => `${tonnes(v)} t` : big,
      tick: (t) => t.toLocaleString("en-GB"), max: Math.max(...rows.flatMap((r) => r.values.map((v) => v[1]))),
      label: `${measure === "person" ? "Tonnes of CO₂ per person a year" : "Million tonnes of CO₂ a year"}: ${rows.map((r) => r.name).join(", ")}.` };
    $("unit").textContent = measure === "person" ? "Tonnes of CO₂ per person a year" : "Million tonnes of CO₂ a year for the whole country";
    if (lines) lines.update(view); else lines = lineChart($("lines"), view);
  }
  fast.value = "USA"; slow.value = "KEN";
  fast.addEventListener("change", draw); slow.addEventListener("change", draw);
  $("swap").addEventListener("click", () => { [fast.value, slow.value] = [slow.value, fast.value]; draw(); });
  $("line-tools").append(choices("Show", "measure", [["person", "Per person"], ["total", "Whole country"]], measure, (v) => { measure = v; draw(); }));
  draw();

  /* Three ways to count */
  (function () {
    const WAYS = { person: [1, (v) => `${tonnes(v)} t`, `tonnes per person in ${H.last}`], total: [2, (v) => big(v), `total in ${H.last}`],
      since: [3, (v) => `${(v / 1000).toFixed(1)} billion tonnes`, `added up from 1970 to ${H.last}`] };
    function show(way) {
      const [k, text, words] = WAYS[way];
      const rows = Object.entries(D.ranking).filter(([, r]) => r[0] >= D.smallest && r[k] !== null).sort((a, b) => b[1][k] - a[1][k]);
      bars($("ranking"), { rows: rows.slice(0, 10).map(([id, r]) => ({ name: D.countries[id].name, values: [{ value: r[k], text: text(r[k]), colour: "var(--c1)" }] })) });
      const spot = rows.findIndex(([id]) => id === "KEN");
      $("rank-says").textContent = `The ten highest countries, ${words}. Kenya is number ${spot + 1} of ${rows.length}, with ${way === "since" && rows[spot][1][k] < 1000 ? big(rows[spot][1][k]) : text(rows[spot][1][k])}.`;
    }
    $("rank-tools").append(choices("Count", "way", [["person", "Per person"], ["total", "Whole country"], ["since", "Since 1970"]], "person", show));
    show("person");
  })();

  /* People against emissions */
  (function () {
    function show(k) {
      const i = k === "now" ? 1 : 2;
      bars($("shares"), { rows: Object.entries(D.shares).sort((a, b) => b[1][0] - a[1][0]).map(([id, r]) => ({ name: names[id],
        values: [{ value: r[0], text: `${r[0].toFixed(1)}% of people`, colour: "var(--c3)" }, { value: r[i], text: `${r[i].toFixed(1)}% of CO₂`, colour: "var(--c2)" }] })) });
    }
    $("share-tools").append(choices("Emissions", "share", [["now", `In ${H.last}`], ["since", "Since 1970"]], "now", show));
    show("now");
  })();

  $("dates").textContent = dates(D.sources);
})();
