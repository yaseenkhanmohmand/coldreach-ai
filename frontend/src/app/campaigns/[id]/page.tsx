"use client";

import React, { useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  Play,
  Pause,
  Plus,
  GripVertical,
  ChevronDown,
  ChevronUp,
  Clock,
  Mail,
  Send,
  Eye,
  MousePointerClick,
  MessageSquare,
  Trash2,
  Users,
  Settings2,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge, getStatusVariant } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Modal } from "@/components/ui/modal";
import { useToast } from "@/components/ui/toast";
import { mockCampaigns, mockSequenceSteps, mockLeads } from "@/lib/mock-data";
import { SequenceStep } from "@/lib/types";
import { formatNumber } from "@/lib/utils";

export default function CampaignDetailPage({
  params,
}: {
  params: { id: string };
}) {
  const { toast } = useToast();
  const campaign = mockCampaigns.find((c) => c.id === params.id) || mockCampaigns[0];
  const [steps, setSteps] = useState<SequenceStep[]>(
    campaign.sequence_steps.length > 0 ? campaign.sequence_steps : mockSequenceSteps
  );
  const [expandedStep, setExpandedStep] = useState<string | null>(steps[0]?.id || null);
  const [showAddStep, setShowAddStep] = useState(false);
  const [isActive, setIsActive] = useState(campaign.status === "active");

  // New step form
  const [newStep, setNewStep] = useState({
    subject_a: "",
    subject_b: "",
    body_a: "",
    body_b: "",
    delay_days: 3,
    is_ab_test: false,
  });

  const toggleActive = () => {
    setIsActive(!isActive);
    toast({
      type: isActive ? "info" : "success",
      title: isActive ? "Campaign Paused" : "Campaign Activated",
      description: isActive
        ? "No more emails will be sent until resumed."
        : "Emails will start sending according to the schedule.",
    });
  };

  const handleAddStep = () => {
    if (!newStep.subject_a || !newStep.body_a) {
      toast({ type: "error", title: "Subject and body are required." });
      return;
    }
    const step: SequenceStep = {
      id: `s${steps.length + 1}-new`,
      campaign_id: campaign.id,
      step_number: steps.length + 1,
      delay_days: newStep.delay_days,
      subject_a: newStep.subject_a,
      subject_b: newStep.is_ab_test ? newStep.subject_b : undefined,
      body_a: newStep.body_a,
      body_b: newStep.is_ab_test ? newStep.body_b : undefined,
      is_ab_test: newStep.is_ab_test,
    };
    setSteps([...steps, step]);
    setShowAddStep(false);
    setNewStep({ subject_a: "", subject_b: "", body_a: "", body_b: "", delay_days: 3, is_ab_test: false });
    toast({ type: "success", title: `Step ${step.step_number} added.` });
  };

  const removeStep = (id: string) => {
    setSteps(steps.filter((s) => s.id !== id).map((s, i) => ({ ...s, step_number: i + 1 })));
    toast({ type: "success", title: "Step removed." });
  };

  const stats = campaign.stats;
  const assignedLeads = mockLeads.filter((l) =>
    campaign.lead_ids.includes(l.id)
  );

  return (
    <div className="space-y-6">
      {/* Breadcrumb + Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link
            href="/campaigns"
            className="mb-2 inline-flex items-center gap-1 text-sm text-slate-400 hover:text-slate-200"
          >
            <ArrowLeft className="h-4 w-4" /> Back to Campaigns
          </Link>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-slate-50">{campaign.name}</h1>
            <Badge variant={getStatusVariant(isActive ? "active" : campaign.status)}>
              {isActive ? "Active" : campaign.status.charAt(0).toUpperCase() + campaign.status.slice(1)}
            </Badge>
          </div>
          {campaign.description && (
            <p className="mt-1 text-slate-400">{campaign.description}</p>
          )}
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant={isActive ? "outline" : "primary"}
            onClick={toggleActive}
          >
            {isActive ? (
              <>
                <Pause className="mr-2 h-4 w-4" /> Pause Campaign
              </>
            ) : (
              <>
                <Play className="mr-2 h-4 w-4" /> Activate Campaign
              </>
            )}
          </Button>
        </div>
      </div>

      {/* Quick stats row */}
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <MiniStat icon={Send} label="Sent" value={formatNumber(stats.total_sent)} />
        <MiniStat
          icon={Eye}
          label="Open Rate"
          value={(stats.open_rate * 100).toFixed(1) + "%"}
        />
        <MiniStat
          icon={MousePointerClick}
          label="Click Rate"
          value={(stats.click_rate * 100).toFixed(1) + "%"}
        />
        <MiniStat
          icon={MessageSquare}
          label="Reply Rate"
          value={(stats.reply_rate * 100).toFixed(1) + "%"}
        />
      </div>

      <div className="grid gap-6 xl:grid-cols-3">
        {/* Sequence builder — 2/3 */}
        <div className="space-y-4 xl:col-span-2">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-50">
              Email Sequence ({steps.length} step{steps.length !== 1 ? "s" : ""})
            </h2>
            <Button size="sm" onClick={() => setShowAddStep(true)}>
              <Plus className="mr-1.5 h-4 w-4" /> Add Step
            </Button>
          </div>

          {steps.map((step, idx) => {
            const isExpanded = expandedStep === step.id;
            return (
              <Card key={step.id} className="overflow-hidden">
                {/* Step header */}
                <button
                  className="flex w-full items-center gap-3 p-4 text-left hover:bg-slate-700/20 transition-colors"
                  onClick={() =>
                    setExpandedStep(isExpanded ? null : step.id)
                  }
                >
                  <GripVertical className="h-4 w-4 text-slate-600 cursor-grab" />
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-blue-600/20 text-sm font-bold text-blue-400">
                    {step.step_number}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-slate-200 truncate">
                      {step.subject_a}
                    </p>
                    <div className="mt-0.5 flex items-center gap-3 text-xs text-slate-500">
                      {idx > 0 && (
                        <span className="flex items-center gap-1">
                          <Clock className="h-3 w-3" /> Wait {step.delay_days} day
                          {step.delay_days !== 1 ? "s" : ""}
                        </span>
                      )}
                      {step.is_ab_test && (
                        <Badge variant="purple" className="text-[10px] px-1.5 py-0">
                          A/B Test
                        </Badge>
                      )}
                      {step.stats && (
                        <span>
                          {step.stats.variant_a.sent} sent &bull;{" "}
                          {(step.stats.variant_a.open_rate * 100).toFixed(0)}% opened
                        </span>
                      )}
                    </div>
                  </div>
                  {isExpanded ? (
                    <ChevronUp className="h-5 w-5 text-slate-400" />
                  ) : (
                    <ChevronDown className="h-5 w-5 text-slate-400" />
                  )}
                </button>

                {/* Expanded content */}
                {isExpanded && (
                  <div className="border-t border-slate-700/50 p-5 space-y-4">
                    {/* Delay config */}
                    {idx > 0 && (
                      <div className="flex items-center gap-3">
                        <Clock className="h-4 w-4 text-slate-500" />
                        <span className="text-sm text-slate-400">
                          Send after
                        </span>
                        <input
                          type="number"
                          min={1}
                          value={step.delay_days}
                          onChange={(e) => {
                            const updated = steps.map((s) =>
                              s.id === step.id
                                ? { ...s, delay_days: parseInt(e.target.value) || 1 }
                                : s
                            );
                            setSteps(updated);
                          }}
                          className="h-8 w-16 rounded border border-slate-600 bg-slate-700 px-2 text-center text-sm text-slate-200 focus:border-blue-500 focus:outline-none"
                        />
                        <span className="text-sm text-slate-400">
                          day{step.delay_days !== 1 ? "s" : ""}
                        </span>
                      </div>
                    )}

                    {/* Variant A */}
                    <div className="space-y-2">
                      <div className="flex items-center gap-2">
                        <Mail className="h-4 w-4 text-blue-400" />
                        <span className="text-sm font-medium text-slate-300">
                          {step.is_ab_test ? "Variant A" : "Email"}
                        </span>
                      </div>
                      <div className="rounded-lg border border-slate-700/50 bg-slate-800/50 p-3">
                        <p className="text-sm font-medium text-slate-200">
                          Subject: {step.subject_a}
                        </p>
                        <pre className="mt-2 whitespace-pre-wrap text-sm text-slate-400 font-sans">
                          {step.body_a}
                        </pre>
                      </div>
                    </div>

                    {/* Variant B */}
                    {step.is_ab_test && step.subject_b && (
                      <div className="space-y-2">
                        <div className="flex items-center gap-2">
                          <Mail className="h-4 w-4 text-purple-400" />
                          <span className="text-sm font-medium text-slate-300">
                            Variant B
                          </span>
                        </div>
                        <div className="rounded-lg border border-slate-700/50 bg-slate-800/50 p-3">
                          <p className="text-sm font-medium text-slate-200">
                            Subject: {step.subject_b}
                          </p>
                          <pre className="mt-2 whitespace-pre-wrap text-sm text-slate-400 font-sans">
                            {step.body_b}
                          </pre>
                        </div>
                      </div>
                    )}

                    {/* Step stats if available */}
                    {step.stats && (
                      <div className="grid grid-cols-4 gap-2 rounded-lg border border-slate-700/50 bg-slate-800/30 p-3">
                        <div className="text-center">
                          <p className="text-lg font-bold text-slate-200">
                            {step.stats.variant_a.sent}
                          </p>
                          <p className="text-xs text-slate-500">Sent</p>
                        </div>
                        <div className="text-center">
                          <p className="text-lg font-bold text-slate-200">
                            {(step.stats.variant_a.open_rate * 100).toFixed(1)}%
                          </p>
                          <p className="text-xs text-slate-500">Opened</p>
                        </div>
                        <div className="text-center">
                          <p className="text-lg font-bold text-slate-200">
                            {(step.stats.variant_a.click_rate * 100).toFixed(1)}%
                          </p>
                          <p className="text-xs text-slate-500">Clicked</p>
                        </div>
                        <div className="text-center">
                          <p className="text-lg font-bold text-slate-200">
                            {(step.stats.variant_a.reply_rate * 100).toFixed(1)}%
                          </p>
                          <p className="text-xs text-slate-500">Replied</p>
                        </div>
                      </div>
                    )}

                    <div className="flex justify-end">
                      <Button
                        variant="ghost"
                        size="sm"
                        className="text-red-400 hover:text-red-300"
                        onClick={() => removeStep(step.id)}
                      >
                        <Trash2 className="mr-1.5 h-3.5 w-3.5" /> Remove Step
                      </Button>
                    </div>
                  </div>
                )}
              </Card>
            );
          })}

          {steps.length === 0 && (
            <Card className="flex flex-col items-center justify-center py-12">
              <Mail className="mb-3 h-10 w-10 text-slate-600" />
              <p className="text-slate-400">No steps yet. Add your first email step.</p>
              <Button size="sm" className="mt-4" onClick={() => setShowAddStep(true)}>
                <Plus className="mr-1.5 h-4 w-4" /> Add Step
              </Button>
            </Card>
          )}
        </div>

        {/* Right sidebar */}
        <div className="space-y-4">
          {/* Campaign settings */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Settings2 className="h-5 w-5 text-slate-400" />
                Campaign Settings
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              <SettingRow label="Sender" value={`${campaign.sender_name} <${campaign.sender_email}>`} />
              <SettingRow label="Daily Limit" value={`${campaign.daily_send_limit} emails/day`} />
              <SettingRow label="Timezone" value={campaign.timezone} />
              <SettingRow
                label="Send Window"
                value={`${campaign.send_start_hour}:00 — ${campaign.send_end_hour}:00`}
              />
              <SettingRow
                label="Send Days"
                value={campaign.send_days.map((d) => ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"][d]).join(", ")}
              />
            </CardContent>
          </Card>

          {/* Assigned Leads */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Users className="h-5 w-5 text-slate-400" />
                Assigned Leads ({campaign.total_leads})
              </CardTitle>
            </CardHeader>
            <CardContent>
              {assignedLeads.length > 0 ? (
                <div className="space-y-2">
                  {assignedLeads.slice(0, 5).map((lead) => (
                    <div
                      key={lead.id}
                      className="flex items-center gap-3 rounded-lg p-2 hover:bg-slate-700/30"
                    >
                      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-slate-700 text-xs font-bold text-slate-300">
                        {lead.first_name[0]}
                        {lead.last_name[0]}
                      </div>
                      <div className="min-w-0">
                        <p className="text-sm font-medium text-slate-200 truncate">
                          {lead.first_name} {lead.last_name}
                        </p>
                        <p className="text-xs text-slate-500 truncate">
                          {lead.company}
                        </p>
                      </div>
                    </div>
                  ))}
                  {campaign.total_leads > 5 && (
                    <p className="pt-1 text-center text-xs text-slate-500">
                      +{campaign.total_leads - 5} more leads
                    </p>
                  )}
                </div>
              ) : (
                <div className="py-4 text-center text-sm text-slate-500">
                  No leads assigned yet.
                  <br />
                  <Button variant="outline" size="sm" className="mt-2">
                    <Plus className="mr-1.5 h-3.5 w-3.5" /> Assign Leads
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Add Step Modal */}
      <Modal
        open={showAddStep}
        onOpenChange={setShowAddStep}
        title={`Add Step ${steps.length + 1}`}
        description="Configure the email for this sequence step."
        className="max-w-2xl"
      >
        <div className="space-y-4">
          {steps.length > 0 && (
            <div className="flex items-center gap-3">
              <label className="text-sm text-slate-400">Wait</label>
              <input
                type="number"
                min={1}
                value={newStep.delay_days}
                onChange={(e) =>
                  setNewStep({ ...newStep, delay_days: parseInt(e.target.value) || 1 })
                }
                className="h-8 w-16 rounded border border-slate-600 bg-slate-700 px-2 text-center text-sm text-slate-200 focus:border-blue-500 focus:outline-none"
              />
              <label className="text-sm text-slate-400">days after previous step</label>
            </div>
          )}

          <div className="flex items-center gap-3">
            <label className="text-sm text-slate-400">A/B Test</label>
            <button
              className={`relative h-6 w-11 rounded-full transition-colors ${
                newStep.is_ab_test ? "bg-blue-600" : "bg-slate-600"
              }`}
              onClick={() => setNewStep({ ...newStep, is_ab_test: !newStep.is_ab_test })}
            >
              <span
                className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform ${
                  newStep.is_ab_test ? "translate-x-5" : "translate-x-0.5"
                }`}
              />
            </button>
          </div>

          <Input
            label="Subject Line (A)"
            placeholder="{{first_name}}, quick question about {{company}}"
            value={newStep.subject_a}
            onChange={(e) => setNewStep({ ...newStep, subject_a: e.target.value })}
          />

          <div>
            <label className="mb-1.5 block text-sm font-medium text-slate-300">
              Email Body (A)
            </label>
            <textarea
              rows={5}
              placeholder="Hi {{first_name}},&#10;&#10;Write your email body here..."
              value={newStep.body_a}
              onChange={(e) => setNewStep({ ...newStep, body_a: e.target.value })}
              className="w-full rounded-lg border border-slate-600 bg-slate-800 px-3 py-2 text-sm text-slate-100 placeholder:text-slate-500 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
            />
          </div>

          {newStep.is_ab_test && (
            <>
              <Input
                label="Subject Line (B)"
                placeholder="Idea for {{company}}'s growth"
                value={newStep.subject_b}
                onChange={(e) =>
                  setNewStep({ ...newStep, subject_b: e.target.value })
                }
              />
              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-300">
                  Email Body (B)
                </label>
                <textarea
                  rows={5}
                  placeholder="Alternative body..."
                  value={newStep.body_b}
                  onChange={(e) =>
                    setNewStep({ ...newStep, body_b: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-600 bg-slate-800 px-3 py-2 text-sm text-slate-100 placeholder:text-slate-500 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
                />
              </div>
            </>
          )}

          <div className="flex justify-end gap-3 pt-2">
            <Button variant="outline" onClick={() => setShowAddStep(false)}>
              Cancel
            </Button>
            <Button onClick={handleAddStep}>Add Step</Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}

function MiniStat({
  icon: Icon,
  label,
  value,
}: {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  value: string;
}) {
  return (
    <div className="rounded-xl border border-slate-700/50 bg-slate-800/50 p-4 text-center">
      <Icon className="mx-auto mb-1 h-5 w-5 text-slate-500" />
      <p className="text-xl font-bold text-slate-100">{value}</p>
      <p className="text-xs text-slate-500">{label}</p>
    </div>
  );
}

function SettingRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between">
      <span className="text-slate-500">{label}</span>
      <span className="text-slate-300 text-right">{value}</span>
    </div>
  );
}
