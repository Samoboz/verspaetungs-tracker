const byId = (id) => document.getElementById(id);
const number = (value) => (value === null ? "–" : value.toLocaleString("de-DE"));
const percent = (value) => (value === null ? "–" : `${number(value)} %`);
const moment = (value) =>
  new Date(value).toLocaleString("de-DE", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function fillTable(id, rows) {
  byId(id).replaceChildren(
    ...rows.map((cells) => {
      const row = element("tr");
      row.append(...cells.map((cell) => element("td", "", cell)));
      return row;
    }),
  );
}

function drawChart(hours) {
  const highest = Math.max(1, ...hours.map((hour) => hour.average_delay ?? 0));
  byId("chart").replaceChildren(
    ...hours.map((hour) => {
      const delay = hour.average_delay ?? 0;
      const text = `${hour.hour} Uhr: Ø ${number(hour.average_delay)} Minuten, ${percent(hour.punctual_percent)} pünktlich, ${hour.count} Abfahrten`;
      const column = element("div", "column");
      column.tabIndex = 0;
      column.setAttribute("aria-label", text);
      const plot = element("div", "plot");
      const bar = element("div", "bar");
      bar.style.height = `${(delay / highest) * 85}%`;
      if (delay === highest) plot.append(element("span", "value", number(delay)));
      plot.append(bar);
      column.append(plot, element("span", "label", String(hour.hour)));
      const show = () => (byId("tooltip").textContent = text);
      column.addEventListener("mouseenter", show);
      column.addEventListener("focus", show);
      return column;
    }),
  );
}

function render(stats) {
  byId("station").textContent = `Abfahrten in ${stats.station}`;
  byId("demo").hidden = !stats.demo;
  byId("period").textContent = stats.first
    ? `${moment(stats.first)} bis ${moment(stats.last)}`
    : "Noch keine abgeschlossenen Abfahrten gespeichert.";
  byId("count").textContent = number(stats.total.count);
  byId("punctual").textContent = percent(stats.total.punctual_percent);
  byId("average").textContent =
    stats.total.average_delay === null ? "–" : `${number(stats.total.average_delay)} min`;
  byId("cancelled").textContent = number(stats.total.cancelled);
  drawChart(stats.hours);
  fillTable("hours", stats.hours.map((hour) => [
    `${hour.hour} Uhr`, number(hour.count), number(hour.average_delay), percent(hour.punctual_percent),
  ]));
  fillTable("lines", stats.lines.map((line) => [
    line.line, number(line.count), number(line.average_delay), percent(line.punctual_percent), number(line.cancelled),
  ]));
  fillTable("latest", stats.latest.map((entry) => [
    moment(entry.planned), entry.line, entry.destination, entry.cancelled ? "Ausfall" : `+${entry.delay} min`,
  ]));
}

async function load() {
  try {
    const response = await fetch("api/stats");
    if (!response.ok) throw new Error(response.status);
    render(await response.json());
    byId("status").hidden = true;
  } catch {
    byId("status").textContent = "Die Daten konnten nicht geladen werden.";
    byId("status").hidden = false;
  }
}

load();
setInterval(load, 60000);
