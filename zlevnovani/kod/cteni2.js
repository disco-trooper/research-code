// Druhé, nezávislé čtení: 60 vylosovaných řad z jiného rozhraní Eurostatu (JSON), roční i měsíční, a švédský úřad.
// Spuštění ze složky zlevnovani: bun kod/cteni2.js
const API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/";
const vyber = await Bun.file("vysledky/vyber-cteni.json").json();
const pauza = () => new Promise(r => setTimeout(r, 2000));
async function cti(sada, pevne, jmeno, dvojice) {
  const q = new URLSearchParams({ format: "JSON", ...pevne });
  for (const p of new Set(dvojice.map(d => d[1]))) q.append(jmeno, p);
  for (const g of new Set(dvojice.map(d => d[0]))) q.append("geo", g);
  const r = await fetch(API + sada + "?" + q);
  if (!r.ok) throw new Error(sada + " " + r.status + " " + (await r.text()).slice(0, 300));
  const j = await r.json();
  await pauza();
  const krok = {}; let s = 1;
  for (let i = j.id.length - 1; i >= 0; i--) { krok[j.id[i]] = s; s *= j.size[i]; }
  const ix = (d, k) => j.dimension[d].category.index[k];
  const ven = {};
  for (const [g, p] of dvojice) {
    const zaklad = ix(jmeno, p) * krok[jmeno] + ix("geo", g) * krok.geo, o = {};
    for (const [t, i] of Object.entries(j.dimension.time.category.index)) {
      const v = j.value[zaklad + i * krok.time];
      if (v !== undefined && v !== null) o[t] = v;
    }
    ven[g + " " + p] = o;
  }
  return ven;
}
const ven = {
  spotrebitel: {
    rocni: await cti("prc_hicp_aind", { unit: "INX_A_AVG" }, "coicop", vyber.spotrebitel),
    mesicni: await cti("prc_hicp_midx", { unit: "I15" }, "coicop", vyber.spotrebitel) },
  vyrobce: {
    rocni: await cti("sts_inppd_a", { unit: "I21", s_adj: "NSA" }, "nace_r2", vyber.vyrobce),
    mesicni: await cti("sts_inppd_m", { unit: "I21", s_adj: "NSA" }, "nace_r2", vyber.vyrobce) } };
const SCB = "https://api.scb.se/OV0104/v1/doris/en/ssd/START/PR/PR0301/PR0301G/PPI2020A";
const meta = await (await fetch(SCB)).json(); await pauza();
const kody = meta.variables.find(v => v.code == "SPIN2015").values.filter(v => /^\d\d\.\d\d$/.test(v));
const dotaz = { query: [
  { code: "SPIN2015", selection: { filter: "item", values: kody } },
  { code: "ContentsCode", selection: { filter: "item", values: ["000004YN"] } }], response: { format: "json" } };
const r = await fetch(SCB, { method: "POST", body: JSON.stringify(dotaz) });
if (!r.ok) throw new Error("SCB " + r.status);
ven.svedsko = {};
for (const { key: [k, rok], values: [v] } of (await r.json()).data)
  if (Number.isFinite(parseFloat(v))) (ven.svedsko["C" + k.replace(".", "")] ??= {})[rok] = parseFloat(v);
await Bun.write("data/cteni2.json", JSON.stringify(ven));
console.log("řad:", Object.keys(ven.spotrebitel.rocni).length, Object.keys(ven.vyrobce.rocni).length, "Švédsko:", Object.keys(ven.svedsko).length);
