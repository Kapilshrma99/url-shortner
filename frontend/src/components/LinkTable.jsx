import React from "react";

export function LinkTable({ links, selectedCode, onSelect }) {
  return (
    <section className="panel">
      <h2>Managed URLs</h2>
      <table>
        <thead>
          <tr>
            <th>Short URL</th>
            <th>Destination</th>
            <th>Clicks</th>
            <th>Status</th>
            <th>Analytics</th>
          </tr>
        </thead>
        <tbody>
          {links.map((link) => (
            <tr key={link.id}>
              <td>
                <a href={link.short_url} target="_blank" rel="noreferrer">
                  {link.short_code}
                </a>
              </td>
              <td className="truncate">{link.original_url}</td>
              <td>{link.click_count}</td>
              <td>{link.is_active ? "Active" : "Disabled"}</td>
              <td>
                <button
                  type="button"
                  className={selectedCode === link.short_code ? "secondary-button active" : "secondary-button"}
                  onClick={() => onSelect(link)}
                >
                  View
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
