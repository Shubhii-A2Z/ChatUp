import { useMemo, useState } from "react";
import type { ReactCatalogComponent } from "@a2ui/react";
import { Catalog } from "@a2ui/web_core/v1_0";
import { z } from "zod";

type ChartProps = {
  chartType: "bar" | "line" | "pie";
  title?: string;
  labels: string[];
  datasets: { label: string; data: number[] }[];
};

const PALETTE = ["#2563eb", "#16a34a", "#ea580c", "#9333ea", "#0891b2", "#dc2626"];

function ChartComponent({ props }: { props: ChartProps }) {
  const { chartType = "bar", title, labels = [], datasets = [] } = props;
  const firstSeries = datasets[0]?.data ?? [];
  const maxVal = Math.max(1, ...datasets.flatMap((d) => d.data));

  if (chartType === "pie") {
    const total = firstSeries.reduce((acc, v) => acc + Math.max(0, v), 0) || 1;
    let cumulative = 0;
    const slices = firstSeries.map((val, idx) => {
      const startAngle = (cumulative / total) * 2 * Math.PI;
      cumulative += Math.max(0, val);
      const endAngle = (cumulative / total) * 2 * Math.PI;
      const x1 = 50 + 40 * Math.cos(startAngle - Math.PI / 2);
      const y1 = 50 + 40 * Math.sin(startAngle - Math.PI / 2);
      const x2 = 50 + 40 * Math.cos(endAngle - Math.PI / 2);
      const y2 = 50 + 40 * Math.sin(endAngle - Math.PI / 2);
      const largeArc = endAngle - startAngle > Math.PI ? 1 : 0;
      const d = `M 50 50 L ${x1} ${y1} A 40 40 0 ${largeArc} 1 ${x2} ${y2} Z`;
      return { d, color: PALETTE[idx % PALETTE.length], label: labels[idx] ?? `#${idx + 1}`, val };
    });

    return (
      <div style={{ padding: 12, border: "1px solid #e5e7eb", borderRadius: 8 }}>
        {title && <h4 style={{ margin: "0 0 8px" }}>{title}</h4>}
        <div style={{ display: "flex", alignItems: "center", gap: 16, flexWrap: "wrap" }}>
          <svg viewBox="0 0 100 100" width={140} height={140}>
            {slices.map((s, i) => (
              <path key={i} d={s.d} fill={s.color} />
            ))}
          </svg>
          <ul style={{ listStyle: "none", margin: 0, padding: 0, fontSize: 13 }}>
            {slices.map((s, i) => (
              <li key={i} style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 4 }}>
                <span style={{ width: 10, height: 10, background: s.color, display: "inline-block", borderRadius: 2 }} />
                <span>{s.label}: {s.val}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    );
  }

  return (
    <div style={{ padding: 12, border: "1px solid #e5e7eb", borderRadius: 8 }}>
      {title && <h4 style={{ margin: "0 0 8px" }}>{title}</h4>}
      <div style={{ display: "flex", alignItems: "flex-end", gap: 8, height: 140, paddingTop: 12 }}>
        {labels.map((label, idx) => {
          const val = firstSeries[idx] ?? 0;
          const pct = Math.max(4, Math.round((val / maxVal) * 100));
          return (
            <div key={idx} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", height: "100%", justifyContent: "flex-end" }}>
              <span style={{ fontSize: 11, marginBottom: 2 }}>{val}</span>
              <div
                style={{
                  width: "100%",
                  maxWidth: 36,
                  height: `${pct}%`,
                  background: chartType === "line" ? "#0891b2" : "#2563eb",
                  borderRadius: "4px 4px 0 0",
                }}
              />
              <span style={{ fontSize: 11, marginTop: 4, textAlign: "center" }}>{label}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

type DataTableProps = {
  title?: string;
  columns: { key: string; label: string; sortable?: boolean }[];
  rows: Record<string, unknown>[];
  searchable?: boolean;
};

function DataTableComponent({ props }: { props: DataTableProps }) {
  const { title, columns = [], rows = [], searchable = true } = props;
  const [query, setQuery] = useState("");
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [sortAsc, setSortAsc] = useState(true);

  const filteredRows = useMemo(() => {
    const q = query.trim().toLowerCase();
    const base = q
      ? rows.filter((row) =>
          columns.some((col) => String(row[col.key] ?? "").toLowerCase().includes(q)),
        )
      : rows;
    if (!sortKey) return base;
    return [...base].sort((a, b) => {
      const av = String(a[sortKey] ?? "");
      const bv = String(b[sortKey] ?? "");
      return sortAsc ? av.localeCompare(bv, undefined, { numeric: true }) : bv.localeCompare(av, undefined, { numeric: true });
    });
  }, [rows, columns, query, sortKey, sortAsc]);

  return (
    <div style={{ padding: 12, border: "1px solid #e5e7eb", borderRadius: 8, overflowX: "auto" }}>
      {title && <h4 style={{ margin: "0 0 8px" }}>{title}</h4>}
      {searchable && (
        <input
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Filter rows..."
          style={{ marginBottom: 8, padding: "4px 8px", borderRadius: 4, border: "1px solid #d1d5db", width: "100%", maxWidth: 260 }}
        />
      )}
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
        <thead>
          <tr>
            {columns.map((col) => (
              <th
                key={col.key}
                onClick={() => {
                  if (col.sortable === false) return;
                  if (sortKey === col.key) setSortAsc(!sortAsc);
                  else {
                    setSortKey(col.key);
                    setSortAsc(true);
                  }
                }}
                style={{ textAlign: "left", padding: "6px 8px", borderBottom: "1px solid #d1d5db", cursor: col.sortable === false ? "default" : "pointer" }}
              >
                {col.label} {sortKey === col.key ? (sortAsc ? "▲" : "▼") : ""}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {filteredRows.map((row, idx) => (
            <tr key={idx}>
              {columns.map((col) => (
                <td key={col.key} style={{ padding: "6px 8px", borderBottom: "1px solid #f3f4f6" }}>
                  {String(row[col.key] ?? "")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

type CalendarProps = {
  title?: string;
  view?: "month" | "week" | "day" | "agenda";
  events: { id: string; title: string; start: string; end?: string; description?: string }[];
};

function CalendarComponent({ props }: { props: CalendarProps }) {
  const { title, view = "agenda", events = [] } = props;
  return (
    <div style={{ padding: 12, border: "1px solid #e5e7eb", borderRadius: 8 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
        <h4 style={{ margin: 0 }}>{title ?? "Schedule"}</h4>
        <span style={{ fontSize: 12, color: "#6b7280", textTransform: "capitalize" }}>{view} view</span>
      </div>
      <ul style={{ listStyle: "none", margin: 0, padding: 0, display: "grid", gap: 8 }}>
        {events.map((ev) => (
          <li key={ev.id} style={{ padding: 8, background: "#f9fafb", borderRadius: 6, borderLeft: "3px solid #2563eb" }}>
            <div style={{ fontWeight: 600, fontSize: 14 }}>{ev.title}</div>
            <div style={{ fontSize: 12, color: "#4b5563" }}>
              {ev.start}
              {ev.end ? ` — ${ev.end}` : ""}
            </div>
            {ev.description && <div style={{ fontSize: 12, marginTop: 4 }}>{ev.description}</div>}
          </li>
        ))}
      </ul>
    </div>
  );
}

export const ADVANCED_CATALOG_ID = "https://chatupai.local/catalogs/advanced/v1/catalog.json";

export const advancedCatalog = new Catalog<ReactCatalogComponent>(
  ADVANCED_CATALOG_ID,
  "1.0",
  [
    { name: "Chart", schema: z.any(), component: ChartComponent } as unknown as ReactCatalogComponent,
    { name: "DataTable", schema: z.any(), component: DataTableComponent } as unknown as ReactCatalogComponent,
    { name: "Calendar", schema: z.any(), component: CalendarComponent } as unknown as ReactCatalogComponent,
  ],
);
