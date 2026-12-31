export const Symbols = () => (
  <svg className="symbols" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <defs>
      <symbol id="inference-eye" viewBox="0 0 24 24">
        <path d="M2 12s3.3-7 10-7 10 7 10 7-3.3 7-10 7-10-7-10-7Z" />
        <circle cx="12" cy="12" r="3" />
      </symbol>
      <symbol id="inference-lock" viewBox="0 0 24 24">
        <rect x="4.7" y="10.2" width="14.6" height="11" rx="2.3" />
        <path d="M7.5 10V7a4.5 4.5 0 0 1 9 0v3M12 14.5v2.4" />
      </symbol>
      <symbol id="inference-shield" viewBox="0 0 24 24">
        <path d="M12 2.3c3 2.2 5.7 3.4 8.2 3.7v5.3c0 4.7-4 8.2-8.2 10.3-4.2-2.1-8.2-5.6-8.2-10.3V6C6.3 5.7 9 4.5 12 2.3Z" />
        <path d="m8.5 12 2.4 2.4 4.7-5" />
      </symbol>
      <symbol id="inference-app" viewBox="0 0 24 24">
        <rect x="2.4" y="4" width="19.2" height="16" rx="2.4" />
        <path d="M2.4 9.2h19.2M6 6.6h.2m2.2 0h.2" />
      </symbol>
      <symbol id="inference-report" viewBox="0 0 24 24">
        <path d="M14 2.5H6c-1 0-1.8.9-1.8 1.8v15.4c0 1 .8 1.8 1.8 1.8h12c1 0 1.8-.8 1.8-1.8V8.3zM13.8 2.5V9h5.8M8 14.5l2.4 2.3 5.1-5.3" />
      </symbol>
      <symbol id="inference-expand" viewBox="0 0 24 24">
        <path d="M14 4h6v6m0-6-6 6M10 20H4v-6m0 6 6-6" />
      </symbol>
      <symbol id="inference-external" viewBox="0 0 24 24">
        <path d="m5 19 14-14M6.5 5H19v12.5" />
      </symbol>
      <symbol id="inference-close" viewBox="0 0 24 24">
        <path d="M5 5l14 14M19 5 5 19" />
      </symbol>
      <symbol id="inference-laptop" viewBox="0 0 160 134">
        <g stroke="var(--edge)" strokeWidth="1.55" strokeLinejoin="round" strokeLinecap="round">
          <path d="m15 82 79 29 49-28v7l-47 28q-2 1-5 0L17 90q-2-1-2-3Z" fill="var(--side)" />
          <path d="m15 82 47-28 81 29-49 29Z" fill="var(--shell)" />
          <path d="m15 82 79 30v7L17 90q-2-1-2-3Z" fill="var(--shade)" />
          <path d="m109 107 10-6m5-3 4-2" strokeWidth="1.8" />
          <g transform="matrix(1 .36 -1 .6 62 61)">
            <rect x="0" y="0" width="68" height="20" rx="1.5" fill="var(--deep)" strokeWidth="1" />
            <path
              d="M1 5h66M1 10h66M1 15h66M7 1v18m7-18v18m7-18v14m7-14v14m7-14v14m7-14v14m7-14v18m7-18v18m7-18v18"
              stroke="var(--side)"
              strokeWidth=".8"
            />
            <rect
              x="21"
              y="23"
              width="24"
              height="9"
              rx="1.4"
              fill="var(--shade)"
              stroke="var(--side)"
              strokeWidth="1"
            />
          </g>
          <path d="m62 54-6-43 4-2q2-1 5 0l70 25q4 1 4 5l5 43-4 2Z" fill="var(--side)" />
          <path d="M61 55 55 14q-.5-5 4-4l71 25q4 1 4 5l6 44Z" fill="var(--deep)" />
          <path d="m65 52-5-36 70 24 4.5 37Z" fill="var(--void)" stroke="var(--side)" strokeWidth="1" />
          <g transform="matrix(1 .35 .13 1 68 25)" fill="none">
            <path d="m1 2 4 3-4 3m9-1h10" stroke="var(--accent)" strokeWidth="2" />
            <rect x="0" y="13" width="48" height="12" rx="2.7" stroke="var(--tint)" fill="var(--tint)" />
            <path d="M5 17h28m-28 4h19" stroke="var(--edge)" strokeWidth="1.45" />
            <path d="M54 16v6m-3-3h6" stroke="var(--accent)" strokeWidth="1.8" />
          </g>
        </g>
      </symbol>
      <g id="inference-server">
        <path d="m18 49 76 25 48-25v17L94 92 18 67Z" fill="var(--side)" />
        <path d="m18 49 76 25v18L18 67Z" fill="var(--shell)" />
        <path d="m18 49 49-25 75 25-48 25Z" fill="var(--shade)" />
        <path d="m25 56 30 10v8L25 64Z" fill="var(--deep)" strokeWidth="1" />
        <path d="m31 58v7m6-5v7m6-5v7m6-5v7" stroke="var(--side)" strokeWidth="1" />
        <path d="m104 74 29-15m-29 19 29-15" strokeWidth="1.05" />
        <circle cx="72" cy="75.5" r="2" fill="var(--accent)" strokeWidth="1" />
        <circle cx="81" cy="78.5" r="2" fill="var(--accent)" strokeWidth="1" />
      </g>
      <symbol id="inference-rack" viewBox="0 0 160 134">
        <g stroke="var(--edge)" strokeWidth="1.55" strokeLinejoin="round" strokeLinecap="round">
          <use href="#inference-server" y="22" />
          <path d="m22 62 72 23 44-23v9L94 96 22 72Z" fill="var(--deep)" />
          <use href="#inference-server" y="-1" />
          <path d="m18 48 49-25 75 25-48 25Z" fill="var(--shell)" />
          <path d="m43 47 29-15 45 15-29 15Z" fill="var(--tint)" strokeWidth="1.1" />
          <path d="m63 44 26 8-1-5m1 5-10 1m17-5-24-8 10-1m-10 1 2 5" fill="none" strokeWidth="2.1" />
        </g>
      </symbol>
      <symbol id="inference-proxy" viewBox="0 0 160 134">
        <g stroke="var(--edge)" strokeWidth="1.55" strokeLinejoin="round" strokeLinecap="round">
          <path d="m20 79 63-32 57 25v10l-62 34-58-26Z" fill="var(--side)" />
          <path d="m20 79 58 26v11L20 90Z" fill="var(--shade)" />
          <path d="m20 79 63-32 57 25-62 33Z" fill="var(--shell)" />
          <path d="m44 76 63 11m-36 8 44-24" strokeWidth="1.3" fill="none" strokeDasharray="3 4" />
          <path d="m69 25 8-4 46 18v34l-8 5-46-19Z" fill="var(--side)" />
          <path d="m69 25 46 18v35L69 59Z" fill="var(--shade)" />
          <path d="m115 43 8-4M77 36l30 12m-30-6 30 12M77 48l22 9" strokeWidth="1.2" />
          <path d="m39 43 8-4 46 19v35l-8 4-46-20Z" fill="var(--side)" />
          <path d="m39 43 46 19v35L39 77Z" fill="var(--deep)" />
          <path d="m85 62 8-4" />
          <g transform="matrix(1 .42 0 1 61 60)">
            <path d="M-6 8V4a6 6 0 0 1 12 0v4" stroke="var(--accent)" strokeWidth="2.3" fill="none" />
            <rect x="-10" y="7" width="20" height="14" rx="2.4" fill="var(--accent)" stroke="none" />
            <path d="M0 12v4" strokeWidth="2" />
          </g>
          <path d="m27 88 12 5m5 2 5 2" strokeWidth="1.8" />
        </g>
      </symbol>
      <symbol id="inference-chip" viewBox="0 0 160 134">
        <g stroke="var(--edge)" strokeWidth="1.55" strokeLinejoin="round" strokeLinecap="round">
          <g transform="matrix(.87 .355 -.7 .425 73 21)">
            <g transform="translate(15 18)" fill="var(--side)" strokeWidth="2">
              <path d="M7 1v-7m12 7v-7m12 7v-7m12 7v-7m12 7v-7m12 7v-7M7 72v9m12-9v9m12-9v9m12-9v9m12-9v9m12-9v9M0 7h-8m8 12h-8m8 12h-8m8 12h-8m8 12h-8m8 12h-8M74 7h9m-9 12h9m-9 12h9m-9 12h9m-9 12h9m-9 12h9" />
              <rect width="75" height="75" rx="3" fill="var(--shade)" />
            </g>
            <path d="M8 82h75V7l6 11v75H14Z" fill="var(--side)" />
            <rect x="8" y="7" width="75" height="75" rx="3" fill="var(--shell)" strokeWidth="1.85" />
            <path d="M17 17h57v55H17Z" fill="var(--shade)" strokeWidth="1.1" />
            <path d="M18 58h44V16l7 13v42H25Z" fill="var(--side)" />
            <rect x="18" y="14" width="44" height="44" rx="2.4" fill="var(--deep)" strokeWidth="1.7" />
            <path
              d="M23 19h15v15H23zm19 0h15v15H42zM23 38h15v15H23zm19 0h15v15H42Z"
              fill="var(--accent)"
              stroke="none"
            />
            <path d="M28 19v15m5-15v15m14-15v15m5-15v15M28 38v15m5-15v15m14-15v15m5-15v15" strokeWidth=".9" />
            <path d="M18 58l7 13m37-13 7 13m14 11 6 11" />
          </g>
        </g>
      </symbol>
      <symbol id="inference-cpu" viewBox="0 0 24 24">
        <rect x="4.5" y="4.5" width="15" height="15" rx="2.4" />
        <rect x="8.5" y="8.5" width="7" height="7" rx="1" />
        <path d="M8 2v2m4-2v2m4-2v2M8 20v2m4-2v2m4-2v2M2 8h2m-2 4h2m-2 4h2m16-8h2m-2 4h2m-2 4h2" />
      </symbol>
      <symbol id="inference-stack" viewBox="0 0 24 24">
        <path d="m2 7 10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5" />
      </symbol>
      <symbol id="inference-down" viewBox="0 0 16 24">
        <path d="M8 1v21m-4-4 4 4 4-4" />
      </symbol>
      <symbol id="inference-next" viewBox="0 0 36 12" preserveAspectRatio="none">
        <path d="M1 6h34m-5-4 5 4-5 4" />
      </symbol>
      <symbol id="inference-sign" viewBox="0 0 24 24">
        <path d="M2 15c6-4 11-14 7-13-3 .8-9 18-4 17 3-1 7-13 7-7 0 3 0 5 2 3l2-2 1 2m-15 6h19m-5-13 2 2 4-5" />
      </symbol>
      <symbol id="inference-route" viewBox="0 0 24 24">
        <circle cx="4" cy="17" r="2.5" />
        <circle cx="20" cy="7" r="2.5" />
        <path d="M7 17h10a2.5 2.5 0 0 0 0-5H7a2.5 2.5 0 0 1 0-5h10" />
      </symbol>
    </defs>
  </svg>
)

