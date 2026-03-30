"use client";

import React, { useState, useMemo } from "react";
import {
  Send,
  Eye,
  MousePointerClick,
  MessageSquare,
  AlertTriangle,
  ArrowDown,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { StatsCard } from "@/components/ui/stats-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { mockCampaigns, mockDailyVolume, mockStepStats } from "@/lib/mock-data";
import { Campaign } from "@/lib/types";
import { formatNumber } from "@/lib/utils";

export default function AnalyticsPage() {
  const [selectedCampaignId, setSelectedCampaignId] = useState<string>(
    mockCampaigns[0].id
  );

  const campaign: Campaign = useMemo(
    () =>
      mockCampaigns.find((c) => c.id === selectedCampaignId) || mockCampaigns[0],
    [selectedCampaignId]
  );

  const stats = campaign.stats;

  const funnelData = [
    { name: "Sent", value: stats.total_sent, fill: "#3b82f6" },
    { name: "Opened", value: stats.total_opened, fill: "#f59e0b" },
    { name: "Clicked", value: stats.total_clicked, fill: "#8b5cf6" },
    { name: "Replied", value: stats.total_replied, fill: "#10b981" },
  ];

  const stepStats = mockStepStats;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-50">Analytics</h1>
          <p className="mt-1 text-slate-400">
            Deep dive into campaign performance
          </p>
        </div>
        <select
          value={selectedCampaignId}
          onChange={(e) => setSelectedCampaignId(e.target.value)}
          className="h-10 w-full rounded-lg border border-slate-700 bg-slate-800 px-3 text-sm text-slate-300 focus:border-blue-500 focus:outline-none sm:w-72"
        >
          {mockCampaigns.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      </div>

      {/* Stats cards */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
        <StatsCard
          title="Sent"
          value={formatNumber(stats.total_sent)}
          icon={Send}
          iconColor="text-blue-400"
        />
        <StatsCard
          title="Opened"
          value={`${(stats.open_rate * 100).toFixed(1)}%`}
          icon={Eye}
          iconColor="text-amber-400"
        />
        <StatsCard
          title="Clicked"
          value={`${(stats.click_rate * 100).toFixed(1)}%`}
          icon={MousePointerClick}
          iconColor="text-purple-400"
        />
        <StatsCard
          title="Replied"
          value={`${(stats.reply_rate * 100).toFixed(1)}%`}
          icon={MessageSquare}
          iconColor="text-emerald-400"
        />
        <StatsCard
          title="Bounced"
          value={`${(stats.bounce_rate * 100).toFixed(1)}%`}
          icon={AlertTriangle}
          iconColor="text-red-400"
        />
      </div>

      {/* Charts row */}
      <div className="grid gap-6 xl:grid-cols-2">
        {/* Funnel */}
        <Card>
          <CardHeader>
            <CardTitle>Conversion Funnel</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {funnelData.map((item, idx) => {
                const maxVal = funnelData[0].value || 1;
                const pct = ((item.value / maxVal) * 100).toFixed(1);
                const convRate =
                  idx > 0
                    ? ((item.value / (funnelData[idx - 1].value || 1)) * 100).toFixed(1)
                    : "100.0";
                return (
                  <div key={item.name}>
                    {idx > 0 && (
                      <div className="flex items-center justify-center py-1 text-xs text-slate-500">
                        <ArrowDown className="mr-1 h-3 w-3" />
                        {convRate}% conversion
                      </div>
                    )}
                    <div className="flex items-center gap-3">
                      <span className="w-16 text-right text-sm text-slate-400">
                        {item.name}
                      </span>
                      <div className="flex-1">
                        <div className="relative h-10 w-full overflow-hidden rounded-lg bg-slate-700/50">
                          <div
                            className="absolute inset-y-0 left-0 rounded-lg transition-all duration-500"
                            style={{
                              width: `${pct}%`,
                              backgroundColor: item.fill,
                              opacity: 0.8,
                            }}
                          />
                          <div className="absolute inset-0 flex items-center justify-center text-sm font-semibold text-white">
                            {formatNumber(item.value)} ({pct}%)
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>

        {/* Daily Volume */}
        <Card>
          <CardHeader>
            <CardTitle>Daily Volume</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={mockDailyVolume}>
                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#334155"
                    vertical={false}
                  />
                  <XAxis
                    dataKey="date"
                    stroke="#64748b"
                    fontSize={11}
                    tickLine={false}
                    axisLine={false}
                    tickFormatter={(v) => {
                      const d = new Date(v);
                      return `${d.getMonth() + 1}/${d.getDate()}`;
                    }}
                  />
                  <YAxis
                    stroke="#64748b"
                    fontSize={11}
                    tickLine={false}
                    axisLine={false}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#1e293b",
                      border: "1px solid #334155",
                      borderRadius: "8px",
                      fontSize: "13px",
                    }}
                    labelStyle={{ color: "#f8fafc" }}
                  />
                  <Legend wrapperStyle={{ fontSize: "13px" }} />
                  <Bar dataKey="sent" fill="#3b82f6" radius={[4, 4, 0, 0]} name="Sent" />
                  <Bar dataKey="opened" fill="#f59e0b" radius={[4, 4, 0, 0]} name="Opened" />
                  <Bar dataKey="clicked" fill="#8b5cf6" radius={[4, 4, 0, 0]} name="Clicked" />
                  <Bar dataKey="replied" fill="#10b981" radius={[4, 4, 0, 0]} name="Replied" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* A/B Comparison Table */}
      <Card>
        <CardHeader>
          <CardTitle>A/B Test Comparison by Step</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-700/50">
                  <th className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Step
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Variant
                  </th>
                  <th className="px-4 py-3 text-right text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Sent
                  </th>
                  <th className="px-4 py-3 text-right text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Open Rate
                  </th>
                  <th className="px-4 py-3 text-right text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Click Rate
                  </th>
                  <th className="px-4 py-3 text-right text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Reply Rate
                  </th>
                  <th className="px-4 py-3 text-center text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Winner
                  </th>
                </tr>
              </thead>
              <tbody>
                {stepStats.map((step) => {
                  const a = step.variant_a;
                  const b = step.variant_b;
                  const aWins = b ? a.open_rate >= b.open_rate : true;

                  return (
                    <React.Fragment key={step.step_id}>
                      {/* Variant A */}
                      <tr className="border-b border-slate-700/30">
                        <td className="px-4 py-3 text-slate-200" rowSpan={b ? 2 : 1}>
                          Step {step.step_number}
                        </td>
                        <td className="px-4 py-3">
                          <Badge variant="info">A</Badge>
                        </td>
                        <td className="px-4 py-3 text-right text-slate-300">
                          {a.sent}
                        </td>
                        <td className="px-4 py-3 text-right text-slate-300">
                          {(a.open_rate * 100).toFixed(1)}%
                        </td>
                        <td className="px-4 py-3 text-right text-slate-300">
                          {(a.click_rate * 100).toFixed(1)}%
                        </td>
                        <td className="px-4 py-3 text-right text-slate-300">
                          {(a.reply_rate * 100).toFixed(1)}%
                        </td>
                        <td className="px-4 py-3 text-center">
                          {aWins && (
                            <Badge variant="success">Winner</Badge>
                          )}
                        </td>
                      </tr>
                      {/* Variant B */}
                      {b && (
                        <tr className="border-b border-slate-700/30">
                          <td className="px-4 py-3">
                            <Badge variant="purple">B</Badge>
                          </td>
                          <td className="px-4 py-3 text-right text-slate-300">
                            {b.sent}
                          </td>
                          <td className="px-4 py-3 text-right text-slate-300">
                            {(b.open_rate * 100).toFixed(1)}%
                          </td>
                          <td className="px-4 py-3 text-right text-slate-300">
                            {(b.click_rate * 100).toFixed(1)}%
                          </td>
                          <td className="px-4 py-3 text-right text-slate-300">
                            {(b.reply_rate * 100).toFixed(1)}%
                          </td>
                          <td className="px-4 py-3 text-center">
                            {!aWins && (
                              <Badge variant="success">Winner</Badge>
                            )}
                          </td>
                        </tr>
                      )}
                    </React.Fragment>
                  );
                })}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {/* Lead Engagement Timeline */}
      <Card>
        <CardHeader>
          <CardTitle>Lead Engagement Timeline</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[
              {
                lead: "Sarah Chen",
                company: "TechCorp",
                events: [
                  { type: "sent", step: 1, date: "Mar 15" },
                  { type: "opened", step: 1, date: "Mar 15" },
                  { type: "clicked", step: 1, date: "Mar 16" },
                  { type: "sent", step: 2, date: "Mar 18" },
                  { type: "opened", step: 2, date: "Mar 18" },
                  { type: "replied", step: 2, date: "Mar 19" },
                ],
              },
              {
                lead: "James Wright",
                company: "Acme Inc",
                events: [
                  { type: "sent", step: 1, date: "Mar 15" },
                  { type: "opened", step: 1, date: "Mar 16" },
                  { type: "sent", step: 2, date: "Mar 18" },
                  { type: "bounced", step: 2, date: "Mar 18" },
                ],
              },
              {
                lead: "Priya Patel",
                company: "Cloud Nine",
                events: [
                  { type: "sent", step: 1, date: "Mar 16" },
                  { type: "opened", step: 1, date: "Mar 16" },
                  { type: "sent", step: 2, date: "Mar 19" },
                  { type: "opened", step: 2, date: "Mar 20" },
                  { type: "clicked", step: 2, date: "Mar 20" },
                  { type: "replied", step: 2, date: "Mar 21" },
                ],
              },
              {
                lead: "Maria Garcia",
                company: "Innovate Co",
                events: [
                  { type: "sent", step: 1, date: "Mar 17" },
                  { type: "opened", step: 1, date: "Mar 17" },
                  { type: "clicked", step: 1, date: "Mar 17" },
                  { type: "sent", step: 2, date: "Mar 20" },
                  { type: "opened", step: 2, date: "Mar 21" },
                ],
              },
            ].map((item, idx) => (
              <div
                key={idx}
                className="flex items-center gap-4 rounded-lg border border-slate-700/30 bg-slate-800/30 p-3"
              >
                <div className="min-w-[140px]">
                  <p className="text-sm font-medium text-slate-200">
                    {item.lead}
                  </p>
                  <p className="text-xs text-slate-500">{item.company}</p>
                </div>
                <div className="flex flex-wrap items-center gap-1.5">
                  {item.events.map((ev, evIdx) => (
                    <span
                      key={evIdx}
                      className={`inline-flex items-center rounded-full px-2 py-0.5 text-[10px] font-medium ${
                        ev.type === "sent"
                          ? "bg-blue-500/15 text-blue-400"
                          : ev.type === "opened"
                          ? "bg-amber-500/15 text-amber-400"
                          : ev.type === "clicked"
                          ? "bg-purple-500/15 text-purple-400"
                          : ev.type === "replied"
                          ? "bg-emerald-500/15 text-emerald-400"
                          : "bg-red-500/15 text-red-400"
                      }`}
                    >
                      S{ev.step} {ev.type} {ev.date}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
