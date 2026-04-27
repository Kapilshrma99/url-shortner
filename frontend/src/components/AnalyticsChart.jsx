import React from "react";

import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export function AnalyticsChart({ data }) {
  return (
    <section className="panel">
      <h2>Top Short Links</h2>
      <div className="chart">
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="short_code" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="clicks" fill="#ef7d57" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
