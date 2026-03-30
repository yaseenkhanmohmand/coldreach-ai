"use client";

import React from "react";
import {
  Users,
  Send,
  Mail,
  TrendingUp,
  MessageSquare,
  Eye,
  Zap,
  UserPlus,
} from "lucide-react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { StatsCard } from "@/components/ui/stats-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  mockDashboardStats,
  mockPerformanceData,
  mockActivityFeed,
} from "@/lib/mock-data";
import { formatNumber, formatRelativeTime } from "@/lib/utils";

const activityIconMap = {
  email_sent: Mail,
  email_opened: Eye,
  reply_received: MessageSquare,
  lead_added: UserPlus,
  campaign_started: Zap,
};

const activityColorMap = {
  email_sent: "text-blue-400 bg-blue-400/10",
  email_opened: "text-amber-400 bg-amber-400/10",
  reply_received: "text-emerald-400 bg-emerald-400/10",
  lead_added: "text-purple-400 bg-purple-400/10",
  campaign_started: "text-cyan-400 bg-cyan-400/10",
};

export default function DashboardPage() {
  const stats = mockDashboardStats;

  return (
    <div className="space-y-6">
      {/* Page header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-50">Dashboard</h1>
        <p className="mt-1 text-slate-400">
          Overview of your outreach performance
        </p>
      </div>

      {/* Stats cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatsCard
          title="Total Leads"
          value={formatNumber(stats.total_leads)}
          change={stats.leads_change}
          icon={Users}
          iconColor="text-blue-400"
        />
        <StatsCard
          title="Active Campaigns"
          value={String(stats.active_campaigns)}
          change={stats.campaigns_change}
          icon={Send}
          iconColor="text-emerald-400"
        />
        <StatsCard
          title="Emails Sent Today"
          value={formatNumber(stats.emails_sent_today)}
          change={stats.emails_change}
          icon={Mail}
          iconColor="text-amber-400"
        />
        <StatsCard
          title="Avg Open Rate"
          value={(stats.avg_open_rate * 100).toFixed(1) + "%"}
          change={stats.open_rate_change}
          icon={TrendingUp}
          iconColor="text-purple-400"
        />
      </div>

      {/* Charts and Activity */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        {/* Performance chart */}
        <Card className="xl:col-span-2">
          <CardHeader>
            <CardTitle>Campaign Performance</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={mockPerformanceData}>
                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#334155"
                    vertical={false}
                  />
                  <XAxis
                    dataKey="date"
                    stroke="#64748b"
                    fontSize={12}
                    tickLine={false}
                    axisLine={false}
                  />
                  <YAxis
                    stroke="#64748b"
                    fontSize={12}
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
                  <Legend
                    wrapperStyle={{ fontSize: "13px", color: "#94a3b8" }}
                  />
                  <Line
                    type="monotone"
                    dataKey="sent"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    dot={{ fill: "#3b82f6", r: 4 }}
                    activeDot={{ r: 6 }}
                    name="Sent"
                  />
                  <Line
                    type="monotone"
                    dataKey="opened"
                    stroke="#f59e0b"
                    strokeWidth={2}
                    dot={{ fill: "#f59e0b", r: 4 }}
                    activeDot={{ r: 6 }}
                    name="Opened"
                  />
                  <Line
                    type="monotone"
                    dataKey="replied"
                    stroke="#10b981"
                    strokeWidth={2}
                    dot={{ fill: "#10b981", r: 4 }}
                    activeDot={{ r: 6 }}
                    name="Replied"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        {/* Activity feed */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mockActivityFeed.map((item) => {
                const Icon = activityIconMap[item.type];
                const colorClass = activityColorMap[item.type];
                return (
                  <div key={item.id} className="flex items-start gap-3">
                    <div
                      className={`mt-0.5 rounded-lg p-2 ${colorClass}`}
                    >
                      <Icon className="h-4 w-4" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm text-slate-300 leading-relaxed">
                        {item.description}
                      </p>
                      <p className="mt-0.5 text-xs text-slate-500">
                        {formatRelativeTime(item.timestamp)}
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
