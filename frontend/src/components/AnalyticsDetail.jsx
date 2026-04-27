import React from "react";

export function AnalyticsDetail({ selectedLink, detail }) {
  return (
    <section className="panel">
      <h2>Per-Link Analytics</h2>
      {!selectedLink ? <p>Select a short link to view click breakdowns.</p> : null}
      {selectedLink ? (
        <div className="detail-grid">
          <div>
            <p className="eyebrow">Short Code</p>
            <h3>{selectedLink.short_code}</h3>
            <p>Total clicks: {detail.total_clicks ?? 0}</p>
          </div>
          <div>
            <p className="eyebrow">Top Countries</p>
            <ul className="simple-list">
              {(detail.countries || []).map((row) => (
                <li key={`${row.country_code}-${row.clicks}`}>
                  {row.country_code}: {row.clicks}
                </li>
              ))}
            </ul>
          </div>
          <div>
            <p className="eyebrow">Devices</p>
            <ul className="simple-list">
              {(detail.devices || []).map((row) => (
                <li key={`${row.device_type}-${row.clicks}`}>
                  {row.device_type}: {row.clicks}
                </li>
              ))}
            </ul>
          </div>
          <div>
            <p className="eyebrow">Referrers</p>
            <ul className="simple-list">
              {(detail.referrers || []).map((row) => (
                <li key={`${row.referer}-${row.clicks}`}>
                  {row.referer}: {row.clicks}
                </li>
              ))}
            </ul>
          </div>
        </div>
      ) : null}
    </section>
  );
}