export const Routes = ({ links, showEvidence, showReceipt }) => {
  // Each view uses the same request and reply coordinates as the CSS grid.
  const desktop = showEvidence ? "0 0 1000 346" : showReceipt ? "0 140 1000 300" : "0 140 1000 206"
  const mobile = showEvidence ? "0 0 360 629" : "0 88 360 541"
  return (
    <>
      <svg className="routes deskOnly" viewBox={desktop} preserveAspectRatio="none" aria-hidden="true">
        {showEvidence && (
          <>
            <g className={links.trust}>
              <path d="M685 46v5q0 11-11 11H242" />
              <polyline points="247,58 241,62 247,66" />
            </g>
            <g className={links.reports}>
              <path d="M430 140v-24q0-11-11-11H281q-11 0-11-11v-2q0-10-10-10h-18" />
              <circle cx="430" cy="140" r="3" />
              <polyline points="247,78 241,82 247,86" />
            </g>
            <g className={links.modelReport}>
              <path d="M850 140v-24q0-11-11-11H521q-11 0-11 11v22" />
              <circle cx="850" cy="140" r="3" />
              <polyline points="506,133 510,139 514,133" />
            </g>
          </>
        )}
        <g className={links.send}>
          <path d="M240 211H369" />
          <polyline points="362,206 369,211 362,216" />
        </g>
        <g className={links.reply}>
          <path d="M241 254H370" />
          <polyline points="248,249 241,254 248,259" />
        </g>
        <g className={links.routing}>
          <path d="M570 211H699" />
          <polyline points="692,206 699,211 692,216" />
        </g>
        <g className={links.returned}>
          <path d="M571 254H700" />
          <polyline points="578,249 571,254 578,259" />
        </g>
        {showReceipt && (
          <g className={links.signature}>
            <path d="M470 346v50q0 11-11 11H241" />
            <circle cx="470" cy="346" r="3" />
            <polyline points="247,403 241,407 247,411" />
          </g>
        )}
      </svg>
      <svg className="routes mobileOnly" viewBox={mobile} preserveAspectRatio="none" aria-hidden="true">
        {showEvidence && (
          <>
            <g className={links.trust}>
              <path d="M180 58v3q0 10-10 10H64q-10 0-10 10v5" />
              <polyline points="50,80 54,87 58,80" />
            </g>
            <g className={links.reports}>
              <path d="M50 350H28q-9 0-9-9v-63q0-9 9-9h17q9 0 9-8" />
              <polyline points="50,267 54,261 58,267" />
            </g>
            <g className={links.modelReport}>
              <path d="M55 481v-5q0-8-8-8H28q-9 0-9-9v-58q0-9 9-9h21" />
              <polyline points="42,388 49,392 42,396" />
            </g>
          </>
        )}
        <g className={links.send}>
          <path d="M108 260v54" />
          <polyline points="104,308 108,314 112,308" />
        </g>
        <g className={links.reply}>
          <path d="M252 315v-54" />
          <polyline points="248,267 252,261 256,267" />
        </g>
        <g className={links.routing}>
          <path d="M108 426v54" />
          <polyline points="104,474 108,480 112,474" />
        </g>
        <g className={links.returned}>
          <path d="M252 481v-54" />
          <polyline points="248,433 252,427 256,433" />
        </g>
        {showReceipt && (
          <g className={links.signature}>
            <path d="M310 350h21q9 0 9-9v-63q0-9-9-9h-16q-9 0-9-8" />
            <polyline points="302,267 306,261 310,267" />
          </g>
        )}
      </svg>
    </>
  )
}
