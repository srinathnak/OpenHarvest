"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const fmt = new Intl.NumberFormat("en");
  const n = x => fmt.format(x);
  const percent = (x, total, digits = 2) => total ? (100 * x / total).toFixed(digits) + "%" : "N/A";
  const el = (tag, text, className) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  };
  const sum = object => Object.values(object).reduce((a, b) => a + b, 0);
  const names = {"5530":"LCU — local currency","5531":"SLC — standard local currency","5532":"USD — US dollars"};
  const data = window.OPENHARVEST_DATA;
  try {
    const b = data.baseline, r = data.review, c = r.slc_candidate_context;
    if (!r.snapshot_match || !r.baseline_reconciled ||
        sum(b.elements) !== b.records || sum(r.price_records_by_element) !== r.price_records ||
        sum(r.sign_counts) !== r.nonpositive_candidates ||
        sum(r.candidates_by_year) !== r.nonpositive_candidates ||
        sum(c.paired_status_counts) !== c.unique_complete_slc_candidate_keys ||
        !/^[0-9a-f]{64}$/.test(b.archive_sha256)) throw Error("Unreconciled data");
    function card(parent, value, label, className) {
      const item = el("div", undefined, className);
      item.append(el("strong", value), el("span", label));
      parent.append(item);
    }
    const overview = $("overview");
    card(overview, n(b.records), "Observations audited", "metric");
    card(overview, n(b.distinct_area_codes), "Distinct area codes", "metric");
    card(overview, n(b.distinct_item_codes), "Distinct item codes", "metric");
    card(overview, b.first_year + "–" + b.last_year, "Historical coverage", "metric");
    overview.hidden = false;
    $("finding-text").textContent = n(r.sign_counts.zero) + " zero prices and " + n(r.sign_counts.negative) +
      " negative prices were identified among " + n(r.price_records) + " price records. " +
      n(c.paired_status_counts["LCU:positive|USD:positive"] || 0) +
      " unique SLC candidate keys had positive counterparts in both other currency elements.";
    const matches = $("matches");
    card(matches, n(c.counterpart_status_by_element["5530"].positive || 0) + " positive", "LCU counterparts", "match");
    card(matches, n(r.sign_counts.zero) + " zero", "SLC candidates in this audit", "match warning");
    card(matches, n(c.counterpart_status_by_element["5532"].positive || 0) + " positive", "USD counterparts", "match");
    matches.hidden = false;
    function elements() {
      $("elements").replaceChildren();
      for (const [code, count] of Object.entries(r.price_records_by_element)) {
        const candidates = sum(r.candidate_signs_by_element[code] || {});
        if ($("element-filter").value === "flagged" && candidates === 0) continue;
        const tr = el("tr"), th = el("th", names[code] || code);
        th.scope = "row";
        tr.append(th, el("td", n(count)), el("td", n(candidates)), el("td", percent(candidates,count,4)));
        $("elements").append(tr);
      }
    }
    function years() {
      const root = $("years");
      root.replaceChildren();
      const observed = Object.keys(r.candidates_by_year).map(Number);
      const first = Math.min(...observed), last = Math.max(...observed);
      const max = Math.max(...Object.values(r.candidates_by_year),1);
      if (!observed.length) { root.append(el("p","No candidates.")); return; }
      for (let year=first; year<=last; year++) {
        const count = r.candidates_by_year[String(year)] || 0;
        const share = $("year-mode").value === "share";
        const bar = el("div",undefined,"bar-row"), track = el("div",undefined,"track");
        track.setAttribute("aria-hidden","true");
        const fill=el("div",undefined,"fill");
        fill.style.width=(100*count/(share ? r.nonpositive_candidates : max))+"%";
        track.append(fill);
        bar.append(el("span",String(year)),track,el("span",share?percent(count,r.nonpositive_candidates,1):n(count),"bar-value"));
        root.append(bar);
      }
    }
    for (const [flag, counts] of Object.entries(r.candidate_signs_by_flag)) {
      const tr=el("tr"),th=el("th",flag);th.scope="row";
      tr.append(th,el("td",n(counts.zero||0)),el("td",n(counts.negative||0)));$("flags").append(tr);
    }
    $("element-filter").disabled=false; $("year-mode").disabled=false;
    $("element-filter").addEventListener("change",elements);
    $("year-mode").addEventListener("change",years);
    elements();years();
    const dateFormat = new Intl.DateTimeFormat("en-GB", {day:"numeric",month:"long",year:"numeric",timeZone:"UTC"});
    $("revision").textContent=dateFormat.format(new Date(data.provenance.catalogue_revision.slice(0,10)+"T00:00:00Z"));
    $("verified-date").textContent=dateFormat.format(new Date(data.provenance.retrieved_utc));
    $("fingerprint").textContent=b.archive_sha256;
    $("verified").textContent="Original dataset fingerprint matched";
    $("copy-hash").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(b.archive_sha256);
        $("copy-status").textContent="Copied";
      } catch {
        const range=document.createRange();
        range.selectNodeContents($("fingerprint"));
        const selection=window.getSelection();
        if (selection) { selection.removeAllRanges(); selection.addRange(range); }
        $("copy-status").textContent="Select and copy the checksum manually.";
      }
    });
    $("verification-content").hidden=false;
    $("verification-unavailable").hidden=true;
  } catch (error) {
    $("load-error").hidden=false;
    $("element-filter").disabled=true;
    $("year-mode").disabled=true;
    $("overview").hidden=true;
    $("matches").hidden=true;
    $("verification-content").hidden=true;
    $("verification-unavailable").hidden=false;
    for(const id of ["finding-text","elements","years","flags","revision","verified-date","fingerprint","verified"]) $(id).replaceChildren();
  }
})();
