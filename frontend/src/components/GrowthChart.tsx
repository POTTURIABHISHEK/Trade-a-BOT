/*
GrowthChart.tsx

WHAT IT DOES : Draws a share's month-end price and NIFTY's on one chart, both set to 100 at the start, with a
               legend, labels at the line ends and a hover readout.
WHY NEEDED   : "Did this share do better than simply holding the index?" is easiest to see as two lines.
CHANGE IT    : when you want the chart to look different. Colours are --series-share and --series-index in
               styles/components.css.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Draws only the points it is given; a missing NIFTY value leaves a gap, never a guess.
*/
import { useEffect, useRef, useState } from "react";

type Point = [string, number, number | null];

const HEIGHT = 260;
const PAD = { left: 46, right: 74, top: 14, bottom: 28 };

function niceSteps(low: number, high: number, wanted = 5): number[] {
  const raw = (high - low) / wanted;
  const power = 10 ** Math.floor(Math.log10(raw));
  const step = ([1, 2, 2.5, 5, 10].find((m) => m * power >= raw) ?? 10) * power;
  const out: number[] = [];
  for (let v = Math.ceil(low / step) * step; v <= high + 1e-9; v += step) out.push(Math.round(v * 100) / 100);
  return out;
}

function path(points: Point[], x: (i: number) => number, y: (v: number) => number, pick: 1 | 2): string {
  let d = "";
  let pen = false;
  points.forEach((p, i) => {
    const v = p[pick];
    if (v === null) {
      pen = false;
      return;
    }
    d += `${pen ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`;
    pen = true;
  });
  return d;
}

export function GrowthChart({ points, shareName }: { points: Point[]; shareName: string }) {
  const box = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(720);
  const [hover, setHover] = useState<number | null>(null);

  useEffect(() => {
    const element = box.current;
    if (!element || typeof ResizeObserver === "undefined") return;
    const watch = new ResizeObserver(([entry]) => entry && setWidth(Math.max(300, entry.contentRect.width)));
    watch.observe(element);
    return () => watch.disconnect();
  }, []);

  if (points.length < 2) return <p className="note">Too few saved months to draw a chart.</p>;

  const times = points.map((p) => Date.parse(p[0]));
  const first = times[0]!;
  const last = times[times.length - 1]!;
  const values = points.flatMap((p) => (p[2] === null ? [p[1]] : [p[1], p[2]]));
  const low = Math.min(...values, 100);
  const high = Math.max(...values, 100);
  const room = (high - low) * 0.06 || 5;
  const ticks = niceSteps(low - room, high + room);
  const yLow = Math.min(ticks[0] ?? low, low - room);
  const yHigh = Math.max(ticks[ticks.length - 1] ?? high, high + room);
  const plotW = width - PAD.left - PAD.right;
  const plotH = HEIGHT - PAD.top - PAD.bottom;
  const x = (i: number) => PAD.left + ((times[i]! - first) / (last - first || 1)) * plotW;
  const y = (v: number) => PAD.top + (1 - (v - yLow) / (yHigh - yLow)) * plotH;

  const firstYear = new Date(first).getUTCFullYear() + 1;
  const lastYear = new Date(last).getUTCFullYear();
  const every = Math.ceil((lastYear - firstYear + 1) / Math.max(2, Math.floor(plotW / 70)));
  const years: number[] = [];
  for (let year = firstYear; year <= lastYear; year += every) years.push(year);

  const end = points[points.length - 1]!;
  const lastIndex = [...points].reverse().find((p) => p[2] !== null);
  let shareLabelY = y(end[1]);
  let indexLabelY = lastIndex ? y(lastIndex[2]!) : null;
  if (indexLabelY !== null && Math.abs(shareLabelY - indexLabelY) < 14) {
    const shift = (14 - Math.abs(shareLabelY - indexLabelY)) / 2;
    if (shareLabelY < indexLabelY) [shareLabelY, indexLabelY] = [shareLabelY - shift, indexLabelY + shift];
    else [shareLabelY, indexLabelY] = [shareLabelY + shift, indexLabelY - shift];
  }

  const move = (clientX: number, left: number) => {
    const at = clientX - left;
    let best = 0;
    points.forEach((_p, i) => {
      if (Math.abs(x(i) - at) < Math.abs(x(best) - at)) best = i;
    });
    setHover(best);
  };
  const shown = hover === null ? null : points[hover]!;
  const month = (iso: string) => new Date(iso).toLocaleDateString("en-IN", { month: "short", year: "numeric" });

  return (
    <div className="growth-chart" ref={box}>
      <div className="chart-legend" aria-hidden="true">
        <span>
          <i className="swatch share" />
          {shareName}
        </span>
        <span>
          <i className="swatch index" />
          NIFTY 50
        </span>
        <span className="note">Both 100 at {month(points[0]![0])}. Price only, no dividends.</span>
      </div>
      <svg
        width={width}
        height={HEIGHT}
        role="img"
        aria-label={`${shareName} grew from 100 to ${end[1].toFixed(0)} from ${month(points[0]![0])} to ${month(end[0])}; NIFTY 50 to ${lastIndex ? lastIndex[2]!.toFixed(0) : "not known"}.`}
        onPointerMove={(e) => move(e.clientX, e.currentTarget.getBoundingClientRect().left)}
        onPointerLeave={() => setHover(null)}
      >
        {ticks.map((t) => (
          <g key={t}>
            <line className="grid" x1={PAD.left} x2={width - PAD.right} y1={y(t)} y2={y(t)} />
            <text className="axis" x={PAD.left - 8} y={y(t) + 4} textAnchor="end">
              {t}
            </text>
          </g>
        ))}
        <line className="grid base" x1={PAD.left} x2={width - PAD.right} y1={y(100)} y2={y(100)} />
        {years.map((year) => {
          const at = PAD.left + ((Date.UTC(year, 0, 1) - first) / (last - first || 1)) * plotW;
          return (
            <text key={year} className="axis" x={at} y={HEIGHT - 8} textAnchor="middle">
              {year}
            </text>
          );
        })}
        <path className="line index" d={path(points, x, y, 2)} />
        <path className="line share" d={path(points, x, y, 1)} />
        <text className="end-label" x={width - PAD.right + 8} y={shareLabelY + 4}>
          {end[1].toFixed(0)}
        </text>
        {lastIndex && indexLabelY !== null && (
          <text className="end-label soft" x={width - PAD.right + 8} y={indexLabelY + 4}>
            {lastIndex[2]!.toFixed(0)} NIFTY
          </text>
        )}
        {shown && hover !== null && (
          <g>
            <line className="crosshair" x1={x(hover)} x2={x(hover)} y1={PAD.top} y2={HEIGHT - PAD.bottom} />
            <circle className="dot share" cx={x(hover)} cy={y(shown[1])} r={4.5} />
            {shown[2] !== null && <circle className="dot index" cx={x(hover)} cy={y(shown[2])} r={4.5} />}
          </g>
        )}
      </svg>
      {shown && hover !== null && (
        <div
          className="chart-tip"
          style={{ left: Math.min(Math.max(x(hover) + 12, 0), width - 170), top: PAD.top }}
          role="status"
        >
          <strong>{month(shown[0])}</strong>
          <span>
            <i className="swatch share" />
            {shareName} {shown[1].toFixed(1)}
          </span>
          <span>
            <i className="swatch index" />
            NIFTY {shown[2] === null ? "not known" : shown[2].toFixed(1)}
          </span>
        </div>
      )}
    </div>
  );
}
