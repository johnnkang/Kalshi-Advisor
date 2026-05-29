// Minimal stroke icons (no icon-font dependency). 20px grid, 1.6 stroke.

type P = { size?: number };
const base = (size = 20) => ({
  width: size,
  height: size,
  viewBox: "0 0 20 20",
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 1.6,
  strokeLinecap: "round" as const,
  strokeLinejoin: "round" as const,
  "aria-hidden": true,
  focusable: false,
});

export function IconPicks({ size }: P) {
  return (
    <svg {...base(size)}>
      <circle cx="10" cy="10" r="7" />
      <circle cx="10" cy="10" r="3.2" />
      <path d="M10 1.5v2M10 16.5v2M1.5 10h2M16.5 10h2" />
    </svg>
  );
}

export function IconAnalysis({ size }: P) {
  return (
    <svg {...base(size)}>
      <circle cx="8.5" cy="8.5" r="5.2" />
      <path d="M12.5 12.5 17 17" />
    </svg>
  );
}

export function IconTrack({ size }: P) {
  return (
    <svg {...base(size)}>
      <path d="M3 16V4M3 16h14" />
      <path d="M6 13l3.2-3.6 2.4 2 3.6-4.8" />
    </svg>
  );
}

export function IconBolt({ size }: P) {
  return (
    <svg {...base(size)}>
      <path d="M11 1.5 4 11h5l-1 7.5L15 9h-5l1-7.5Z" />
    </svg>
  );
}
